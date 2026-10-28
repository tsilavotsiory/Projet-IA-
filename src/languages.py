"""Langues comprises par Whisper (99 langues) - sans importer whisper.

Cette liste vient de whisper/tokenizer.py (LANGUAGES) du depot openai/whisper.
Elle est recopiee ici pour verifier une langue AVANT de charger le modele :
`--help`, `--list-languages` et les tests fonctionnent donc meme si
Whisper/PyTorch ne sont pas installes.

Qualite : Whisper est multilingue, mais les langues avec peu de donnees
d'entrainement (dont le malagasy, code "mg") donnent des resultats mediocres.
Voir README, section "Tester plusieurs langues".
"""

import difflib

# code ISO 639-1 (celui que Whisper attend) -> nom de la langue
LANGUAGES = {
    "en": "english",
    "zh": "chinese",
    "de": "german",
    "es": "spanish",
    "ru": "russian",
    "ko": "korean",
    "fr": "french",
    "ja": "japanese",
    "pt": "portuguese",
    "tr": "turkish",
    "pl": "polish",
    "ca": "catalan",
    "nl": "dutch",
    "ar": "arabic",
    "sv": "swedish",
    "it": "italian",
    "id": "indonesian",
    "hi": "hindi",
    "fi": "finnish",
    "vi": "vietnamese",
    "he": "hebrew",
    "uk": "ukrainian",
    "el": "greek",
    "ms": "malay",
    "cs": "czech",
    "ro": "romanian",
    "da": "danish",
    "hu": "hungarian",
    "ta": "tamil",
    "no": "norwegian",
    "th": "thai",
    "ur": "urdu",
    "hr": "croatian",
    "bg": "bulgarian",
    "lt": "lithuanian",
    "la": "latin",
    "mi": "maori",
    "ml": "malayalam",
    "cy": "welsh",
    "sk": "slovak",
    "te": "telugu",
    "fa": "persian",
    "lv": "latvian",
    "bn": "bengali",
    "sr": "serbian",
    "az": "azerbaijani",
    "sl": "slovenian",
    "kn": "kannada",
    "et": "estonian",
    "mk": "macedonian",
    "br": "breton",
    "eu": "basque",
    "is": "icelandic",
    "hy": "armenian",
    "ne": "nepali",
    "mn": "mongolian",
    "bs": "bosnian",
    "kk": "kazakh",
    "sq": "albanian",
    "sw": "swahili",
    "gl": "galician",
    "mr": "marathi",
    "pa": "punjabi",
    "si": "sinhala",
    "km": "khmer",
    "sn": "shona",
    "yo": "yoruba",
    "so": "somali",
    "af": "afrikaans",
    "oc": "occitan",
    "ka": "georgian",
    "be": "belarusian",
    "tg": "tajik",
    "sd": "sindhi",
    "gu": "gujarati",
    "am": "amharic",
    "yi": "yiddish",
    "lo": "lao",
    "uz": "uzbek",
    "fo": "faroese",
    "ht": "haitian creole",
    "ps": "pashto",
    "tk": "turkmen",
    "nn": "nynorsk",
    "mt": "maltese",
    "sa": "sanskrit",
    "lb": "luxembourgish",
    "my": "myanmar",
    "bo": "tibetan",
    "tl": "tagalog",
    "mg": "malagasy",
    "as": "assamese",
    "tt": "tatar",
    "haw": "hawaiian",
    "ln": "lingala",
    "ha": "hausa",
    "ba": "bashkir",
    "jw": "javanese",
    "su": "sundanese",
    "yue": "cantonese",
}

# Alias courants (ISO 639-3, noms francais) -> code Whisper
ALIASES = {
    "mlg": "mg",        # malagasy (ISO 639-3)
    "mga": "mg",
    "fra": "fr",
    "fre": "fr",
    "francais": "fr",
    "eng": "en",
    "anglais": "en",
    "ita": "it",
    "esp": "es",
    "spa": "es",
    "deu": "de",
    "ger": "de",
    "allemand": "de",
    "por": "pt",
    "zho": "zh",
    "chi": "zh",
    "ara": "ar",
    "rus": "ru",
    "swa": "sw",
    "sna": "sn",
    "yor": "yo",
}


def normalize_language(value):
    """Accepte 'mg', 'MG', 'malagasy', 'mlg', 'francais', 'Francais'...

    Renvoie le code Whisper (ex: 'mg'), ou None si la langue est inconnue.
    """
    if not value:
        return None
    code = value.strip().lower().replace("\u00e7", "c")
    if code in LANGUAGES:
        return code
    if code in ALIASES:
        return ALIASES[code]
    for known_code, name in LANGUAGES.items():
        if code == name:
            return known_code
    # faute de frappe legere : 'malagas', 'frensh'
    proches = difflib.get_close_matches(code, list(LANGUAGES.values()), n=1, cutoff=0.75)
    if proches:
        for known_code, name in LANGUAGES.items():
            if name == proches[0]:
                return known_code
    return None


def language_name(code):
    """'mg' -> 'malagasy' (ou le code lui-meme si inconnu)."""
    return LANGUAGES.get(code, code)


def suggestions(value, n=3):
    """Codes proches, pour un message d'erreur utile."""
    if not value:
        return []
    code = value.strip().lower()
    candidats = list(LANGUAGES) + list(LANGUAGES.values()) + list(ALIASES)
    return difflib.get_close_matches(code, candidats, n=n, cutoff=0.5)


def format_languages(per_line=6):
    """Liste lisible : 'mg=malagasy  fr=french  ...'"""
    items = ["%s=%s" % (c, n) for c, n in sorted(LANGUAGES.items(), key=lambda kv: kv[1])]
    lignes = ["  ".join(items[i:i + per_line]) for i in range(0, len(items), per_line)]
    return "\n".join(lignes)
