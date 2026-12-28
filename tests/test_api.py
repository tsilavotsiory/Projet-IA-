"""Tests de l'API FastAPI (Personne 2) - sans telecharger Whisper.

Le modele Whisper est remplace par un faux modele (mock) :
les tests verifient les endpoints, les erreurs propres (400/415/422...)
et le format de la reponse, sans aucun telechargement.

Lancer depuis la racine du projet :
    python -m unittest tests.test_api -v
"""

import unittest
from unittest.mock import patch

try:
    from fastapi.testclient import TestClient

    import api.main as api_main

    API_DISPONIBLE = True
except ImportError:
    API_DISPONIBLE = False


class FauxModeleWhisper:
    """Faux modele : simule whisper.load_model() sans rien telecharger."""

    def transcribe(self, audio_path, language=None, fp16=False):
        return {
            "language": language or "fr",
            "text": " Bonjour tout le monde ",
            "segments": [
                {"start": 0.0, "end": 2.5, "text": "Bonjour tout le monde"},
            ],
        }


class ModeleQuiPlante:
    """Faux modele qui leve une erreur, pour tester le code 500."""

    def transcribe(self, audio_path, language=None, fp16=False):
        raise RuntimeError("ffmpeg introuvable (simule)")


@unittest.skipUnless(API_DISPONIBLE, "fastapi/httpx non installes (pip install -r requirements-api.txt)")
class TestApi(unittest.TestCase):
    def setUp(self):
        self.patch_modele = patch.object(
            api_main, "get_model", return_value=FauxModeleWhisper()
        )
        self.patch_modele.start()
        self.client = TestClient(api_main.app, raise_server_exceptions=False)

    def tearDown(self):
        self.patch_modele.stop()

    def envoyer(self, filename="test.mp3", content=b"faux contenu audio", **options):
        return self.client.post(
            "/transcribe",
            files={"file": (filename, content, "audio/mpeg")},
            data=options,
        )

    def test_interface_accueil(self):
        reponse = self.client.get("/")
        self.assertEqual(reponse.status_code, 200)
        self.assertIn("text/html", reponse.headers["content-type"])
        self.assertIn("Projet IA", reponse.text)
        self.assertIn('name="file"', reponse.text)
        self.assertIn('name="model"', reponse.text)
        self.assertIn("/transcribe", reponse.text)
        # Interface interactive : depot par glisser-deposer + telechargement .srt
        self.assertIn("zoneDepot", reponse.text)
        self.assertIn("Lancer la transcription", reponse.text)
        self.assertIn("Télécharger le .srt", reponse.text)

    def test_health(self):
        reponse = self.client.get("/health")
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(reponse.json(), {"status": "ok"})

    def test_transcribe_ok(self):
        reponse = self.envoyer(model="base", language="fr")
        self.assertEqual(reponse.status_code, 200)
        corps = reponse.json()
        self.assertEqual(corps["language"], "fr")
        self.assertIn("Bonjour tout le monde", corps["text"])
        self.assertIn("00:00:00,000 --> 00:00:02,500", corps["srt"])
        self.assertIn("Bonjour tout le monde", corps["srt"])

    def test_extension_non_supportee(self):
        reponse = self.envoyer(filename="virus.exe")
        self.assertEqual(reponse.status_code, 415)

    def test_fichier_vide(self):
        reponse = self.envoyer(content=b"")
        self.assertEqual(reponse.status_code, 400)

    def test_fichier_trop_volumineux(self):
        with patch.object(api_main, "MAX_FILE_SIZE", 10):
            reponse = self.envoyer(content=b"contenu bien plus long que 10 octets")
        self.assertEqual(reponse.status_code, 413)

    def test_modele_inconnu(self):
        reponse = self.envoyer(model="modele_inexistant")
        self.assertEqual(reponse.status_code, 422)

    def test_langue_inconnue(self):
        reponse = self.envoyer(language="klingon")
        self.assertEqual(reponse.status_code, 422)

    def test_modele_anglais_seulement(self):
        reponse = self.envoyer(model="tiny.en", language="fr")
        self.assertEqual(reponse.status_code, 422)

    def test_erreur_transcription_donne_500(self):
        with patch.object(api_main, "get_model", return_value=ModeleQuiPlante()):
            reponse = self.envoyer()
        self.assertEqual(reponse.status_code, 500)


if __name__ == "__main__":
    unittest.main()
