"""Audio2SRT-Whisper — endpoint API (etape 2 du pipeline MLOps).

Expose le coeur Whisper de ``src/transcribe.py`` en HTTP :

    GET  /health     -> {"status": "ok"}
    POST /transcribe -> upload d'un fichier audio, renvoie
                        {language, text, srt, segments, ...}

Lancement (depuis la racine du projet) :
    pip install -r requirements.txt
    uvicorn api.main:app --reload --port 8000
    # puis http://localhost:8000/docs (Swagger)

Le modele Whisper est charge UNE seule fois par nom de modele
(cache en memoire), pas a chaque requete. L'import de ``whisper``
(et donc de PyTorch) est paresseux : ``--help``, les tests et
/health fonctionnent sans le modele installe.

API de test : les tests remplacent ``run_transcription`` par un faux,
donc aucun modele n'est telecharge pendant ``python -m unittest``.
"""

import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

# Permet aussi `python api/main.py` (le paquet `src` est alors a ajouter).
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.languages import language_name, normalize_language  # noqa: E402
from src.subtitles import segments_to_srt  # noqa: E402
from src.transcribe import (  # noqa: E402
    ENGLISH_ONLY_MODELS,
    SUPPORTED_EXTENSIONS,
    WHISPER_MODELS,
    quality_warning,
)

MAX_UPLOAD_MB = int(os.environ.get("AUDIO2SRT_MAX_UPLOAD_MB", "25"))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024

app = FastAPI(
    title="Audio2SRT-Whisper",
    description=(
        "Transcription audio (Whisper) en texte + sous-titres .srt. "
        "Envoie un fichier audio en POST /transcribe."
    ),
    version="0.1.0",
)

# Cache des modeles charges : {nom_modele: modele_whisper}
_MODEL_CACHE = {}


def get_model(model_name: str):
    """Charge le modele Whisper une seule fois par nom (cache memoire)."""
    if model_name not in _MODEL_CACHE:
        import whisper  # import paresseux : pas de PyTorch pour /health

        _MODEL_CACHE[model_name] = whisper.load_model(model_name)
    return _MODEL_CACHE[model_name]


def run_transcription(audio_path, model_name: str, language) -> dict:
    """Transcrit un fichier audio deja enregistre temporairement.

    ``condition_on_previous_text=False`` : evite les boucles de repetition
    de Whisper sur les chansons et les langues peu dotees (cf. README).

    Point d'injection des tests : ils remplacent cette fonction, donc
    aucun modele n'est telecharge pendant les tests unitaires.
    """
    model = get_model(model_name)
    return model.transcribe(
        str(audio_path),
        language=language,
        fp16=False,
        condition_on_previous_text=False,
    )


@app.get("/")
def racine():
    return {
        "name": "Audio2SRT-Whisper",
        "description": "Audio -> texte + sous-titres .srt (Whisper)",
        "docs": "/docs",
        "health": "/health",
        "transcribe": "POST /transcribe",
    }


@app.get("/health")
def health():
    return {"status": "ok", "models_loaded": sorted(_MODEL_CACHE)}


@app.post("/transcribe")
def transcribe(
    file: UploadFile = File(..., description="Fichier audio (.mp3, .wav, .m4a, .aac...)"),
    model: str = Form("tiny", description="Modele Whisper : tiny, base, small..."),
    language: str = Form("", description="Langue : fr, en, mg... (vide = detection auto)"),
):
    # --- validations (avant tout chargement de modele) -------------------
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=(
                f"Extension non supportee ({suffix or 'aucune'}). "
                f"Acceptees : {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
            ),
        )
    if model not in WHISPER_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"Modele inconnu ({model!r}). Choix : {', '.join(WHISPER_MODELS)}",
        )
    langue = normalize_language(language) if language else None
    if language and langue is None:
        raise HTTPException(
            status_code=400,
            detail=f"Langue inconnue ({language!r}). Exemples : fr, en, mg, malagasy.",
        )
    if model in ENGLISH_ONLY_MODELS and langue not in (None, "en"):
        raise HTTPException(
            status_code=400,
            detail=f"Le modele '{model}' ne comprend que l'anglais.",
        )

    # --- lecture bornee de l'upload -------------------------------------
    contenu = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(contenu) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Fichier trop volumineux (max {MAX_UPLOAD_MB} Mo).",
        )
    if not contenu:
        raise HTTPException(status_code=400, detail="Fichier audio vide.")

    # --- transcription (modele charge une seule fois, via le cache) -----
    chemin = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(contenu)
            chemin = tmp.name
        result = run_transcription(chemin, model, langue)
    except HTTPException:
        raise
    except Exception as exc:  # whisper absent, ffmpeg absent, audio illisible...
        raise HTTPException(status_code=500, detail=f"Echec de transcription : {exc}") from exc
    finally:
        if chemin and os.path.exists(chemin):
            os.unlink(chemin)

    texte = (result.get("text") or "").strip()
    langue_detectee = result.get("language") or langue
    segments = [
        {
            "start": round(float(seg.get("start", 0.0)), 3),
            "end": round(float(seg.get("end", 0.0)), 3),
            "text": str(seg.get("text", "")).strip(),
        }
        for seg in result.get("segments", [])
    ]
    return {
        "filename": file.filename,
        "model": model,
        "language": langue_detectee,
        "language_name": language_name(langue_detectee) if langue_detectee else None,
        "text": texte,
        "srt": segments_to_srt(result.get("segments", [])),
        "segments": segments,
        "warning": quality_warning(texte, langue or langue_detectee),
    }
