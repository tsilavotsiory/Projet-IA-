"""Transcripteur audio -> sous-titres avec Whisper (OpenAI, open-source).

Personne 1 - Etape 1 : coeur du projet.

Exemple :
    python -m src.transcribe data/test.mp3 --model tiny --language fr

Resultat dans outputs/ :
    test.srt   <- fichier sous-titre demande (avec les temps)
    test.txt   <- texte brut, en bonus

Les etapes suivantes (FastAPI, Docker, CI/CD, Deploy, Evidently)
appelleront ce fichier : elles ne sont PAS a faire ici.
"""

import argparse
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs"

# Permet aussi de lancer le fichier directement (python src/transcribe.py ...),
# pas seulement avec "python -m src.transcribe". Dans ce cas Python ne connait
# pas encore le paquet "src" : on ajoute la racine du projet au chemin.
if __package__ in (None, ""):
    sys.path.insert(0, str(PROJECT_ROOT))

from src.subtitles import write_srt, write_txt  # noqa: E402

SUPPORTED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".mp4", ".webm"}


def _check_ffmpeg() -> None:
    """Verifie que ffmpeg est disponible avant de charger un gros modele."""
    if shutil.which("ffmpeg") is None:
        raise SystemExit(
            "ffmpeg est introuvable : Whisper en a besoin pour lire l'audio.\n"
            "Ce n'est pas un paquet pip. Installation :\n"
            "  Windows : winget install ffmpeg   (puis rouvre VS Code)\n"
            "  macOS   : brew install ffmpeg\n"
            "  Ubuntu  : sudo apt install ffmpeg\n"
            "Verifie ensuite avec : ffmpeg -version"
        )


def transcribe_audio(
    audio_path,
    model_name: str = "base",
    language: str | None = None,
    output_dir=DEFAULT_OUTPUT_DIR,
) -> dict:
    """Charge Whisper, transcrit l'audio, ecrit le .srt et le .txt."""
    audio_path = Path(audio_path)
    if not audio_path.is_file():
        raise FileNotFoundError(f"Fichier audio introuvable : {audio_path}")

    _check_ffmpeg()

    # Import ici (et pas en haut) : --help et les tests fonctionnent
    # meme si Whisper/PyTorch ne sont pas encore installes.
    try:
        import whisper
    except ImportError as error:
        raise SystemExit(
            "Whisper n'est pas installe dans l'environnement Python actif.\n"
            "Depuis la racine du projet (le dossier qui contient requirements.txt) :\n"
            "    pip install -r requirements.txt\n"
            "Et verifie que ffmpeg est installe sur ta machine."
        ) from error

    print(f"Chargement du modele Whisper '{model_name}' (1er lancement = telechargement)...")
    model = whisper.load_model(model_name)

    print(f"Transcription de {audio_path} ...")
    # fp16=False : evite une erreur/avertissement sur CPU (cas le plus courant)
    result = model.transcribe(str(audio_path), language=language, fp16=False)

    output_dir = Path(output_dir)
    srt_path = write_srt(result["segments"], output_dir / f"{audio_path.stem}.srt")
    txt_path = write_txt(result["text"], output_dir / f"{audio_path.stem}.txt")

    print(f"Langue detectee : {result.get('language', '?')}")
    print(f"Sous-titres : {srt_path}")
    print(f"Texte brut  : {txt_path}")
    return {"srt": srt_path, "txt": txt_path, "result": result}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Transcrire un audio en sous-titres .srt avec Whisper")
    parser.add_argument("audio", help="Fichier audio (.mp3, .wav, .m4a, .ogg, .flac, ...)")
    parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Taille du modele : tiny = rapide pour tester, base/small = meilleur texte (defaut: base)",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Code langue, ex: fr, en, MG... Laisser vide = detection automatique",
    )
    parser.add_argument("--output-dir", default=None, help="Dossier de sortie (defaut: outputs/ a la racine du projet)")
    args = parser.parse_args(argv)

    audio_path = Path(args.audio)
    if not audio_path.is_file():
        print(f"Erreur : fichier introuvable -> {audio_path}", file=sys.stderr)
        print(
            "Astuce : lance la commande depuis la RACINE du projet "
            "(le dossier qui contient requirements.txt, src/, tests/).\n"
            "Si tu es dans src/, remonte d'abord avec :  cd ..",
            file=sys.stderr,
        )
        return 1
    if audio_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        print(
            f"Erreur : extension non supportee ({audio_path.suffix}). "
            f"Extensions acceptees : {', '.join(sorted(SUPPORTED_EXTENSIONS))}",
            file=sys.stderr,
        )
        return 1

    transcribe_audio(
        audio_path,
        model_name=args.model,
        language=args.language,
        output_dir=args.output_dir or DEFAULT_OUTPUT_DIR,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
