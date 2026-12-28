"""API FastAPI - upload audio -> transcription + sous-titres .srt.

Personne 2 - Etape 2 du pipeline (voir PLAN_EQUIPE.md, fiche P2).

Lancer en local (depuis la racine du projet) :
    pip install -r requirements.txt        # Whisper (Personne 1)
    pip install -r requirements-api.txt    # FastAPI, Uvicorn, multipart
    uvicorn api.main:app --reload

Puis ouvrir http://localhost:8000/docs (page de test automatique).

Endpoints :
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

from src.languages import normalize_language, suggestions
from src.subtitles import segments_to_srt
from src.transcribe import ENGLISH_ONLY_MODELS, SUPPORTED_EXTENSIONS, WHISPER_MODELS

# Taille maximale d'un fichier audio envoye (25 Mo)
MAX_FILE_SIZE = 25 * 1024 * 1024

app = FastAPI(title="Projet IA - Transcripteur audio", version="1.0.0")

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
