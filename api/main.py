"""API FastAPI - upload audio -> transcription + sous-titres .srt.

Personne 2 - Etape 2 du pipeline (voir PLAN_EQUIPE.md, fiche P2).

Lancer en local (depuis la racine du projet) :
    pip install -r requirements.txt        # Whisper (Personne 1)
    pip install -r requirements-api.txt    # FastAPI, Uvicorn, multipart
    uvicorn api.main:app --reload

Puis ouvrir http://localhost:8000/docs (page de test automatique).

Endpoints :
    GET  /            -> page web simple (envoyer un audio depuis le navigateur)
    GET  /health      -> {"status": "ok"}
    POST /transcribe  -> fichier audio + options (model, language)
                         repond {"language": ..., "text": ..., "srt": ...}

Ce fichier n'a PAS modifie le code de la Personne 1 : il reutilise
SUPPORTED_EXTENSIONS / WHISPER_MODELS (src/transcribe.py),
normalize_language (src/languages.py) et segments_to_srt
(src/subtitles.py). Le modele Whisper est charge UNE seule fois
et mis en cache (voir get_model) : pas de rechargement a chaque requete.
"""

import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

from src.languages import normalize_language, suggestions
from src.subtitles import segments_to_srt
from src.transcribe import ENGLISH_ONLY_MODELS, SUPPORTED_EXTENSIONS, WHISPER_MODELS

# Taille maximale d'un fichier audio envoye (25 Mo)
MAX_FILE_SIZE = 25 * 1024 * 1024

app = FastAPI(title="Projet IA - Transcripteur audio", version="1.0.0")

# Page web simple servie a la racine "/" : choisir un fichier audio,
# cliquer sur Transcrire, puis lire/telecharger le resultat.
# Tout est dans cette seule page (HTML + CSS + JS, sans dependance externe)
# pour que le lien Hugging Face Spaces soit utilisable par n'importe qui.
PAGE_ACCUEIL = '''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Projet IA - Audio vers sous-titres</title>
<style>
  body { font-family: system-ui, Arial, sans-serif; margin: 0; background: #f4f6f9; color: #1c2733; }
  main { max-width: 760px; margin: 0 auto; padding: 24px 16px 48px; }
  h1 { font-size: 1.6rem; margin-bottom: 4px; }
  .intro { color: #52606d; margin-top: 0; }
  form { background: #fff; border: 1px solid #d9e2ec; border-radius: 12px; padding: 20px; display: grid; gap: 14px; }
  label { display: grid; gap: 6px; font-weight: 600; }
  label small { font-weight: 400; color: #627d98; }
  input, select, button { font: inherit; padding: 10px; border-radius: 8px; }
  input, select { border: 1px solid #bcccdc; background: #fff; width: 100%; box-sizing: border-box; }
  button { border: 0; background: #2563eb; color: #fff; font-weight: 700; cursor: pointer; }
  button:disabled { background: #93b4f5; cursor: wait; }
  #telecharger { background: #15803d; margin-top: 10px; }
  #resultat { margin-top: 24px; }
  pre { background: #fff; border: 1px solid #d9e2ec; border-radius: 12px; padding: 16px; white-space: pre-wrap; word-break: break-word; }
  #statut { min-height: 1.2em; font-weight: 600; }
  .erreur { color: #b91c1c; }
  [hidden] { display: none !important; }
</style>
</head>
<body>
<main>
  <h1>🎙️ Projet IA — Audio vers sous-titres</h1>
  <p class="intro">Envoie un fichier audio ou une vidéo, le modèle Whisper le transcrit et génère les sous-titres (.srt).</p>

  <form id="formulaire">
    <label>Fichier audio
      <input type="file" name="file" required
             accept=".mp3,.wav,.m4a,.m4b,.aac,.ogg,.oga,.opus,.flac,.wma,.aiff,.amr,.3gp,.mp4,.webm,.mkv,.mov">
      <small>Formats acceptés : mp3, wav, m4a, ogg, flac, mp4… (25 Mo maximum)</small>
    </label>

    <label>Modèle Whisper
      <select name="model">
        <option value="tiny">tiny — rapide, pour tester</option>
        <option value="base" selected>base — équilibré (conseillé)</option>
        <option value="small">small — plus précis, plus lent</option>
        <option value="medium">medium — encore plus précis</option>
        <option value="turbo">turbo — précis et rapide</option>
      </select>
    </label>

    <label>Langue (optionnel)
      <input type="text" name="language" placeholder="Ex : fr, mg, malagasy… Vide = détection automatique">
    </label>

    <button id="bouton" type="submit">Transcrire</button>
    <p id="statut"></p>
  </form>

  <section id="resultat" hidden>
    <h2>Résultat <span id="langue"></span></h2>
    <h3>Texte transcrit</h3>
    <pre id="texte"></pre>
    <h3>Sous-titres (.srt)</h3>
    <pre id="srt"></pre>
    <button id="telecharger" type="button" hidden>Télécharger le fichier .srt</button>
  </section>
</main>

<script>
  const formulaire = document.getElementById("formulaire");
  const bouton = document.getElementById("bouton");
  const statut = document.getElementById("statut");
  const resultat = document.getElementById("resultat");
  let dernierSrt = "";

  formulaire.addEventListener("submit", async (evenement) => {
    evenement.preventDefault();
    bouton.disabled = true;
    statut.textContent = "Transcription en cours… patiente, cela peut prendre un moment.";
    statut.className = "";
    resultat.hidden = true;

    try {
      const reponse = await fetch("/transcribe", { method: "POST", body: new FormData(formulaire) });
      const corps = await reponse.json();
      if (!reponse.ok) {
        throw new Error(corps.detail || ("Erreur " + reponse.status));
      }
      document.getElementById("langue").textContent = corps.language ? "(" + corps.language + ")" : "";
      document.getElementById("texte").textContent = corps.text || "(texte vide)";
      document.getElementById("srt").textContent = corps.srt || "(aucun sous-titre)";
      document.getElementById("telecharger").hidden = !corps.srt;
      dernierSrt = corps.srt || "";
      resultat.hidden = false;
      statut.textContent = "Terminé ✅";
    } catch (erreur) {
      statut.textContent = "Erreur : " + erreur.message;
      statut.className = "erreur";
    } finally {
      bouton.disabled = false;
    }
  });

  document.getElementById("telecharger").addEventListener("click", () => {
    if (!dernierSrt) return;
    const url = URL.createObjectURL(new Blob([dernierSrt], { type: "text/plain;charset=utf-8" }));
    const lien = document.createElement("a");
    lien.href = url;
    lien.download = "transcription.srt";
    lien.click();
    URL.revokeObjectURL(url);
  });
</script>
</body>
</html>
'''

