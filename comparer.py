"""comparer.py - Compare deux transcriptions cote a cote.

Sert a repondre a la question : "Whisper entend-il vraiment du malagasy, ou
invente-t-il ?" On transcrit le MEME audio dans deux langues (mg et fr) et on
compare les textes + des statistiques simples.

Utilisation (depuis la racine du projet) :

    python comparer.py outputs\\test1_mg_small.txt outputs\\test1_fr_small.txt

    # ou avec des libelles explicites
    python comparer.py --noms "MALAGASY (mg)" "FRANCAIS (fr)" outputs\\a.txt outputs\\b.txt

Indicateurs affiches :
    - nombre de mots
    - diversite : mots uniques / mots totaux (une hallucination tourne en boucle,
      donc la diversite s'effondre)
    - boucle detectee (meme phrase repetee 3 fois ou plus)
    - mots les plus frequents
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

try:
    from src.transcribe import detect_repetition
except ImportError:  # pragma: no cover
    def detect_repetition(text, **kwargs):
        return None

MOTS_VIDES = {
    "le", "la", "les", "un", "une", "des", "de", "du", "et", "a", "au", "aux",
    "en", "il", "elle", "ils", "elles", "je", "tu", "on", "nous", "vous",
    "the", "a", "an", "and", "to", "of", "in", "is", "it", "you", "i",
    "ny", "sy", "no", "fa", "dia",
}


def lire(chemin) -> str:
    chemin = Path(chemin)
    if not chemin.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {chemin}")
    return chemin.read_text(encoding="utf-8", errors="replace")


def statistiques(texte: str) -> dict:
    mots = re.findall(r"[^\W\d_]+", texte.lower(), flags=re.UNICODE)
    total = len(mots)
    uniques = len(set(mots))
    contenu = [m for m in mots if m not in MOTS_VIDES and len(m) > 2]
    return {
        "total": total,
        "uniques": uniques,
        "diversite": (uniques / total * 100) if total else 0.0,
        "boucle": detect_repetition(texte),
        "frequents": Counter(contenu).most_common(5),
    }


def ligne_cote_a_cote(gauche: str, droite: str, largeur: int = 58) -> list:
    def decouper(texte, largeur):
        mots, lignes, courante = texte.split(), [], ""
        for mot in mots:
            if len(courante) + len(mot) + 1 > largeur:
                lignes.append(courante)
                courante = mot
            else:
                courante = f"{courante} {mot}".strip()
        if courante:
            lignes.append(courante)
        return lignes or [""]

    g = decouper(gauche, largeur)
    d = decouper(droite, largeur)
    hauteur = max(len(g), len(d))
    g += [""] * (hauteur - len(g))
    d += [""] * (hauteur - len(d))
    return [f"{gl:<{largeur}} | {dl}" for gl, dl in zip(g, d)]


def afficher(chemin, nom, texte, stats):
    print(f"### {nom}")
    print(f"    fichier        : {chemin}")
    print(f"    mots           : {stats['total']}  (uniques : {stats['uniques']})")
    print(f"    diversite      : {stats['diversite']:.1f} %  (bas = texte qui tourne en rond)")
    if stats["boucle"]:
        print(f"    BOUCLE         : oui -> '{stats['boucle']}'")
    else:
        print("    boucle         : non detectee")
    if stats["frequents"]:
        top = ", ".join(f"{m}({n})" for m, n in stats["frequents"])
        print(f"    mots frequents : {top}")
    extrait = " ".join(texte.split())[:300]
    print(f"    debut          : {extrait if extrait else '(vide)'}")
    print()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Compare deux transcriptions cote a cote")
    parser.add_argument("fichiers", nargs=2, help="Deux fichiers .txt a comparer")
    parser.add_argument("--noms", nargs=2, default=None, help="Libelles des deux fichiers")
    parser.add_argument("--cote-a-cote", action="store_true", help="Affiche les deux textes en colonnes")
    args = parser.parse_args(argv)

    try:
        textes = [lire(f) for f in args.fichiers]
    except FileNotFoundError as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1

    noms = args.noms or [Path(f).name for f in args.fichiers]
    stats = [statistiques(t) for t in textes]

    print("=" * 78)
    print("COMPARAISON DE DEUX TRANSCRIPTIONS")
    print("=" * 78)
    print()
    for chemin, nom, texte, st in zip(args.fichiers, noms, textes, stats):
        afficher(chemin, nom, texte, st)

    print("-" * 78)
    print(f"{'INDICATEUR':<26}{noms[0][:22]:<24}{noms[1][:22]}")
    print("-" * 78)
    print(f"{'mots':<26}{stats[0]['total']:<24}{stats[1]['total']}")
    print(f"{'mots uniques':<26}{stats[0]['uniques']:<24}{stats[1]['uniques']}")
    print(f"{'diversite (%)':<26}{stats[0]['diversite']:<24.1f}{stats[1]['diversite']:.1f}")
    print(f"{'boucle detectee':<26}{('oui' if stats[0]['boucle'] else 'non'):<24}"
          f"{'oui' if stats[1]['boucle'] else 'non'}")
    print("-" * 78)

    print()
    print("Comment lire :")
    print("  - Une diversite tres basse (< 35 %) + une boucle = hallucination.")
    print("  - Si la version francaise du MEME audio est propre et lisible alors")
    print("    que la version malagasy ne l'est pas, le probleme est la langue")
    print("    (couverture de Whisper), pas l'audio ni le pipeline.")

    if args.cote_a_cote:
        print()
        print("=" * 78)
        print("COTE A COTE")
        print("=" * 78)
        print(f"{noms[0][:56]:<58} | {noms[1][:40]}")
        print("-" * 100)
        for ligne in ligne_cote_a_cote(" ".join(textes[0].split()), " ".join(textes[1].split())):
            print(ligne)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
