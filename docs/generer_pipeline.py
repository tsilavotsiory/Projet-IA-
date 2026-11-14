"""Genere docs/pipeline.png : le schema du pipeline adapte a NOTRE projet.

C'est le livrable n°1 demande par le prof ("Capture pipeline : l'architecture
complete"). Le schema du cours (scikit-learn -> model.pkl) est adapte ici :
notre modele est Whisper, deja pre-entraine par OpenAI.

Usage (depuis la racine du projet) :
    pip install pillow
    python docs/generer_pipeline.py

Le fichier docs/pipeline.png est regenere : l'equipe peut modifier ce script
puis relancer pour mettre le schema a jour (statuts, noms, etapes...).
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
W, H = 1800, 1060
FOND = "#ffffff"
ENCRE = "#1a2332"
GRIS = "#5b6676"
FLECHE = "#44506a"

FAIT = {"bord": "#2e9e5b", "fond": "#e8f7ee", "texte": "#1d7a43"}
A_FAIRE = {"bord": "#3b82c4", "fond": "#eaf3fb", "texte": "#226699"}
DONNEES = {"bord": "#8a94a6", "fond": "#f2f4f8", "texte": "#4a5568"}
USERS = {"bord": "#8b5cf6", "fond": "#f3eefe", "texte": "#6d3fd8"}
MONITOR = {"bord": "#e0662e", "fond": "#fdf0e7", "texte": "#c2410c"}
OPTION = {"bord": "#9aa4b2", "fond": "#fafbfc", "texte": "#6b7686"}

img = Image.new("RGB", (W, H), FOND)
d = ImageDraw.Draw(img)


def police(taille, gras=False):
    nom = "DejaVuSans-Bold.ttf" if gras else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + nom, taille)


def texte(x, y, contenu, taille=19, gras=False, couleur=ENCRE, centre=False):
    f = police(taille, gras)
    if centre:
        largeur = d.textlength(contenu, font=f)
        x -= largeur / 2
    d.text((x, y), contenu, font=f, fill=couleur)


def tete(x, y, direction, couleur, taille=13):
    """Petit triangle plein au bout d'une fleche."""
    if direction == "droite":
        pts = [(x, y), (x - taille, y - taille * 0.7), (x - taille, y + taille * 0.7)]
    elif direction == "gauche":
        pts = [(x, y), (x + taille, y - taille * 0.7), (x + taille, y + taille * 0.7)]
    elif direction == "bas":
        pts = [(x, y), (x - taille * 0.7, y - taille), (x + taille * 0.7, y - taille)]
    else:  # haut
        pts = [(x, y), (x - taille * 0.7, y + taille), (x + taille * 0.7, y + taille)]
    d.polygon(pts, fill=couleur)


def segment(a, b, couleur, largeur, pointille):
    if not pointille:
        d.line([a, b], fill=couleur, width=largeur)
        return
    x1, y1 = a
    x2, y2 = b
    longueur = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    if longueur == 0:
        return
    dx, dy = (x2 - x1) / longueur, (y2 - y1) / longueur
    pos = 0.0
    while pos < longueur:
        fin = min(pos + 12, longueur)
        d.line(
            [(x1 + dx * pos, y1 + dy * pos), (x1 + dx * fin, y1 + dy * fin)],
            fill=couleur,
            width=largeur,
        )
        pos = fin + 9


def fleche(points, couleur=FLECHE, largeur=4, pointille=False):
    """Fleche passant par une liste de points, tete sur le dernier segment."""
    for a, b in zip(points, points[1:]):
        segment(a, b, couleur, largeur, pointille)
    (x1, y1), (x2, y2) = points[-2], points[-1]
    if x2 > x1:
        tete(x2, y2, "droite", couleur)
    elif x2 < x1:
        tete(x2, y2, "gauche", couleur)
    elif y2 > y1:
        tete(x2, y2, "bas", couleur)
    else:
        tete(x2, y2, "haut", couleur)


def boite(x, y, w, h, titre, statut, lignes, style, pointille=False):
    d.rounded_rectangle(
        [x, y, x + w, y + h], radius=16, fill=style["fond"],
        outline=style["bord"], width=3,
    )
    if pointille:
        # re-dessine le contour en pointilles (optionnel)
        d.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=style["fond"])
        for a, b in [
            ((x + 16, y), (x + w - 16, y)), ((x + 16, y + h), (x + w - 16, y + h)),
            ((x, y + 16), (x, y + h - 16)), ((x + w, y + 16), (x + w, y + h - 16)),
        ]:
            segment(a, b, style["bord"], 3, True)
    texte(x + 18, y + 14, titre, 23, True)
    if statut:
        texte(x + 18, y + 52, statut, 19, True, style["texte"])
        debut = y + 88
    else:
        debut = y + 58
    for i, ligne in enumerate(lignes):
        texte(x + 18, debut + i * 27, ligne, 18, False, GRIS)


