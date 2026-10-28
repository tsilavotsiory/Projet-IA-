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
import re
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

from src.languages import (  # noqa: E402
    LANGUAGES,
    format_languages,
    language_name,
    normalize_language,
    suggestions,
)
from src.subtitles import write_srt, write_txt  # noqa: E402

# Whisper lit l'audio via ffmpeg : tout ce que ffmpeg sait ouvrir marche.
SUPPORTED_EXTENSIONS = {
    ".mp3", ".wav", ".m4a", ".m4b", ".aac", ".ogg", ".oga", ".opus",
    ".flac", ".wma", ".aiff", ".aif", ".amr", ".3gp",
    ".mp4", ".webm", ".mkv", ".mov",
}

# Langues pour lesquelles Whisper a tres peu de donnees d'entrainement :
# la transcription sera souvent approximative, meme avec un gros modele.
LOW_RESOURCE_WARNING = {
    "mg": "malagasy",
    "mi": "maori",
    "haw": "hawaien",
    "ln": "lingala",
    "bo": "tibetain",
    "sa": "sanskrit",
    "nn": "nynorsk",
    "oc": "occitan",
    "yi": "yiddish",
    "ba": "bachkir",
}

# Tous les modeles proposes par openai-whisper (whisper._MODELS)
WHISPER_MODELS = [
    "tiny", "tiny.en",
    "base", "base.en",
    "small", "small.en",
    "medium", "medium.en",
    "large-v1", "large-v2", "large-v3", "large", "large-v3-turbo", "turbo",
]

# Les modeles ".en" ne comprennent que l'anglais
ENGLISH_ONLY_MODELS = {m for m in WHISPER_MODELS if m.endswith(".en")}


def detect_repetition(text: str, min_repeats: int = 3, max_words: int = 8):
    """Detecte les boucles typiques de Whisper ("blabla blabla blabla").

    Whisper, quand il ne comprend pas (langue peu dotee, musique, silence),
    repete la meme phrase en boucle. On renvoie la phrase repetee, ou None.
    """
    # cas 1 : un meme caractere repete en masse ("wwwwwwwwwww...")
    longue_chaine = re.search(r"(\S)\1{14,}", text)
    if longue_chaine:
        return longue_chaine.group(0)[:20] + "..."

    # cas 2 : une suite de mots repetee en boucle
    mots = text.split()
    if len(mots) < min_repeats * 2:
        return None
    # on cherche la plus longue suite de mots repetee >= min_repeats fois
    for taille in range(max_words, 0, -1):
        for debut in range(0, min(len(mots) - taille * min_repeats + 1, 200)):
            motif = mots[debut:debut + taille]
            suite = 0
            position = debut
            while mots[position:position + taille] == motif:
                suite += 1
                position += taille
            if suite >= min_repeats:
                return " ".join(motif)
    return None


def quality_warning(text: str, language: str | None):
    """Message d'avertissement si la sortie ressemble a une hallucination."""
    if not text or not text.strip():
        return (
            "La transcription est VIDE. Causes possibles : audio silencieux, trop court,\n"
            "  ou langue non reconnue. Essaie sans --language (detection automatique)."
        )
    motif = detect_repetition(text)
    avertissements = []
    if motif:
        avertissements.append(
            f"Repetitions detectees ('{motif}') : Whisper boucle, il ne comprend pas l'audio.\n"
            f"  -> relance avec --no-condition (evite les boucles)\n"
            f"  -> essaie un modele plus gros (--model small, puis medium)"
        )
    if language and language in LOW_RESOURCE_WARNING:
        avertissements.append(
            f"'{language_name(language)}' est une langue tres peu dotee dans Whisper :\n"
            f"  le texte est souvent faux meme avec --model large.\n"
            f"  -> pour un vrai resultat : modele specialise (voir README)"
        )
    return "\n".join(avertissements) if avertissements else None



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


def detect_language_only(audio_path, model_name: str = "base", top: int = 5):
    """Affiche ce que Whisper croit entendre comme langue (top N probabilites).

    Utile quand le texte obtenu est incomprehensible : on voit si l'audio est
    acoustiquement reconnu comme malagasy, anglais, etc.
    """
    audio_path = Path(audio_path)
    if not audio_path.is_file():
        raise FileNotFoundError(f"Fichier audio introuvable : {audio_path}")
    _check_ffmpeg()
    try:
        import whisper
    except ImportError as error:
        raise SystemExit(
            "Whisper n'est pas installe dans l'environnement Python actif.\n"
            "Depuis la racine du projet :  pip install -r requirements.txt"
        ) from error

    model = whisper.load_model(model_name)
    audio = whisper.pad_or_trim(whisper.load_audio(str(audio_path)))
    mel = whisper.log_mel_spectrogram(audio).to(model.device)
    _, probas = model.detect_language(mel)

    classement = sorted(probas.items(), key=lambda kv: kv[1], reverse=True)[:top]
    print(f"Langues detectees par Whisper ({model_name}) sur {audio_path} :")
    for code, probabilite in classement:
        print(f"  {code:<4} {language_name(code):<20} {probabilite * 100:5.1f} %")
    meilleur = classement[0][0] if classement else "?"
    print("")
    print(f"Langue la plus probable : {meilleur} ({language_name(meilleur)})")
    if meilleur == "mg" and classement[0][1] < 0.5:
        print("  -> le modele hesite : c'est typique d'une langue peu vue a l'entrainement")
    return classement


