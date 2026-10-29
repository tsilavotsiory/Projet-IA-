"""Tests de comparer.py (aucune dependance a Whisper).

Lancement depuis la racine du projet :
    python -m unittest discover -s tests -v
"""

import tempfile
import unittest
from pathlib import Path

from comparer import ligne_cote_a_cote, statistiques


class TestComparer(unittest.TestCase):
    def test_statistiques_texte_normal(self):
        # 8 mots, dont "le" deux fois -> 7 mots uniques
        stats = statistiques("Bonjour tout le monde. Bienvenue dans le projet.")
        self.assertEqual(stats["total"], 8)
        self.assertEqual(stats["uniques"], 7)
        self.assertAlmostEqual(stats["diversite"], 87.5)
        self.assertIsNone(stats["boucle"])

    def test_statistiques_hallucination(self):
        # Texte qui tourne en rond : diversite basse attendue
        texte = " ".join(["blabla blabla blabla"] * 12)
        stats = statistiques(texte)
        self.assertLess(stats["diversite"], 20)
        self.assertIsNotNone(stats["boucle"])

    def test_texte_vide(self):
        stats = statistiques("")
        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["diversite"], 0.0)

    def test_cote_a_cote(self):
        lignes = ligne_cote_a_cote("un deux trois", "quatre cinq six", largeur=10)
        self.assertTrue(lignes)
        for ligne in lignes:
            self.assertIn("|", ligne)
            gauche, droite = ligne.split(" | ")
            self.assertLessEqual(len(gauche), 10)


if __name__ == "__main__":
    unittest.main()
