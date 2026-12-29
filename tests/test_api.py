"""Tests de l'API FastAPI, SANS telecharger Whisper.

``run_transcription`` est remplacee par un faux qui renvoie un resultat
prepare a l'avance : les tests verifient les endpoints, pas le modele.
Lancement : python -m unittest discover -s tests -v
(necessite : pip install fastapi uvicorn python-multipart httpx)
"""

import unittest
from unittest.mock import patch

try:
    from fastapi.testclient import TestClient

    from api.main import app

    HAS_FASTAPI = True
except ImportError:  # CI minimale sans les dependances API : on saute proprement
    HAS_FASTAPI = False


FAKE_RESULT = {
    "language": "en",
    "text": " Hey Jude, don't make it bad",
    "segments": [
        {"start": 0.0, "end": 2.5, "text": " Hey Jude, don't make it bad"},
        {"start": 2.5, "end": 4.0, "text": " Take a sad song and make it better"},
    ],
}


@unittest.skipUnless(HAS_FASTAPI, "fastapi/httpx non installes (pip install httpx)")
class TestApi(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")

    def test_racine(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["name"], "Audio2SRT-Whisper")

    def test_transcribe_renvoie_texte_et_srt(self):
        with patch("api.main.run_transcription", return_value=FAKE_RESULT) as mock:
            r = self.client.post(
                "/transcribe",
                files={"file": ("hey_jude.aac", b"faux-audio", "audio/aac")},
                data={"model": "tiny", "language": "en"},
            )
        self.assertEqual(r.status_code, 200)
        corps = r.json()
        self.assertIn("Hey Jude", corps["text"])
        self.assertIn("00:00:00,000 --> 00:00:02,500", corps["srt"])
        self.assertEqual(corps["language"], "en")
        self.assertEqual(mock.call_count, 1)

    def test_extension_refusee(self):
        r = self.client.post(
            "/transcribe",
            files={"file": ("notes.xyz", b"d", "application/octet-stream")},
        )
        self.assertEqual(r.status_code, 415)

    def test_langue_inconnue(self):
        r = self.client.post(
            "/transcribe",
            files={"file": ("test.mp3", b"d", "audio/mpeg")},
            data={"language": "zzzz"},
        )
        self.assertEqual(r.status_code, 400)

    def test_modele_inconnu(self):
        r = self.client.post(
            "/transcribe",
            files={"file": ("test.mp3", b"d", "audio/mpeg")},
            data={"model": "mega"},
        )
        self.assertEqual(r.status_code, 400)


if __name__ == "__main__":
    unittest.main()
