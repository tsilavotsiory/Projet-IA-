"""Rapport de monitoring (Personne 6 - Etape 6 Monitor).

Lit le journal des requetes (monitoring/logs.jsonl, voir log_event.py),
compare une periode de reference a la periode actuelle, et produit
un rapport HTML :

- si Evidently est installe (pip install -r requirements-monitoring.txt) :
  rapport Evidently complet (DataDriftPreset : derive des donnees) ;
- sinon : rapport statistique de secours (distributions + ecarts),
  toujours genere, pour ne jamais bloquer la demo.

Exemples (depuis la racine du projet) :
    python monitoring/rapport.py
    python monitoring/rapport.py --reference monitoring/data_reference.jsonl \
                                  --courant monitoring/exemple_logs.jsonl
    python monitoring/rapport.py --sans-evidently
"""

import argparse
import html
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from monitoring.log_event import FICHIER_DEFAUT, lire_evenements  # noqa: E402

DOSSIER = Path(__file__).resolve().parent


def resume_statistiques(evenements) -> dict:
    """Resume une liste d'evenements (sans aucune dependance externe)."""
    if not evenements:
        return {
            "nb_requetes": 0,
            "taux_erreur_pct": 0.0,
            "latence_moyenne_s": 0.0,
            "latence_max_s": 0.0,
            "langues": {},
            "modeles": {},
            "repetitions": 0,
            "nb_mots_moyen": 0.0,
        }
    latences = [float(e.get("latence_s") or 0) for e in evenements]
    return {
        "nb_requetes": len(evenements),
        "taux_erreur_pct": round(
            100 * sum(1 for e in evenements if e.get("erreur")) / len(evenements), 1
        ),
        "latence_moyenne_s": round(statistics.fmean(latences), 3),
        "latence_max_s": round(max(latences), 3),
        "langues": dict(Counter(str(e.get("langue_detectee")) for e in evenements)),
        "modeles": dict(Counter(str(e.get("modele")) for e in evenements)),
        "repetitions": sum(1 for e in evenements if e.get("repetition_detectee")),
        "nb_mots_moyen": round(
            statistics.fmean([float(e.get("nb_mots") or 0) for e in evenements]), 1
        ),
    }


def _vers_dataframe(evenements):
    """Convertit les evenements en tableau utilisable par Evidently."""
    import pandas as pd

    colonnes = [
        "duree_audio_s",
        "langue_detectee",
        "modele",
        "nb_mots",
        "latence_s",
        "erreur",
        "repetition_detectee",
    ]
    lignes = []
    for evenement in evenements:
        ligne = {colonne: evenement.get(colonne) for colonne in colonnes}
        ligne["erreur"] = int(bool(ligne["erreur"]))
        ligne["repetition_detectee"] = int(bool(ligne["repetition_detectee"]))
        lignes.append(ligne)
    return pd.DataFrame(lignes, columns=colonnes)


def generer_rapport_evidently(reference, courant, sortie) -> None:
    """Rapport Evidently (DataDriftPreset). Plusieurs versions de l'API essayees."""
    reference_df = _vers_dataframe(reference)
    courant_df = _vers_dataframe(courant)
    dernieres_erreurs = []

    # API "historique" d'Evidently (versions 0.4 a 0.6)
    try:
        from evidently.metric_preset import DataDriftPreset
        from evidently.report import Report

        rapport = Report(metrics=[DataDriftPreset()])
        rapport.run(reference_data=reference_df, current_data=courant_df)
        rapport.save_html(str(sortie))
        return
    except Exception as erreur:  # on essaie la nouvelle API avant d'abandonner
        dernieres_erreurs.append(erreur)

    # API recente d'Evidently (versions 0.7+)
    try:
        from evidently import Report
        from evidently.presets import DataDriftPreset

        rapport = Report([DataDriftPreset()])
        rapport.run(reference_data=reference_df, current_data=courant_df)
        rapport.save_html(str(sortie))
        return
    except Exception as erreur:
        dernieres_erreurs.append(erreur)

    raise RuntimeError(f"Evidently indisponible ou API inconnue : {dernieres_erreurs[-1]}")


def _bloc_stats(titre, stats) -> str:
    langues = "<br>".join(
        f"{html.escape(langue)} : {nombre}"
        for langue, nombre in sorted(stats["langues"].items(), key=lambda x: -x[1])
    ) or "—"
    modeles = "<br>".join(
        f"{html.escape(modele)} : {nombre}"
        for modele, nombre in sorted(stats["modeles"].items(), key=lambda x: -x[1])
    ) or "—"
    return f"""
    <h2>{html.escape(titre)}</h2>
    <table>
      <tr><th>Requêtes</th><td>{stats["nb_requetes"]}</td></tr>
      <tr><th>Taux d’erreur</th><td>{stats["taux_erreur_pct"]} %</td></tr>
      <tr><th>Latence moyenne</th><td>{stats["latence_moyenne_s"]} s</td></tr>
      <tr><th>Latence maximale</th><td>{stats["latence_max_s"]} s</td></tr>
      <tr><th>Mots par transcription (moyenne)</th><td>{stats["nb_mots_moyen"]}</td></tr>
      <tr><th>Répétitions détectées</th><td>{stats["repetitions"]}</td></tr>
      <tr><th>Langues</th><td>{langues}</td></tr>
      <tr><th>Modèles</th><td>{modeles}</td></tr>
    </table>"""


