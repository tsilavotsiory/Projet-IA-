# 📋 Plan d'équipe — qui fait quoi, et quoi rendre au prof

> Projet : **transcripteur audio → sous-titres `.srt` avec Whisper** · Équipe de **6 personnes**
> Ce fichier est la référence de l'équipe : chacun coche ses cases au fur et à mesure.
> Schéma du pipeline : [`docs/pipeline.png`](docs/pipeline.png) (régénérable avec `python docs/generer_pipeline.py`).

---

## 1. 🎯 Ce qu'il faut envoyer au prof (3 livrables, rien de plus)

| # | Demandé par le prof | Concrètement chez nous | Responsable | État |
|---|---|---|---|---|
| 1 | **Capture pipeline : l'architecture complète** | Le schéma [`docs/pipeline.png`](docs/pipeline.png) + captures d'écran réelles de chaque étape qui marche (CI verte, Docker build, Space en ligne, rapport Evidently) | P1 + toute l'équipe | 🟡 schéma prêt, captures à faire |
| 2 | **Repository : code de l'IA + l'endpoint API** | Ce repo : `src/` (✅ fait) **+ l'API FastAPI de P2** + un README qui explique comment lancer | P1 + P2 | 🟡 IA faite, API à faire |
| 3 | **Lien Hugging Face Spaces : déploiement final** | Une URL publique `https://huggingface.co/spaces/...` où on uploade un audio et on obtient la transcription | P5 | ⬜ à créer |

> ⚠️ **Le repo ne suffit PAS sans l'endpoint API** : le prof demande explicitement
> « code de l'IA **et** l'endpoint API ». La tâche de P2 est donc obligatoire.
>
> 📌 Le schéma du cours est un **modèle générique** (scikit-learn → `model.pkl`).
> Chez nous, Whisper est **déjà pré-entraîné par OpenAI** : pas de scikit-learn,
> pas de `model.pkl` — le « modèle » est celui téléchargé par `whisper.load_model()`.
> DVC et MLflow sont **optionnels** (voir §7) sauf si le prof les exige.
> Tout le reste du schéma s'applique tel quel : FastAPI → GitHub CI/CD → Docker → Deploy → Evidently.

---

## 2. ✅ Où on en est (vérifié le 14/11/2026)

**Fait (P1 — toi) :**
- `src/transcribe.py` : audio → `.srt` + `.txt` (cœur Whisper) ✔
- `src/subtitles.py`, `src/languages.py` : sous-titres + 100 langues ✔
- **29 tests unitaires passent** (`python -m unittest discover -s tests -v`) ✔
- Scripts Windows double-clic, guide VS Code, README ✔

**Fait (P3) :** `.github/workflows/tests.yml` (CI GitHub Actions, branche `p3-ci`) ✔

**À faire (P2 → P6) :** il n'existe encore **aucun** de ces dossiers/fichiers :
`api/`, `Dockerfile`, Space Hugging Face, `monitoring/`.

**À garder comme preuve pour le dossier :** une transcription réelle
(audio de parole de 30 s → `outputs/test.srt`) + une capture d'écran du résultat.

---

## 3. 👥 Répartition : une personne = une étape du pipeline

| Personne | Étape du schéma | Rôle | Fichiers à créer | Statut |
|---|---|---|---|---|
| **P1 (toi)** | 1. Entraînement / Modèle | Cœur Whisper + chef de repo (relit et merge les PR) + dossier final | `src/` ✔, `docs/` ✔ | ✅ fait (hors captures finales) |
| **P2** | 2. Code | **API FastAPI** : upload audio → transcription | `api/main.py`, `tests/test_api.py` | ⬜ **urgent : bloque P4 et P5** |
| **P3** | 3. CI/CD | **GitHub Actions** : tests automatiques à chaque push | `.github/workflows/tests.yml` | ✅ fait (branche `p3-ci`) |
| **P4** | 4. Build | **Dockerfile** : image qui contient tout (Python, ffmpeg, Whisper, API) | `Dockerfile`, `.dockerignore` | ⬜ attend P2 |
| **P5** | 5. Deploy | **Hugging Face Spaces** : le lien public à rendre | Space HF + `docs/deploy.md` | ⬜ attend P4 (compte HF à créer dès maintenant) |
| **P6** | 6. Monitor | **Evidently + logs** : durée, langue, erreurs, data drift | `monitoring/` | ⬜ schéma de logs à définir avec P2 dès maintenant |

---

## 4. 🗂️ Fiches de tâches détaillées (P2 → P6)

### P2 — API FastAPI *(la plus urgente : P4 et P5 ne peuvent pas finir sans toi)*

**Objectif :** exposer le travail de P1 via une API web.

**Fichiers :** `api/main.py`, `api/__init__.py`, `requirements-api.txt`, `tests/test_api.py`