# ---------------------------------------------------------------- titre
texte(60, 34, "Pipeline MLOps — Audio → Sous-titres .srt (Whisper)", 34, True)
texte(60, 88, "Équipe de 6 · une personne par étape · github.com/tsilavotsiory/Projet-IA-", 21, False, GRIS)

# ---------------------------------------------------------------- legende
d.rounded_rectangle([1070, 148, 1098, 176], radius=6, fill=FAIT["fond"], outline=FAIT["bord"], width=3)
texte(1108, 150, "Fait (P1)", 18)
d.rounded_rectangle([1250, 148, 1278, 176], radius=6, fill=A_FAIRE["fond"], outline=A_FAIRE["bord"], width=3)
texte(1288, 150, "À faire (P2–P6)", 18)
d.rounded_rectangle([1490, 148, 1518, 176], radius=6, fill=OPTION["fond"])
segment((1490, 148), (1518, 148), OPTION["bord"], 3, True)
segment((1490, 176), (1518, 176), OPTION["bord"], 3, True)
segment((1490, 148), (1490, 176), OPTION["bord"], 3, True)
segment((1518, 148), (1518, 176), OPTION["bord"], 3, True)
texte(1528, 150, "Optionnel (si exigé)", 18)

# ---------------------------------------------------------------- rangée 1
boite(50, 250, 220, 180, "Données audio", None,
      ["data/*.mp3, .wav,", ".m4a…", "30 s de parole"], DONNEES)
boite(330, 250, 320, 180, "1. Modèle : Whisper", "P1 · FAIT",
      ["src/transcribe.py", "audio → segments → .srt", "(pré-entraîné OpenAI)"], FAIT)
boite(710, 250, 300, 180, "2. API FastAPI", "P2 · À FAIRE",
      ["POST /transcribe", "upload → JSON + .srt", "GET /health"], A_FAIRE)
boite(1070, 250, 300, 180, "3. CI/CD GitHub", "P3 · À FAIRE",
      ["GitHub Actions", "tests à chaque push", "+ build auto"], A_FAIRE)
boite(1430, 250, 320, 180, "4. Build Docker", "P4 · À FAIRE",
      ["Dockerfile", "Python + ffmpeg", "+ Whisper + API"], A_FAIRE)

fleche([(270, 340), (330, 340)])
fleche([(650, 340), (710, 340)])
fleche([(1010, 340), (1070, 340)])
fleche([(1370, 340), (1430, 340)])

# ---------------------------------------------------------------- optionnels
boite(330, 128, 320, 94, "DVC (optionnel)", None, ["versionner les audios"], OPTION, pointille=True)
fleche([(490, 222), (490, 250)], OPTION["bord"], 3, True)
boite(330, 456, 320, 94, "MLflow (optionnel)", None, ["comparer tiny/base/small"], OPTION, pointille=True)
fleche([(490, 456), (490, 430)], OPTION["bord"], 3, True)

# ---------------------------------------------------------------- rangée 2
fleche([(1590, 430), (1590, 590)])
texte(1604, 495, "image Docker", 17, False, GRIS)
boite(1430, 590, 320, 180, "5. Deploy : HF Spaces", "P5 · À FAIRE",
      ["Hugging Face Spaces", "démo publique (Docker)", "→ lien à rendre au prof"], A_FAIRE)
boite(1070, 590, 300, 180, "Utilisateurs", None,
      ["uploadent un audio,", "reçoivent le texte", "et les sous-titres .srt"], USERS)
fleche([(1430, 680), (1370, 680)])

# ---------------------------------------------------------------- monitoring
boite(430, 860, 700, 160, "6. Monitoring : Evidently AI + logs", "P6 · À FAIRE",
      ["durée audio · langue détectée · erreurs · latence · data drift",
       "rapport HTML + boucle d'amélioration"], MONITOR)
fleche([(860, 430), (860, 860)], MONITOR["bord"], 3, True)
texte(874, 620, "logs de requêtes", 17, False, MONITOR["texte"])
fleche([(1590, 770), (1590, 940), (1130, 940)], MONITOR["bord"], 3, True)
texte(1250, 908, "métriques prod", 17, False, MONITOR["texte"])
fleche([(430, 940), (160, 940), (160, 430)], MONITOR["bord"], 3, True)
texte(60, 975, "Boucle d'amélioration :", 17, True, MONITOR["texte"])
texte(60, 999, "dérive → données / modèle", 16, False, MONITOR["texte"])

sortie = ICI / "pipeline.png"
img.save(sortie)
print(f"Schema genere : {sortie}")
