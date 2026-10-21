"""Tests de l'interface en ligne de commande, sans Whisper ni ffmpeg.

On verifie seulement les erreurs de saisie (fichier absent, aide) : ces tests
ne telechargent aucun modele et ne lancent aucune transcription.

Lancement depuis la racine du projet :
    python -m unittest discover -s tests -v
"""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from src.transcribe import main, transcribe_audio


class TestTranscribeCli(unittest.TestCase):
    def test_fichier_absent(self):
        manquant = Path(tempfile.gettempdir()) / "audio_qui_n_existe_pas.mp3"
        with self.assertRaises(FileNotFoundError):
            transcribe_audio(manquant)

    def test_main_fichier_absent_retourne_1(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            code = main([str(Path(tempfile.gettempdir()) / "audio_absent.mp3")])
        self.assertEqual(code, 1)
        self.assertIn("introuvable", err.getvalue())

    def test_extension_non_supportee(self):
        with tempfile.NamedTemporaryFile(suffix=".xyz") as fichier:
            with contextlib.redirect_stderr(io.StringIO()) as err:
                code = main([fichier.name])
        self.assertEqual(code, 1)
        self.assertIn("extension non supportee", err.getvalue())

    def test_help(self):
        with contextlib.redirect_stdout(io.StringIO()) as sortie:
            with self.assertRaises(SystemExit) as contexte:
                main(["--help"])
        self.assertEqual(contexte.exception.code, 0)
        self.assertIn("--model", sortie.getvalue())


if __name__ == "__main__":
    unittest.main()
