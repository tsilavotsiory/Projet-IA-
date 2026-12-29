"""Journal des requetes de l'API (Personne 6 - Etape 6 Monitor).

Une ligne par requete, au format JSONL (un objet JSON par ligne),
dans monitoring/logs.jsonl par defaut.

Schema d'une ligne :
    {
      "timestamp": "2026-12-28T20:30:00+00:00",
      "duree_audio_s": 12.5,        # duree estimee de l'audio, en secondes
      "langue_detectee": "fr",      # langue detectee (ou choisie)
      "modele": "base",             # modele Whisper utilise
      "nb_mots": 42,                # nombre de mots transcrits
      "latence_s": 3.2,             # temps de reponse de l'API, en secondes
      "erreur": false,              # true si la requete a echoue
      "repetition_detectee": false  # true si Whisper a boucle (hallucination)
    }

Ce module ne depend que de la bibliotheque standard (+ detect_repetition
de la Personne 1) : il peut etre utilise et teste sans rien installer.
Pour changer l'endroit du journal : variable d'environnement
PROJET_IA_LOG_PATH, ou parametre chemin des fonctions.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from src.transcribe import detect_repetition

DOSSIER_MONITORING = Path(__file__).resolve().parent
FICHIER_DEFAUT = Path(
    os.environ.get("PROJET_IA_LOG_PATH", DOSSIER_MONITORING / "logs.jsonl")
)

CHAMPS = [
    "timestamp",
    "duree_audio_s",
    "langue_detectee",
    "modele",
    "nb_mots",
    "latence_s",
    "erreur",
    "repetition_detectee",
]


def evenement_reussi(
    duree_audio_s: float,
    langue_detectee: str | None,
    modele: str,
    texte: str,
    latence_s: float,
) -> dict:
    """Construit l'evenement de journal pour une transcription reussie."""
    texte = texte or ""
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "duree_audio_s": round(float(duree_audio_s or 0), 3),
        "langue_detectee": langue_detectee or "auto",
        "modele": modele,
        "nb_mots": len(texte.split()),
        "latence_s": round(float(latence_s or 0), 3),
        "erreur": False,
        "repetition_detectee": detect_repetition(texte) is not None,
    }


def evenement_erreur(
    langue_detectee: str | None,
    modele: str,
    latence_s: float,
    duree_audio_s: float = 0,
) -> dict:
    """Construit l'evenement de journal pour une requete en echec."""
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "duree_audio_s": round(float(duree_audio_s or 0), 3),
        "langue_detectee": langue_detectee or "auto",
        "modele": modele,
        "nb_mots": 0,
        "latence_s": round(float(latence_s or 0), 3),
        "erreur": True,
        "repetition_detectee": False,
    }


def enregistrer_evenement(evenement: dict, chemin=None) -> Path:
    """Ajoute une ligne JSON dans le fichier journal (cree les dossiers si besoin)."""
    chemin = Path(chemin) if chemin else FICHIER_DEFAUT
    chemin.parent.mkdir(parents=True, exist_ok=True)
    ligne = {champ: evenement.get(champ) for champ in CHAMPS}
    with chemin.open("a", encoding="utf-8") as fichier:
        fichier.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return chemin


def lire_evenements(chemin=None) -> list[dict]:
    """Lit toutes les lignes du journal. Liste vide si le fichier n'existe pas."""
    chemin = Path(chemin) if chemin else FICHIER_DEFAUT
    if not chemin.is_file():
        return []
    evenements = []
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if ligne:
            evenements.append(json.loads(ligne))
    return evenements