**Étapes :**
1. `pip install fastapi uvicorn python-multipart`
2. Créer l'app FastAPI qui appelle **`transcribe_audio()` de `src/transcribe.py` sans modifier le code de P1**.
3. Endpoints :
   - `GET /health` → `{"status": "ok"}` (pour la CI et le monitoring)
   - `POST /transcribe` : reçoit un fichier audio (multipart) + options `model`, `language` → renvoie JSON `{language, text, srt}`
4. Charger Whisper **une seule fois** au démarrage (pas à chaque requête !).
5. Vérifier l'extension (réutiliser `SUPPORTED_EXTENSIONS`) et limiter la taille (ex. 25 Mo) ; erreurs propres (400/415/500).
6. Tests avec `TestClient` + mock de Whisper (les tests ne téléchargent PAS le modèle).

**Terminé quand :**
- [ ] `uvicorn api.main:app --reload` démarre et `/docs` (Swagger) affiche les endpoints
- [ ] `curl -F "file=@data/test.mp3" http://localhost:8000/transcribe` renvoie le texte + le `.srt`
- [ ] les tests API passent sans télécharger Whisper
- [ ] PR ouverte et mergée par P1

**Astuce :** convenez avec P6 du format des logs dès le début (voir fiche P6) — ça évite de refaire l'API après.

---

### P3 — CI/CD GitHub Actions *(peut commencer immédiatement, ne dépend de personne)*

**Objectif :** à chaque push/PR, GitHub lance les tests tout seul.

**Fichiers :** `.github/workflows/tests.yml`, puis `.github/workflows/deploy.yml` (avec P5, à la fin)

**Étapes :**
1. Workflow `on: [push, pull_request]` : `actions/checkout@v4`, `actions/setup-python@v5` (Python 3.11), puis `python -m unittest discover -s tests -v`.
2. **Astuce qui fait gagner 10 min par run :** les tests actuels n'importent PAS Whisper (import paresseux dans `src/transcribe.py`) → pas besoin d'installer PyTorch dans la CI pour l'instant. Quand P2 livre l'API, ajouter `fastapi`, `httpx`, `python-multipart` aux dépendances installées.
3. Ajouter le **badge CI** (vert/rouge) en haut du README.
4. (Fin de projet, avec P5) workflow de déploiement : à chaque merge sur `main`, pousser vers le Space HF (secret `HF_TOKEN` dans les settings du repo).

**Terminé quand :**
- [x] le badge est vert sur le README
- [ ] un test volontairement cassé fait échouer la CI (preuve à capturer pour le dossier !)
- [ ] (bonus) le déploiement HF se fait automatiquement depuis GitHub

---

### P4 — Dockerfile *(démarre dès que l'API de P2 tourne en local)*

**Objectif :** une image Docker qui contient TOUT et démarre l'API (c'est elle que P5 déploiera).

**Fichiers :** `Dockerfile`, `.dockerignore`, `docker-compose.yml` (optionnel)

**Étapes :**
1. Base `python:3.11-slim` ; `apt-get install ffmpeg` (obligatoire pour Whisper).
2. Installer PyTorch **CPU** (beaucoup plus léger que la version CUDA), `openai-whisper`, `fastapi`, `uvicorn`, `python-multipart`.
3. Copier `src/` + `api/` ; **pré-télécharger le modèle au build** (`RUN python -c "import whisper; whisper.load_model('base')"`) pour que le 1er appel ne télécharge rien.
4. `EXPOSE 7860` et `CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "7860"]` (7860 = port attendu par Hugging Face Spaces).
5. `.dockerignore` : exclure `.venv`, `data/`, `outputs/`, `separated/`, `.git`.

**Terminé quand :**
- [ ] `docker build -t projet-ia .` réussit
- [ ] `docker run -p 7860:7860 projet-ia` puis `curl -F "file=@data/test.mp3" http://localhost:7860/transcribe` renvoie la transcription
- [ ] l'image est raisonnablement légère (torch CPU, pas de CUDA)
- [ ] PR mergée → P5 peut déployer

---

### P5 — Déploiement Hugging Face Spaces *(le lien à envoyer au prof)*

**Objectif :** une démo publique où n'importe qui uploade un audio et reçoit la transcription.

**Fichiers :** le Space HF (SDK **Docker**), `docs/deploy.md` (procédure), lien dans le `README.md`

**Étapes :**
1. **Dès maintenant** : créer un compte sur huggingface.co puis un Space → *New Space* → SDK **Docker** → blank.
2. Le Space est un repo Git : y pousser le `Dockerfile` de P4 + `src/` + `api/`.
3. Le `README.md` **du Space** doit commencer par un en-tête YAML, ex. :
   ```yaml
   ---
   title: Projet IA - Audio vers SRT
   emoji: 🎙️
   sdk: docker
   app_port: 7860
   ---
   ```
