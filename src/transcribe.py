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
import sys
from pathlib import Path

from src.subtitles import write_srt, write_txt

SUPPORTED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".mp4", ".webm"}


def transcribe_audio(
    audio_path,
    model_name: str = "base",
    language: str | None = None,
    output_dir="outputs",
) -> dict:
    """Charge Whisper, transcrit l'audio, ecrit le .srt et le .txt."""
    # Import ici (et pas en haut) : --help et les tests fonctionnent
    # meme si Whisper/PyTorch ne sont pas encore installes.
    try:
        import whisper
    except ImportError as error:
        raise SystemExit(
            "Whisper n'est pas installe. Lance d'abord :\n"
            "    pip install -r requirements.txt\n"
            "Et verifie que ffmpeg est installe sur ta machine."
        ) from error

    audio_path = Path(audio_path)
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
    parser.add_argument("--output-dir", default="outputs", help="Dossier de sortie (defaut: outputs)")
    args = parser.parse_args(argv)

    audio_path = Path(args.audio)
    if not audio_path.is_file():
        print(f"Erreur : fichier introuvable -> {audio_path}", file=sys.stderr)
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
        output_dir=args.output_dir,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
