"""detecter.py - Quelle langue Whisper entend-il dans cet audio ?

Utilisation (depuis la racine du projet) :
    python detecter.py
    python detecter.py data/test1.m4a
    python detecter.py data/ma_voix.m4a --model base

A quoi ca sert : quand la transcription est incomprehensible, on regarde si
Whisper reconnait la langue de l'audio. C'est la difference entre
"il entend malagasy mais ne sait pas l'ecrire" et "ce n'est pas de la parole".
"""

import argparse
import sys
from pathlib import Path

try:  # noms de langues lisibles (src/languages.py)
    from src.languages import language_name
except ImportError:  # pragma: no cover - si le fichier est lance seul
    def language_name(code):
        return code


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Detecte la langue d'un audio avec Whisper")
    parser.add_argument("audio", nargs="?", default="data/test1.m4a", help="Fichier audio (defaut: data/test1.m4a)")
    parser.add_argument("--model", default="tiny", help="Modele Whisper (defaut: tiny)")
    parser.add_argument("--top", type=int, default=5, help="Nombre de langues a afficher (defaut: 5)")
    args = parser.parse_args(argv)

    audio_path = Path(args.audio)
    if not audio_path.is_file():
        print(f"Erreur : fichier introuvable -> {audio_path}", file=sys.stderr)
        print("Astuce : lance la commande depuis la racine du projet (D:\\Projet IA).", file=sys.stderr)
        return 1

    try:
        import whisper
    except ImportError:
        print("Whisper n'est pas installe : pip install -r requirements.txt", file=sys.stderr)
        return 1

    print(f"Analyse de {audio_path} avec le modele '{args.model}' ...")
    model = whisper.load_model(args.model)

    # Whisper analyse les 30 premieres secondes pour deviner la langue
    audio = whisper.pad_or_trim(whisper.load_audio(str(audio_path)))
    mel = whisper.log_mel_spectrogram(audio).to(model.device)
    _, probas = model.detect_language(mel)

    classement = sorted(probas.items(), key=lambda kv: kv[1], reverse=True)[: args.top]
    print("")
    print(f"{'CODE':<6}{'LANGUE':<22}{'PROBABILITE'}")
    print("-" * 46)
    for code, probabilite in classement:
        print(f"{code:<6}{language_name(code):<22}{probabilite * 100:5.1f} %")

    meilleur, score = classement[0]
    print("")
    print(f"=> Langue la plus probable : {meilleur} - {language_name(meilleur)} ({score * 100:.1f} %)")

    if score < 0.5:
        print("   Le modele hesite beaucoup (score < 50 %).")
        print("   -> typique d'une langue peu vue a l'entrainement, de musique, ou de bruit.")
    elif score > 0.9:
        print("   Le modele est sur de lui.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