4. Modèle `tiny` ou `base` (le CPU gratuit des Spaces est lent : éviter `small`+ pour la démo).
5. Tester depuis **un autre appareil** (téléphone, PC d'un camarade) : upload → transcription OK.
6. Mettre le lien du Space en haut du README du repo + dans `docs/deploy.md`.

**Terminé quand :**
- [ ] l'URL `https://huggingface.co/spaces/<équipe>/<nom>` est publique et fonctionne
- [ ] `/docs` de l'API est accessible sur le Space
- [ ] le lien est dans le README du repo → **c'est le livrable n°3 du prof**

---

### P6 — Monitoring Evidently + logs *(commence tout de suite par le schéma de logs avec P2)*

**Objectif :** surveiller l'API en production (le « 6. Monitor » du schéma) et produire un rapport de data drift.

**Fichiers :** `monitoring/log_event.py`, `monitoring/rapport.py`, `monitoring/README.md`, exemple `monitoring/rapport.html`

**Étapes :**
1. **Avec P2, dès la semaine 1** : définir une ligne de log par requête (CSV ou JSONL) :
   `timestamp, durée_audio_s, langue_détectée, modèle, nb_mots, latence_s, erreur (oui/non), répétition_détectée`
2. P2 ajoute l'appel de log dans l'API ; toi tu crées le jeu de **référence** avec les audios de test de P1.
3. Script `monitoring/rapport.py` : lit les logs → `pandas.DataFrame` → rapport **Evidently** (`DataDriftPreset`) référence vs production → `rapport.html`.
4. Alertes simples : taux d'erreur, langue inattendue, latence anormale (réutiliser `detect_repetition()` de P1 pour la qualité).
5. Épingler la version d'Evidently testée dans un `requirements-monitoring.txt` (l'API du paquet change souvent).

**Terminé quand :**
- [ ] après 10+ requêtes, `python monitoring/rapport.py` génère un HTML avec les distributions durée/langue et un verdict drift
- [ ] capture d'écran du rapport pour le dossier du prof
- [ ] `monitoring/README.md` explique comment relancer le rapport

---

## 5. 🗓️ Ordre de travail conseillé (qui attend qui)

```
Semaine 1   P2 API ──────────┐        P3 CI (déjà possible)
            P6 schéma logs ──┤ avec P2
            P5 crée compte + Space vide
Semaine 2                    └──→ P4 Docker ──→ P5 déploie sur HF
                                  P3 ajoute les tests API dans la CI
Semaine 3   P6 rapport Evidently · captures d'écran · README final · répétition démo · ENVOI
```

- **Personne n'attend P1** : son code est prêt et testé.
- **P4 attend P2**, **P5 attend P4** : c'est le chemin critique → P2 démarre en premier.
- P3, P5 (compte/Space), P6 (schéma de logs) peuvent avancer **dès aujourd'hui**.

## 6. 🌿 Règles Git de l'équipe (important à 6 !)

1. **Jamais de push direct sur `main`** : chacun sa branche (`p2-api`, `p3-ci`, `p4-docker`, `p5-deploy`, `p6-monitoring`) → **Pull Request** → P1 relit et merge.
2. Chacun ne touche qu'à **SES fichiers** (voir tableau §3) → pas de conflits.
3. Petit commit qui marche + message clair : `api: endpoint POST /transcribe`.
4. Les gros fichiers restent **hors de Git** (déjà dans `.gitignore`) : audios, `outputs/`, modèles `.pt`, `.venv`.
5. P1 : invite les 5 autres comme **collaborateurs** (Settings → Collaborators) s'ils doivent pousser des branches.

## 7. 🎁 Si le prof exige DVC / MLflow (optionnels sinon)

- **MLflow → P1** : logger les comparaisons `tiny` / `base` / `small` (durée, qualité) dans `mlflow.log_metric` — petit ajout dans `src/transcribe.py`.
- **DVC → P3 ou P6** : `dvc init` + versionner les audios de test (`dvc add data/`) avec un remote de stockage partagé.
- Le schéma `docs/pipeline.png` les montre déjà en pointillés : rien à redessiner.

## 8. ✅ Checklist finale avant d'envoyer au prof

- [ ] 🔒 **Repo accessible au prof** : il est actuellement **privé** → le passer public (Settings → Danger Zone → Change visibility) ou inviter le prof comme collaborateur
- [ ] `docs/pipeline.png` à jour + **captures réelles** : CI verte, `docker build`, Space en ligne, `/docs`, rapport Evidently
- [ ] Repo complet : `src/` (IA) **+ `api/` (endpoint)** + README clair (installer, lancer, tester)
- [x] Badge CI vert (`.github/workflows/tests.yml`, branche `p3-ci`)
- [ ] Lien HF Spaces testé depuis un autre appareil
- [ ] `monitoring/rapport.html` (exemple) dans le repo
- [ ] Les 6 noms + rôles dans le README (qui a fait quoi)
- [ ] Message au prof avec exactement les 3 pièces : **① capture pipeline ② lien du repo ③ lien du Space**
