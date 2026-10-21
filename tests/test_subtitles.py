"""Tests rapides de la generation .srt - sans telecharger Whisper.

Lancement :  python -m unittest discover -s tests -v
"""

import unittest

from src.subtitles import format_timestamp, segments_to_srt


class TestSubtitles(unittest.TestCase):
    def test_format_timestamp(self):
        self.assertEqual(format_timestamp(0), "00:00:00,000")
        self.assertEqual(format_timestamp(1.234), "00:00:01,234")
        self.assertEqual(format_timestamp(65.5), "00:01:05,500")
        self.assertEqual(format_timestamp(3661), "01:01:01,000")

    def test_segments_to_srt(self):
        segments = [
            {"start": 0.0, "end": 2.5, "text": " Bonjour tout le monde"},
            {"start": 2.5, "end": 4.0, "text": "Bienvenue dans le projet"},
        ]
        expected = (
            "1\n"
            "00:00:00,000 --> 00:00:02,500\n"
            "Bonjour tout le monde\n"
            "\n"
            "2\n"
            "00:00:02,500 --> 00:00:04,000\n"
            "Bienvenue dans le projet\n"
        )
        self.assertEqual(segments_to_srt(segments), expected)


if __name__ == "__main__":
    unittest.main()
