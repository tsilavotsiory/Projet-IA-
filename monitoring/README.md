# 📊 Monitoring (P6) — logs de l’API + rapport

L’API écrit **une ligne de journal par requête** dans `monitoring/logs.jsonl`
(format JSONL : un objet JSON par ligne). Ce fichier est généré en fonctionnement,
il n’est **pas versionné** sur GitHub (voir `.gitignore` de ce dossier).

## Schéma d’une ligne de log

| Champ | Type | Sens |
|---|---|---|
| `timestamp` | texte ISO | Date et heure de la requête (UTC) |
| `duree_audio_s` | nombre | Durée estimée de l’audio, en secondes |
| `langue_detectee` | texte | Langue détectée (ou choisie par l’utilisateur) |
| `modele` | texte | Modèle Whisper utilisé (`tiny`, `base`…) |
| `nb_mots` | nombre | Nombre de mots transcrits |
| `latence_s` | nombre | Temps de réponse de l’API, en secondes |
| `erreur` | oui/non | `true` si la requête a échoué |
| `repetition_detectee` | oui/non | `true` si Whisper a bouclé (hallucination détectée par `detect_repetition()` de P1) |

L’écriture se fait dans `log_event.py` (`evenement_reussi` / `evenement_erreur` /
`enregistrer_evenement`). L’API appelle ces fonctions à chaque tentative de transcription (succès ou échec) —
si le journal ne peut pas être écrit, **la transcription continue quand même**
(le journal ne doit jamais casser le service).

Pour écrire ailleurs que dans `monitoring/logs.jsonl` :
définir la variable d’environnement `PROJET_IA_LOG_PATH`.

## Générer le rapport

Installation (une fois) :

```bash
pip install -r requirements-monitoring.txt
```

Puis, depuis la racine du projet :

```bash
# Journal normal : la 1re moitié sert de référence, la 2e moitié est comparée
python monitoring/rapport.py

# Avec un jeu de référence séparé et les logs d’exemple fournis
python monitoring/rapport.py --reference monitoring/data_reference.jsonl \
                              --courant monitoring/exemple_logs.jsonl
```

Résultat : `monitoring/rapport.html`
- avec Evidently installé → rapport **Evidently** complet (`DataDriftPreset`) ;
- sinon → rapport statistique de secours (distributions + écarts + verdict),
  pour que la démo ne soit jamais bloquée.

👉 `monitoring/rapport.html` (dans ce dépôt) est l’**exemple généré** à partir de
`data_reference.jsonl` (référence) et `exemple_logs.jsonl` (période actuelle).

## Lire le rapport

- **Taux d’erreur** qui grimpe → problème de format de fichier, de modèle ou de serveur.
- **Latence moyenne** qui grimpe → audios plus longs, modèle plus gros, ou serveur saturé.
- **Langue inattendue** qui apparaît → audios d’un nouveau type (dérive des données).
- **Répétitions détectées** → Whisper boucle : langue peu dotée (ex. malagasy) ou audio difficile.
- **Data drift Evidently** : le rapport compare les distributions référence vs actuel
  et signale les colonnes qui ont changé significativement.

## Alertes simples (à surveiller dans le rapport)

Taux d’erreur > 10 %, latence moyenne doublée, ou répétitions > 5 % des requêtes
= aller voir les logs et les logs du serveur (Docker / Hugging Face).