# Cache du modele Whisper : on le charge une fois, pas a chaque requete.
# _cache = {"name": "base", "model": <modele charge>}
_cache = {"name": None, "model": None}


def get_model(model_name: str = "base"):
    """Charge Whisper une seule fois et reutilise le modele en cache.

    Import paresseux (ici, pas en haut) : l'application et les tests
    demarrent meme si Whisper/PyTorch ne sont pas encore installes.
    """
    if _cache["model"] is not None and _cache["name"] == model_name:
        return _cache["model"]

    try:
        import whisper
    except ImportError as error:
        raise HTTPException(
            status_code=503,
            detail=(
                "Whisper n'est pas installe sur le serveur. "
                "Installe-le depuis la racine du projet : "
                "pip install -r requirements.txt"
            ),
        ) from error

    model = whisper.load_model(model_name)
    _cache["name"] = model_name
    _cache["model"] = model
    return model


@app.get("/health")
def health():
    """Verification que l'API tourne (utile pour la CI et le monitoring)."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def accueil():
    """Page web simple pour utiliser le projet sans coder (a la racine "/")."""
    return PAGE_ACCUEIL


@app.post("/transcribe")
async def transcribe_file(
    file: UploadFile = File(..., description="Fichier audio (.mp3, .wav, .m4a, ...)"),
    model: str = Form("base", description="Modele Whisper : tiny, base, small, ..."),
    language: str | None = Form(None, description="Langue : fr, en, mg... Vide = detection auto"),
):
    """Transcrit un fichier audio envoye et renvoie le texte + les sous-titres."""
    # 1. Verifier le modele demande
    if model not in WHISPER_MODELS:
        raise HTTPException(
            status_code=422,
            detail=f"Modele inconnu : {model!r}. Modeles acceptes : {', '.join(WHISPER_MODELS)}",
        )

    # 2. Verifier la langue demandee (avant de charger le gros modele)
    language_code = None
    if language:
        language_code = normalize_language(language)
        if language_code is None:
            proches = suggestions(language)
            aide = f" Langues proches : {', '.join(proches)}." if proches else ""
            raise HTTPException(
                status_code=422,
                detail=f"Langue inconnue : {language!r}.{aide}",
            )
        if model in ENGLISH_ONLY_MODELS and language_code != "en":
            raise HTTPException(
                status_code=422,
                detail=(
                    f"Le modele {model!r} ne comprend que l'anglais. "
                    f"Utilise 'tiny', 'base', 'small' ou 'medium' pour {language_code!r}."
                ),
            )

    # 3. Verifier l'extension du fichier (meme liste que la Personne 1)
    extension = Path(file.filename or "").suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=(
                f"Extension non supportee : {extension or '(aucune)'}. "
                f"Extensions acceptees : {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
            ),
        )

    # 4. Lire le fichier et controler sa taille
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Le fichier envoye est vide.")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=(
                f"Fichier trop volumineux : {len(content)} octets. "
                f"Limite : {MAX_FILE_SIZE} octets (25 Mo)."
            ),
        )

    # 5. Transcrire dans un dossier temporaire (nettoye automatiquement)
    with tempfile.TemporaryDirectory() as tmp_dir:
        audio_path = Path(tmp_dir) / f"audio{extension}"
        audio_path.write_bytes(content)

        whisper_model = get_model(model)
        try:
            result = whisper_model.transcribe(
                str(audio_path),
                language=language_code,
                fp16=False,  # evite un probleme/avertissement sur CPU
            )
        except HTTPException:
            raise
        except Exception as error:
            raise HTTPException(
                status_code=500,
                detail=f"Echec de la transcription : {error}",
            ) from error

    language_detected = result.get("language") or language_code
    return {
        "language": language_detected,
        "text": (result.get("text") or "").strip(),
        "srt": segments_to_srt(result.get("segments", [])),
    }
