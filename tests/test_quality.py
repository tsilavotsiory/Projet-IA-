"""Tests de detection des boucles d'hallucination de Whisper (sans Whisper).

Lancement depuis la racine du projet :
    python -m unittest discover -s tests -v
"""

import unittest

from src.transcribe import detect_repetition, quality_warning


class TestRepetition(unittest.TestCase):
    def test_texte_normal(self):
        self.assertIsNone(detect_repetition("Bonjour tout le monde. Bienvenue dans le projet."))
        self.assertIsNone(detect_repetition(""))

    def test_boucle_reelle_observee(self):
        # Sortie reelle obtenue sur un audio malagasy avec --model tiny
        texte = (
            "What is your full hat? Are you doing this? Watchanli lu ku a yznaam "
            "Fad faiin numena lu ku a yzna Watchanli lu ku a yznaam "
            "Watchanli lu ku a yznaam Watchanli lu ku a yznaam"
        )
        self.assertEqual(detect_repetition(texte), "Watchanli lu ku a yznaam")

    def test_boucle_de_mots_observee_dans_une_chanson(self):
        # Sortie reelle sur data/test1.m4a (chanson malagasy, modele tiny)
        texte = "Aura Zechmanana Aura Zechmanana Aura Zechmanana Aura Zechmanana Aura Aura"
        self.assertEqual(detect_repetition(texte), "Aura Zechmanana")

    def test_run_de_caracteres(self):
        # Fin de la meme transcription : "wwwwwwwwwwwwww..."
        texte = "Ahhhhh, ah w-a-wawwwwwah " + "w" * 40
        self.assertIn("www", detect_repetition(texte))

    def test_petite_repetition_ignoree(self):
        # "Va Va" (2 fois) ne doit pas declencher d'alerte
        self.assertIsNone(detect_repetition("Va Va et puis autre chose ensuite"))

    def test_warning_texte_vide(self):
        message = quality_warning("", "mg")
        self.assertIn("VIDE", message)

    def test_warning_langue_peu_dotee(self):
        message = quality_warning("Un texte parfaitement normal ici.", "mg")
        self.assertIn("peu dotee", message)

    def test_pas_de_warning_pour_le_francais(self):
        self.assertIsNone(quality_warning("Bonjour tout le monde, ceci est un test.", "fr"))


if __name__ == "__main__":
    unittest.main()
