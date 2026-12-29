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
import time
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse

from src.languages import normalize_language, suggestions
from src.subtitles import segments_to_srt
from monitoring.log_event import enregistrer_evenement, evenement_erreur, evenement_reussi
from src.transcribe import ENGLISH_ONLY_MODELS, SUPPORTED_EXTENSIONS, WHISPER_MODELS

# Taille maximale d'un fichier audio envoye (25 Mo)
MAX_FILE_SIZE = 25 * 1024 * 1024

app = FastAPI(title="Projet IA - Transcripteur audio", version="1.0.0")

# Page web simple servie a la racine "/" : choisir un fichier audio,
# cliquer sur Transcrire, puis lire/telecharger le resultat.
# Tout est dans cette seule page (HTML + CSS + JS, sans dependance externe)
# pour que le lien Hugging Face Spaces soit utilisable par n'importe qui.
PAGE_ACCUEIL = r'''
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Transcripteur Audio IA — Projet IA</title>
<style>
  :root {
    --primary: #6d28d9;
    --primary-2: #2563eb;
    --ink: #16213a;
    --muted: #5b6b82;
    --bg: #eef1f8;
    --card: #ffffff;
    --line: #dbe2ef;
    --soft: #f5f3ff;
    --success: #15803d;
    --danger: #b91c1c;
    --radius: 20px;
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    font-family: "Segoe UI", system-ui, -apple-system, Arial, sans-serif;
    color: var(--ink);
    background:
      radial-gradient(900px 420px at 15% -10%, #ddd6fe 0%, transparent 60%),
      radial-gradient(900px 420px at 90% -10%, #bfdbfe 0%, transparent 55%),
      var(--bg);
    min-height: 100vh;
  }
  main { max-width: 880px; margin: 0 auto; padding: 28px 18px 56px; }

  .hero {
    color: #fff;
    background: linear-gradient(135deg, #312e81 0%, #6d28d9 52%, #2563eb 100%);
    border-radius: 24px;
    padding: 34px 28px 28px;
    box-shadow: 0 18px 40px rgba(49, 46, 129, 0.28);
  }
  .badge {
    display: inline-block; font-size: 0.8rem; font-weight: 700; letter-spacing: 0.08em;
    text-transform: uppercase; background: rgba(255,255,255,0.18);
    border: 1px solid rgba(255,255,255,0.35); padding: 6px 12px; border-radius: 999px;
  }
  .hero h1 { margin: 16px 0 8px; font-size: clamp(1.7rem, 4.5vw, 2.5rem); line-height: 1.15; }
  .hero p { margin: 0; max-width: 62ch; color: rgba(255,255,255,0.88); font-size: 1.02rem; }
  .atouts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; padding: 0; list-style: none; }
  .atouts li {
    background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.25);
    padding: 6px 12px; border-radius: 999px; font-size: 0.88rem; font-weight: 600;
  }

  .carte {
    background: var(--card); border: 1px solid var(--line); border-radius: var(--radius);
    box-shadow: 0 10px 30px rgba(22, 33, 58, 0.08); padding: 24px; margin-top: 22px;
  }
  .carte h2 { margin: 0 0 4px; font-size: 1.2rem; }
  .carte .aide { margin: 0 0 16px; color: var(--muted); }

  /* Zone de depot */
  #zoneDepot {
    border: 2px dashed #c4b5fd; background: var(--soft); border-radius: 16px;
    padding: 30px 18px; text-align: center; cursor: pointer;
    transition: border-color .18s ease, background .18s ease, transform .18s ease;
  }
  #zoneDepot:hover, #zoneDepot:focus-visible { border-color: var(--primary); background: #ede9fe; outline: none; }
  #zoneDepot.survol { border-color: var(--primary); background: #ede9fe; transform: scale(1.01); }
  #zoneDepot .icone { font-size: 2.4rem; display: block; margin-bottom: 6px; }
  #zoneDepot .principal { font-weight: 700; margin: 4px 0; }
  #zoneDepot .secondaire { color: var(--muted); margin: 0; font-size: 0.92rem; }
  .sr-only { position: absolute; width: 1px; height: 1px; opacity: 0; overflow: hidden; }
  #infoFichier {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    border: 1px solid var(--line); border-radius: 12px; padding: 12px 16px; margin-top: 14px; background: #fff;
  }
  #infoFichier .nom { font-weight: 700; word-break: break-all; }
  #infoFichier .taille { color: var(--muted); font-size: 0.9rem; }
  #retirerFichier {
    flex: 0 0 auto; border: 1px solid var(--line); background: #fff; color: var(--danger);
    border-radius: 999px; padding: 7px 14px; font-weight: 700; cursor: pointer;
  }
  #retirerFichier:hover { border-color: var(--danger); }

  fieldset { border: 0; margin: 22px 0 0; padding: 0; }
  legend { font-weight: 700; margin-bottom: 10px; padding: 0; }
  .modeles { display: grid; grid-template-columns: repeat(auto-fit, minmax(138px, 1fr)); gap: 10px; }
  .modele-carte {
    position: relative; display: block; cursor: pointer; border: 1.5px solid var(--line);
    border-radius: 14px; padding: 14px; background: #fff;
    transition: border-color .15s ease, box-shadow .15s ease, background .15s ease;
  }
  .modele-carte:hover { border-color: #a5b4fc; }
  .modele-carte:has(input:checked) {
    border-color: var(--primary); background: var(--soft);
    box-shadow: 0 6px 18px rgba(109, 40, 217, 0.18);
  }
  .modele-carte strong { display: block; font-size: 1.05rem; }
  .modele-carte small { color: var(--muted); display: block; margin-top: 3px; line-height: 1.35; }
  .modele-carte .etiquette {
    display: inline-block; margin-top: 8px; font-size: 0.78rem; font-weight: 700;
    color: var(--primary); background: #ede9fe; padding: 3px 9px; border-radius: 999px;
  }

  .champ { display: grid; gap: 7px; margin-top: 18px; font-weight: 700; }
  .champ small { font-weight: 400; color: var(--muted); }
  select, input[type="text"] {
    font: inherit; width: 100%; padding: 12px; border: 1.5px solid var(--line);
    border-radius: 12px; background: #fff; color: var(--ink);
  }
  select:focus, input[type="text"]:focus { border-color: var(--primary); outline: 3px solid rgba(109,40,217,0.18); }

  #boutonTranscrire {
    margin-top: 22px; width: 100%; border: 0; border-radius: 14px; cursor: pointer;
    padding: 15px 20px; font-size: 1.05rem; font-weight: 800; color: #fff;
    background: linear-gradient(135deg, var(--primary), var(--primary-2));
    box-shadow: 0 10px 22px rgba(109, 40, 217, 0.28);
    transition: transform .12s ease, opacity .12s ease;
  }
  #boutonTranscrire:hover:not(:disabled) { transform: translateY(-1px); }
  #boutonTranscrire:disabled { opacity: 0.65; cursor: wait; }

  #barreProgression { height: 8px; border-radius: 999px; background: #e5e7eb; overflow: hidden; margin-top: 16px; }
  #barreProgression .curseur {
    height: 100%; width: 35%; border-radius: 999px;
    background: linear-gradient(90deg, var(--primary), var(--primary-2));
    animation: glisser 1.15s ease-in-out infinite alternate;
  }
  @keyframes glisser { from { margin-left: 0; } to { margin-left: 65%; } }

  #statut { min-height: 1.3em; font-weight: 600; margin: 14px 0 0; }
  #statut.erreur { color: var(--danger); }
  #statut.reussi { color: var(--success); }

  /* Resultat */
  #resultat { margin-top: 22px; }
  .titre-resultat { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; }
  .titre-resultat h2 { margin: 0; }
  #badgeLangue {
    background: #ede9fe; color: var(--primary); font-weight: 800; font-size: 0.85rem;
    padding: 5px 12px; border-radius: 999px; text-transform: uppercase;
  }
  .stats { display: flex; flex-wrap: wrap; gap: 10px; margin: 16px 0 4px; }
  .stat { flex: 1 1 130px; background: var(--soft); border: 1px solid var(--line); border-radius: 14px; padding: 12px 16px; }
  .stat .nombre { display: block; font-size: 1.35rem; font-weight: 800; }
  .stat .libelle { color: var(--muted); font-size: 0.88rem; }
  .actions { display: flex; flex-wrap: wrap; gap: 10px; margin: 18px 0 6px; }
  .actions button {
    border: 1px solid var(--line); background: #fff; border-radius: 999px; cursor: pointer;
    padding: 10px 18px; font-weight: 700; transition: border-color .15s ease;
  }
  .actions button:hover { border-color: var(--primary); }
  .actions #telecharger { background: var(--success); border-color: var(--success); color: #fff; }
  pre {
    background: #fff; border: 1px solid var(--line); border-radius: 14px; padding: 18px;
    white-space: pre-wrap; word-break: break-word; line-height: 1.55; margin: 8px 0 18px;
  }
  pre.srt { background: #0f172a; color: #dbeafe; font-family: Consolas, "Courier New", monospace; font-size: 0.92rem; }
  details summary { cursor: pointer; font-weight: 700; }
  footer { text-align: center; color: var(--muted); margin-top: 26px; font-size: 0.92rem; }
  footer a { color: var(--primary); font-weight: 700; }
  [hidden] { display: none !important; }
  @media (max-width: 560px) {
    .carte { padding: 18px; }
    .hero { padding: 26px 20px 22px; }
  }
</style>
</head>
<body>
<main>
  <header class="hero">
    <span class="badge">Projet IA • Whisper</span>
    <h1>Transcrivez vos audios<br>en sous-titres</h1>
    <p>Envoyez un fichier audio ou une vidéo : l’intelligence artificielle le transforme en texte et en fichier de sous-titres (.srt), prêt à utiliser avec VLC ou YouTube.</p>
    <ul class="atouts">
      <li>🌍 Une centaine de langues</li>
      <li>🇲🇬 Malagasy pris en charge</li>
      <li>⬇️ Sous-titres téléchargeables</li>
    </ul>
  </header>

  <form id="formulaire" class="carte" novalidate>
    <h2>1. Ajoutez votre fichier</h2>
    <p class="aide">Glissez-déposez le fichier, ou cliquez pour le choisir. Formats : mp3, wav, m4a, ogg, flac, mp4… (25 Mo maximum)</p>

    <div id="zoneDepot" tabindex="0" role="button" aria-label="Choisir ou déposer un fichier audio">
      <span class="icone" aria-hidden="true">🎧</span>
      <p class="principal">Glissez votre audio ici</p>
      <p class="secondaire">ou cliquez pour parcourir vos fichiers</p>
      <input class="sr-only" type="file" id="champFichier" name="file"
             accept=".mp3,.wav,.m4a,.m4b,.aac,.ogg,.oga,.opus,.flac,.wma,.aiff,.amr,.3gp,.mp4,.webm,.mkv,.mov">
    </div>

    <div id="infoFichier" hidden>
      <div>
        <span class="nom" id="nomFichier"></span><br>
        <span class="taille" id="tailleFichier"></span>
      </div>
      <button type="button" id="retirerFichier">Retirer</button>
    </div>

    <fieldset>
      <legend>2. Choisissez le modèle Whisper</legend>
      <div class="modeles">
        <label class="modele-carte">
          <input class="sr-only" type="radio" name="model" value="tiny">
          <strong>tiny</strong><small>Ultra-rapide, idéal pour un premier test.</small>
          <span class="etiquette">Vitesse max</span>
        </label>
        <label class="modele-carte">
          <input class="sr-only" type="radio" name="model" value="base" checked>
          <strong>base</strong><small>Le bon équilibre entre vitesse et qualité.</small>
          <span class="etiquette">Recommandé</span>
        </label>
        <label class="modele-carte">
          <input class="sr-only" type="radio" name="model" value="small">
          <strong>small</strong><small>Texte plus précis, transcription plus lente.</small>
          <span class="etiquette">Qualité +</span>
        </label>
        <label class="modele-carte">
          <input class="sr-only" type="radio" name="model" value="medium">
          <strong>medium</strong><small>Très précis, mais demande de la patience.</small>
          <span class="etiquette">Précision max</span>
        </label>
        <label class="modele-carte">
          <input class="sr-only" type="radio" name="model" value="turbo">
          <strong>turbo</strong><small>Précis comme les gros modèles, en plus rapide.</small>
          <span class="etiquette">Nouveau</span>
        </label>
      </div>
    </fieldset>

    <label class="champ">3. Langue de l’audio (optionnel)
      <select name="language">
        <option value="" selected>Détection automatique</option>
        <option value="fr">Français</option>
        <option value="mg">Malagasy</option>
        <option value="en">English</option>
        <option value="es">Español</option>
        <option value="de">Deutsch</option>
        <option value="pt">Português</option>
        <option value="sw">Kiswahili</option>
        <option value="zh">中文 (chinois)</option>
        <option value="ja">日本語 (japonais)</option>
      </select>
      <small>Conseil : pour le malagasy, choisissez « Malagasy » — Whisper le détecte mal tout seul.</small>
    </label>

    <div id="barreProgression" hidden><div class="curseur"></div></div>
    <button id="boutonTranscrire" type="submit">🎙️ Lancer la transcription</button>
    <p id="statut" aria-live="polite"></p>
  </form>

  <section id="resultat" class="carte" hidden>
    <div class="titre-resultat">
      <h2>✅ Votre transcription</h2>
      <span id="badgeLangue" hidden></span>
    </div>

    <div class="stats">
      <div class="stat"><span class="nombre" id="statMots">0</span><span class="libelle">mots transcrits</span></div>
      <div class="stat"><span class="nombre" id="statCaracteres">0</span><span class="libelle">caractères</span></div>
      <div class="stat"><span class="nombre" id="statLignes">0</span><span class="libelle">lignes de sous-titres</span></div>
    </div>

    <div class="actions">
      <button type="button" id="copierTexte">📋 Copier le texte</button>
      <button type="button" id="copierSrt">📋 Copier le .srt</button>
      <button type="button" id="telecharger">⬇️ Télécharger le .srt</button>
      <button type="button" id="nouvelle">↺ Nouvelle transcription</button>
    </div>

    <h3>Texte transcrit</h3>
    <pre id="texte"></pre>

    <details open>
      <summary>Sous-titres (.srt) — ouvrables avec VLC</summary>
      <pre id="srt" class="srt"></pre>
    </details>
  </section>

  <footer>
    Projet scolaire — transcription audio automatique avec Whisper.
    Page technique pour les développeurs : <a href="/docs">/docs</a>
  </footer>
</main>

<script>
  const formulaire = document.getElementById("formulaire");
  const zoneDepot = document.getElementById("zoneDepot");
  const champFichier = document.getElementById("champFichier");
  const infoFichier = document.getElementById("infoFichier");
  const bouton = document.getElementById("boutonTranscrire");
  const statut = document.getElementById("statut");
  const barre = document.getElementById("barreProgression");
  const resultat = document.getElementById("resultat");
  let dernierSrt = "";
  let nomBase = "transcription";
  let minuteur = null;

  function tailleLisible(octets) {
    if (octets < 1024) return octets + " o";
    if (octets < 1024 * 1024) return (octets / 1024).toFixed(1).replace(".", ",") + " Ko";
    return (octets / (1024 * 1024)).toFixed(1).replace(".", ",") + " Mo";
  }

  function afficherFichier(fichier) {
    document.getElementById("nomFichier").textContent = fichier.name;
    document.getElementById("tailleFichier").textContent = tailleLisible(fichier.size);
    infoFichier.hidden = false;
    nomBase = fichier.name.replace(/\.[^.]+$/, "") || "transcription";
  }

  function retirerFichier() {
    champFichier.value = "";
    infoFichier.hidden = true;
  }

  zoneDepot.addEventListener("click", () => champFichier.click());
  document.getElementById("retirerFichier").addEventListener("click", (e) => {
    e.stopPropagation();
    retirerFichier();
  });
  champFichier.addEventListener("change", () => {
    if (champFichier.files.length > 0) afficherFichier(champFichier.files[0]);
  });
  zoneDepot.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); champFichier.click(); }
  });
  ["dragenter", "dragover"].forEach((type) => {
    zoneDepot.addEventListener(type, (e) => { e.preventDefault(); zoneDepot.classList.add("survol"); });
  });
  ["dragleave", "drop"].forEach((type) => {
    zoneDepot.addEventListener(type, (e) => { e.preventDefault(); zoneDepot.classList.remove("survol"); });
  });
  zoneDepot.addEventListener("drop", (e) => {
    const fichiers = e.dataTransfer.files;
    if (fichiers.length > 0) {
      champFichier.files = fichiers;
      afficherFichier(fichiers[0]);
    }
  });

  function messageErreur(corps, code) {
    if (corps && typeof corps.detail === "string") return corps.detail;
    if (corps && Array.isArray(corps.detail)) {
      return corps.detail.map((d) => d.msg || JSON.stringify(d)).join(" ");
    }
    const messages = {
      400: "Le fichier envoyé est vide.",
      413: "Le fichier est trop volumineux (25 Mo maximum).",
      415: "Ce format de fichier n’est pas pris en charge.",
      422: "Vérifiez le modèle et la langue choisis.",
      500: "La transcription a échoué sur le serveur.",
      503: "Le serveur n’est pas encore configuré (Whisper manquant)."
    };
    return messages[code] || ("Erreur " + code);
  }

  formulaire.addEventListener("submit", async (evenement) => {
    evenement.preventDefault();
    if (!champFichier.files.length) {
      statut.textContent = "Choisissez d’abord un fichier audio 🎧";
      statut.className = "erreur";
      zoneDepot.focus();
      return;
    }

    bouton.disabled = true;
    bouton.textContent = "Transcription en cours…";
    barre.hidden = false;
    resultat.hidden = true;
    statut.className = "";
    const debut = Date.now();
    statut.textContent = "Transcription en cours… 0 s";
    minuteur = setInterval(() => {
      const secondes = Math.round((Date.now() - debut) / 1000);
      statut.textContent = "Transcription en cours… " + secondes + " s (le premier appel peut être long)";
    }, 500);

    try {
      const reponse = await fetch("/transcribe", { method: "POST", body: new FormData(formulaire) });
      let corps = {};
      try { corps = await reponse.json(); } catch (e) { corps = {}; }
      if (!reponse.ok) throw new Error(messageErreur(corps, reponse.status));

      const texte = (corps.text || "").trim();
      const srt = corps.srt || "";
      document.getElementById("texte").textContent = texte || "(aucun texte détecté dans cet audio)";
      document.getElementById("srt").textContent = srt || "(aucun sous-titre généré)";
      dernierSrt = srt;

      const badge = document.getElementById("badgeLangue");
      if (corps.language) { badge.textContent = corps.language; badge.hidden = false; }
      else { badge.hidden = true; }

      document.getElementById("statMots").textContent = texte ? texte.split(/\s+/).filter(Boolean).length : 0;
      document.getElementById("statCaracteres").textContent = texte.length;
      document.getElementById("statLignes").textContent = (srt.match(/-->/g) || []).length;

      resultat.hidden = false;
      statut.textContent = "Terminé ✅ — transcription reçue en " + Math.round((Date.now() - debut) / 1000) + " s";
      statut.className = "reussi";
      resultat.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (erreur) {
      statut.textContent = "Erreur : " + erreur.message;
      statut.className = "erreur";
    } finally {
      clearInterval(minuteur);
      barre.hidden = true;
      bouton.disabled = false;
      bouton.textContent = "🎙️ Lancer la transcription";
    }
  });

  async function copier(contenu, boutonCopie, etiquette) {
    const original = boutonCopie.textContent;
    try {
      await navigator.clipboard.writeText(contenu);
    } catch (e) {
      const zone = document.createElement("textarea");
      zone.value = contenu;
      document.body.appendChild(zone);
      zone.select();
      document.execCommand("copy");
      zone.remove();
    }
    boutonCopie.textContent = "✓ " + etiquette;
    setTimeout(() => { boutonCopie.textContent = original; }, 1600);
  }

  document.getElementById("copierTexte").addEventListener("click", function () {
    copier(document.getElementById("texte").textContent, this, "Texte copié");
  });
  document.getElementById("copierSrt").addEventListener("click", function () {
    copier(dernierSrt, this, ".srt copié");
  });

  document.getElementById("telecharger").addEventListener("click", () => {
    if (!dernierSrt) return;
    const url = URL.createObjectURL(new Blob([dernierSrt], { type: "text/plain;charset=utf-8" }));
    const lien = document.createElement("a");
    lien.href = url;
    lien.download = nomBase + ".srt";
    lien.click();
    URL.revokeObjectURL(url);
  });

  document.getElementById("nouvelle").addEventListener("click", () => {
    formulaire.reset();
    retirerFichier();
    resultat.hidden = true;
    statut.textContent = "";
    statut.className = "";
    window.scrollTo({ top: 0, behavior: "smooth" });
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
    debut = time.perf_counter()

    def _journaliser(evenement):
        # Le journal de monitoring ne doit jamais casser la reponse a l'utilisateur.
        try:
            enregistrer_evenement(evenement)
        except Exception:
            pass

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

        try:
            whisper_model = get_model(model)
            result = whisper_model.transcribe(
                str(audio_path),
                language=language_code,
                fp16=False,  # evite un probleme/avertissement sur CPU
            )
        except HTTPException:
            _journaliser(
                evenement_erreur(language_code, model, time.perf_counter() - debut)
            )
            raise
        except Exception as error:
            _journaliser(
                evenement_erreur(language_code, model, time.perf_counter() - debut)
            )
            raise HTTPException(
                status_code=500,
                detail=f"Echec de la transcription : {error}",
            ) from error

    language_detected = result.get("language") or language_code
    texte = (result.get("text") or "").strip()
    duree_audio = 0.0
    for segment in result.get("segments", []):
        try:
            duree_audio = max(duree_audio, float(segment.get("end", 0) or 0))
        except (TypeError, ValueError):
            continue
    _journaliser(
        evenement_reussi(
            duree_audio_s=duree_audio,
            langue_detectee=language_detected,
            modele=model,
            texte=texte,
            latence_s=time.perf_counter() - debut,
        )
    )
    return {
        "language": language_detected,
        "text": texte,
        "srt": segments_to_srt(result.get("segments", [])),
    }
