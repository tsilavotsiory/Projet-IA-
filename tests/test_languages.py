"""Tests de la gestion des langues (aucune dependance a Whisper).

Lancement depuis la racine du projet :
    python -m unittest discover -s tests -v
"""

import unittest

from src.languages import (
    LANGUAGES,
    format_languages,
    language_name,
    normalize_language,
    suggestions,
)


class TestLanguages(unittest.TestCase):
    def test_beaucoup_de_langues(self):
        self.assertGreaterEqual(len(LANGUAGES), 99)

    def test_le_malagasy_est_supporte(self):
        # Whisper liste bien le malagasy (code "mg")
        self.assertIn("mg", LANGUAGES)
        self.assertEqual(normalize_language("mg"), "mg")
        self.assertEqual(normalize_language("MG"), "mg")
        self.assertEqual(normalize_language("malagasy"), "mg")
        self.assertEqual(normalize_language("mg "), "mg")

    def test_codes_iso_639_3(self):
        # On accepte les codes a 3 lettres courants
        self.assertEqual(normalize_language("mlg"), "mg")  # malagasy
        self.assertEqual(normalize_language("fra"), "fr")
        self.assertEqual(normalize_language("eng"), "en")

    def test_noms_complets(self):
        self.assertEqual(normalize_language("french"), "fr")
        self.assertEqual(normalize_language("Français"), "fr")
        self.assertEqual(normalize_language("Espagnol"), None)  # non traduit

    def test_faute_de_frappe_legere(self):
        self.assertEqual(normalize_language("malagas"), "mg")

    def test_langue_inconnue(self):
        self.assertIsNone(normalize_language("zz"))
        self.assertIsNone(normalize_language(""))
        self.assertIsNone(normalize_language(None))

    def test_nom_et_suggestions(self):
        self.assertEqual(language_name("mg"), "malagasy")
        self.assertEqual(language_name("zz"), "zz")
        self.assertTrue(suggestions("malagas"))

    def test_format_liste(self):
        liste = format_languages()
        self.assertIn("mg=malagasy", liste)
        self.assertIn("fr=french", liste)


if __name__ == "__main__":
    unittest.main()