def generer_rapport_statistiques(reference, courant, sortie, raison="") -> dict:
    """Rapport HTML statistique de secours (sans Evidently)."""
    stats_ref = resume_statistiques(reference)
    stats_cur = resume_statistiques(courant)
    ecart_latence = stats_cur["latence_moyenne_s"] - stats_ref["latence_moyenne_s"]
    ecart_erreur = stats_cur["taux_erreur_pct"] - stats_ref["taux_erreur_pct"]
    if ecart_erreur > 10 or ecart_latence > max(1.0, stats_ref["latence_moyenne_s"]):
        verdict = "⚠️ Dérive probable : comparer les distributions ci-dessous (erreurs ou latence en hausse)."
    else:
        verdict = "✅ Pas de dérive évidente entre la référence et la période actuelle."
    contenu = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>Rapport de monitoring — Projet IA</title>
<style>
  body {{ font-family: system-ui, Arial, sans-serif; margin: 32px auto; max-width: 820px; padding: 0 16px; color: #16213a; background: #f4f6fa; }}
  h1 {{ color: #312e81; }}
  table {{ border-collapse: collapse; width: 100%; background: #fff; }}
  th, td {{ border: 1px solid #dbe2ef; padding: 9px 12px; text-align: left; }}
  th {{ background: #eef2ff; width: 42%; }}
  .verdict {{ background: #fff; border: 1.5px solid #c4b5fd; border-radius: 12px; padding: 16px 20px; font-weight: 700; }}
  .note {{ color: #5b6b82; font-size: 0.92rem; }}
</style>
</head>
<body>
<h1>📊 Rapport de monitoring — Projet IA</h1>
<p class="verdict">{html.escape(verdict)}</p>
{_bloc_stats("Période de référence", stats_ref)}
{_bloc_stats("Période actuelle", stats_cur)}
<p class="note">Rapport statistique de secours {html.escape(f"({raison})" if raison else "")}.
Pour le rapport Evidently complet (data drift), installer les dépendances :
<code>pip install -r requirements-monitoring.txt</code> puis relancer ce script.</p>
</body>
</html>
"""
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    Path(sortie).write_text(contenu, encoding="utf-8")
    return {"reference": stats_ref, "courant": stats_cur, "verdict": verdict}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Générer le rapport de monitoring (Evidently ou statistique)")
    parser.add_argument("--reference", default=None, help="Journal de référence (JSONL)")
    parser.add_argument("--courant", default=None, help="Journal actuel (JSONL, défaut : monitoring/logs.jsonl)")
    parser.add_argument("--sortie", default=str(DOSSIER / "rapport.html"), help="Fichier HTML de sortie")
    parser.add_argument("--sans-evidently", action="store_true", help="Forcer le rapport statistique")
    args = parser.parse_args(argv)

    chemin_courant = Path(args.courant) if args.courant else FICHIER_DEFAUT
    evenements_courant = lire_evenements(chemin_courant)

    if args.reference:
        reference = lire_evenements(args.reference)
    elif (DOSSIER / "data_reference.jsonl").is_file() and chemin_courant != FICHIER_DEFAUT:
        reference = lire_evenements(DOSSIER / "data_reference.jsonl")
    elif len(evenements_courant) >= 10:
        # Un seul journal : première moitié = référence, deuxième moitié = actuel
        reference = evenements_courant[: len(evenements_courant) // 2]
        evenements_courant = evenements_courant[len(evenements_courant) // 2 :]
    elif (DOSSIER / "data_reference.jsonl").is_file():
        reference = lire_evenements(DOSSIER / "data_reference.jsonl")
    else:
        reference = []

    if not evenements_courant:
        print("Aucun événement dans le journal courant.", file=sys.stderr)
        print("Fais d'abord des transcriptions via l'API (POST /transcribe),", file=sys.stderr)
        print("ou pointe --courant vers un fichier d'exemple (ex. monitoring/exemple_logs.jsonl),", file=sys.stderr)
        print("puis relance ce rapport.", file=sys.stderr)
        return 1

    sortie = Path(args.sortie)
    if not args.sans_evidently:
        try:
            generer_rapport_evidently(reference, evenements_courant, sortie)
            print(f"Rapport Evidently généré : {sortie}")
            return 0
        except Exception as erreur:
            print(f"Evidently indisponible ({erreur}) : rapport statistique de secours.")
            raison = "Evidently indisponible"
    else:
        raison = "option --sans-evidently"

    resultat = generer_rapport_statistiques(reference, evenements_courant, sortie, raison)
    print(f"Rapport statistique généré : {sortie}")
    print(f"Verdict : {resultat['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