def transcribe_audio(
    audio_path,
    model_name: str = "base",
    language: str | None = None,
    output_dir=DEFAULT_OUTPUT_DIR,
    condition_on_previous_text: bool = True,
    initial_prompt: str | None = None,
) -> dict:
    """Charge Whisper, transcrit l'audio, ecrit le .srt et le .txt.

    condition_on_previous_text=False limite les boucles d'hallucination
    (utile pour les langues peu dotees et les audios difficiles).
    initial_prompt permet de donner le style/orthographe attendus.
    """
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
    options = {
        "language": language,
        "fp16": False,
        "condition_on_previous_text": condition_on_previous_text,
    }
    if initial_prompt:
        options["initial_prompt"] = initial_prompt
    result = model.transcribe(str(audio_path), **options)

    output_dir = Path(output_dir)
    srt_path = write_srt(result["segments"], output_dir / f"{audio_path.stem}.srt")
    txt_path = write_txt(result["text"], output_dir / f"{audio_path.stem}.txt")

    langue = result.get("language")
    print(f"Langue detectee : {langue or '?'} ({language_name(langue) if langue else 'inconnue'})")
    print(f"Sous-titres : {srt_path}")
    print(f"Texte brut  : {txt_path}")

    avertissement = quality_warning(result.get("text", ""), language)
    if avertissement:
        print("")
        print("ATTENTION - qualite de la transcription :")
        for ligne in avertissement.splitlines():
            print("  " + ligne)

    return {"srt": srt_path, "txt": txt_path, "result": result}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Transcrire un audio en sous-titres .srt avec Whisper")
    parser.add_argument(
        "audio",
        nargs="?",
        help="Fichier audio (.mp3, .wav, .m4a, .ogg, .flac, ...)",
    )
    parser.add_argument(
        "--model",
        default="base",
        choices=WHISPER_MODELS,
        help="Modele Whisper : tiny/base/small/medium/large-v3/turbo... "
             "(tiny = rapide pour tester, small = bon compromis, turbo = meilleur et rapide)",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Langue : code (fr, en, mg) ou nom (malagasy, french). Vide = detection automatique",
    )
    parser.add_argument("--output-dir", default=None, help="Dossier de sortie (defaut: outputs/ a la racine du projet)")
    parser.add_argument(
        "--no-condition",
        action="store_true",
        help="Evite les boucles de repetition (langues peu dotees, musique, bruit)",
    )
    parser.add_argument(
        "--prompt",
        default=None,
        help="Texte d'amorce : aide l'orthographe (ex: 'Sous-titres en malagasy officiel')",
    )
    parser.add_argument(
        "--detect-only",
        action="store_true",
        help="Affiche seulement la langue detectee (top 5), sans transcrire",
    )
    parser.add_argument(
        "--list-languages",
        action="store_true",
        help="Affiche les 99 langues comprises par Whisper, puis quitte",
    )
    args = parser.parse_args(argv)

    if args.list_languages:
        print(f"Whisper comprend {len(LANGUAGES)} langues (code=nom) :")
        print(format_languages())
        return 0

    if not args.audio:
        parser.error("il manque le fichier audio (ex: data/test.mp3)")

    # La langue est verifiee AVANT de charger le modele : erreur immediate,
    # sans attendre le telechargement de plusieurs centaines de Mo.
    language = None
    if args.language:
        language = normalize_language(args.language)
        if language is None:
            print(f"Erreur : langue inconnue -> {args.language!r}", file=sys.stderr)
            proches = suggestions(args.language)
            if proches:
                print(f"Langues proches   : {', '.join(proches)}", file=sys.stderr)
            print("Liste complete    : python -m src.transcribe --list-languages", file=sys.stderr)
            return 1
        if args.model in ENGLISH_ONLY_MODELS and language != "en":
            print(
                f"Erreur : le modele '{args.model}' ne comprend QUE l'anglais.\n"
                f"Utilise 'tiny', 'base', 'small', 'medium' ou 'large-v3' pour '{language}'.",
                file=sys.stderr,
            )
            return 1
        if language in LOW_RESOURCE_WARNING:
            print(
                f"ATTENTION : Whisper a tres peu de donnees pour "
                f"'{language_name(language)}' ({language}). Le texte risque d'etre faux\n"
                f"  -> essaie --model small ou medium, et compare avec la detection automatique\n"
                f"  -> pour un vrai resultat, voir README : modele specialise malagasy",
                file=sys.stderr,
            )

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

    # Un nom de fichier avec des espaces ou des parentheses casse la ligne de
    # commande si on oublie les guillemets : on previent tout de suite.
    if " " in audio_path.name:
        print(
            f"Remarque : le nom contient des espaces ({audio_path.name}).\n"
            f'  Pense aux guillemets : python -m src.transcribe "{audio_path}" ...',
            file=sys.stderr,
        )
    if audio_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        cible = audio_path.with_suffix(".mp3")
        print(
            f"Erreur : extension non supportee ({audio_path.suffix}).\n"
            f"Extensions acceptees : {', '.join(sorted(SUPPORTED_EXTENSIONS))}\n"
            f"Astuce : convertis le fichier avec ffmpeg, par exemple :\n"
            f'  ffmpeg -i "{audio_path}" "{cible}"',
            file=sys.stderr,
        )
        return 1



    if args.detect_only:
        detect_language_only(audio_path, model_name=args.model)
        return 0

    transcribe_audio(
        audio_path,
        model_name=args.model,
        language=language,
        output_dir=args.output_dir or DEFAULT_OUTPUT_DIR,
        condition_on_previous_text=not args.no_condition,
        initial_prompt=args.prompt,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
