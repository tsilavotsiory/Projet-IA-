"""Tests du monitoring (Personne 6) - bibliotheque standard uniquement.

Lancer depuis la racine du projet :
    python -m unittest tests.test_monitoring -v
"""

import tempfile
import unittest
from pathlib import Path

from monitoring.log_event import (
    CHAMPS,
    enregistrer_evenement,
    evenement_erreur,
    evenement_reussi,
    lire_evenements,
)
from monitoring.rapport import resume_statistiques


class TestLogEvent(unittest.TestCase):
    def test_evenement_reussi_compte_les_mots(self):
        ev = evenement_reussi(
            duree_audio_s=12.5,
            langue_detectee="fr",
            modele="base",
            texte="Bonjour tout le monde",
            latence_s=3.25,
        )
        self.assertEqual(ev["nb_mots"], 4)
        self.assertFalse(ev["erreur"])
        self.assertFalse(ev["repetition_detectee"])
        self.assertEqual(ev["langue_detectee"], "fr")
        for champ in CHAMPS:
            self.assertIn(champ, ev)

    def test_evenement_reussi_detecte_une_repetition(self):
        ev = evenement_reussi(
            duree_audio_s=5,
            langue_detectee="mg",
            modele="tiny",
            texte="blabla blabla blabla blabla blabla blabla",
            latence_s=1.0,
        )
        self.assertTrue(ev["repetition_detectee"])

    def test_evenement_erreur(self):
        ev = evenement_erreur("fr", "base", 0.4)
        self.assertTrue(ev["erreur"])
        self.assertEqual(ev["nb_mots"], 0)

    def test_enregistrer_puis_lire(self):
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "logs.jsonl"
            enregistrer_evenement(evenement_reussi(10, "fr", "base", "un deux", 1.5), chemin)
            enregistrer_evenement(evenement_erreur("en", "tiny", 0.2), chemin)
            evenements = lire_evenements(chemin)
        self.assertEqual(len(evenements), 2)
        self.assertEqual(evenements[0]["nb_mots"], 2)
        self.assertTrue(evenements[1]["erreur"])

    def test_lire_fichier_absent_donne_liste_vide(self):
        self.assertEqual(lire_evenements("/chemin/qui/nexiste/pas.jsonl"), [])


class TestResumeStatistiques(unittest.TestCase):
    def test_resume(self):
        evenements = [
            evenement_reussi(10, "fr", "base", "un deux trois", 2.0),
            evenement_reussi(20, "fr", "base", "un deux", 4.0),
            evenement_erreur("en", "tiny", 1.0),
        ]
        stats = resume_statistiques(evenements)
        self.assertEqual(stats["nb_requetes"], 3)
        self.assertAlmostEqual(stats["taux_erreur_pct"], 33.3, places=1)
        self.assertEqual(stats["langues"]["fr"], 2)
        self.assertEqual(stats["modeles"]["base"], 2)
        self.assertAlmostEqual(stats["latence_moyenne_s"], 7.0 / 3, places=2)


if __name__ == "__main__":
    unittest.main()
