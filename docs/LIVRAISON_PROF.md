# 📦 Livraison au prof — état réel, nom du projet et captures à envoyer

> Vérifié dans le repo le **28/12/2026** (tests relancés : **29/29 OK**).

## 🏷️ Nom du projet

### **Audio2SRT-Whisper**

**Pipeline MLOps de transcription audio multilingue (malagasy · français · anglais)
en texte et sous-titres `.srt` avec OpenAI Whisper**

À utiliser partout de la même façon :

- **Titre GitHub / README :** `Audio2SRT-Whisper — Transcripteur audio → sous-titres .srt (Whisper)`
- **Description GitHub :** `Pipeline MLOps Whisper : audio (mg/fr/en) → texte + sous-titres .srt, API FastAPI, Docker, HF Spaces`
- **Titre du Space Hugging Face :** `Audio2SRT-Whisper`

---

## 1️⃣ Étapes du schéma du prof (2ᵉ capture) : ce qui est fini / pas fini

| # | Étape du schéma | État | Preuve dans le repo (ou absence) |
|---|---|---|---|
| 1 | **Entraînement / Modèle** | ✅ **FAIT** | `src/transcribe.py` (Whisper pré-entraîné OpenAI : audio → segments → `.srt` + `.txt`), `src/subtitles.py`, `src/languages.py` (100 langues dont `mg`), détection de langue, anti-boucles, scripts `paroles.bat` (Demucs) + `comparer.py` (mg vs fr). **29 tests OK.** |
| 2 | **Code — FastAPI + `Model.pkl`** | ✅ **FAIT (PR nº10)** | `api/main.py` : `GET /health`, `POST /transcribe` (upload → `{language, text, srt, segments}`), modèle chargé une seule fois (cache), validation extension/langue/taille 25 Mo. Dépendances dans `requirements.txt` (`fastapi`, `uvicorn`, `python-multipart`), 6 tests dans `tests/test_api.py` (Whisper mocké, **35 tests au total**). `model.pkl`/`scikit-learn` : **non applicable** (Whisper est déjà entraîné, chargé par `whisper.load_model()`) — à expliquer au prof. Lancer : `uvicorn api.main:app --reload --port 8000` → http://localhost:8000/docs |
| 3 | **CI/CD GitHub** | 🟡 **Codée, non mergée** | `.github/workflows/tests.yml` existe sur la branche **`p3-ci`** (PR **nº9 ouverte**, 1 commit d’avance sur `main`) → à merger via GitHub pour que le prof voie le badge vert sur `main`. Voir `GUIDE_CAPTURES_PAS_A_PAS.md` Étape 6. |
| 4 | **Build Docker** | ⬜ **PAS FAIT** | Aucun `Dockerfile`, aucun `.dockerignore`. |
| 5 | **Deploy (HF Spaces)** | ⬜ **PAS FAIT** | Aucun Space, **aucun lien à rendre**. |
| 6 | **Monitor — Evidently** | ⬜ **PAS FAIT** | Aucun dossier `monitoring/`. *(Seul brique utile déjà là : `quality_warning()` / `detect_repetition()` dans `src/transcribe.py` détectent les hallucinations — ce n’est pas Evidently.)* |
| — | DVC / MLflow (photo du prof) | ⬜ Optionnel | Non installés. Dans **votre** schéma (`docs/pipeline.png`) ils sont en pointillés « optionnels » : pas bloquant sauf si le prof les exige. |

**Verdict : 1 étape finie sur 6.** Le schéma adapté existe déjà, mais il montre
honnêtement les étapes 2→6 en « À FAIRE » : ne le présentez pas comme terminé.

---

## 2️⃣ Les 3 livrables demandés (1ʳᵉ capture) : ce qui est prêt

| # | Demandé par le prof | État | Ce que vous avez |
|---|---|---|---|
| 1 | **Capture pipeline : l’architecture complète** | 🟡 **Schéma prêt, captures réelles à faire** | ✅ `docs/pipeline.png` existe (généré par `docs/generer_pipeline.py`). ⬜ Les captures réelles des étapes 2→6 sont impossibles tant qu’elles ne sont pas codées. |
| 2 | **Repository : code de l’IA + l’endpoint API** | 🟡 **Code prêt, à merger** | ✅ Code IA : `src/` ; ✅ endpoint API : `api/main.py` (PR nº10, à merger dans `main`). ⚠️ Repo **privé** (`tsilavotsiory/Projet-IA-`) : le prof ne peut pas l’ouvrir → le passer **public** ou l’inviter comme collaborateur avant envoi. |
| 3 | **Lien Spaces Hugging Face : déploiement final** | ⬜ **Absent** | Aucune URL `https://huggingface.co/spaces/...` à envoyer pour l’instant. |

---

## 3️⃣ 📸 Captures à envoyer MAINTENANT (avec ce qui existe déjà)

À prendre dans cet ordre — ce sont les seules captures honnêtes possibles aujourd’hui :

| # | Capture | Comment la faire | Ce qu’on doit y voir |
|---|---|---|---|
| 1 | **Architecture du pipeline** | Ouvrir `docs/pipeline.png` en plein écran (ou sur GitHub : repo → `docs/` → `pipeline.png`) | Les 6 étapes, « 1. Modèle Whisper · P1 · FAIT » en vert, DVC/MLflow en optionnel |
| 2 | **Repo GitHub** | Page GitHub du repo (après l’avoir rendu public) | Nom du repo, README « Audio2SRT-Whisper », arborescence `src/ tests/ docs/` |
| 3 | **Code de l’IA** | VS Code ouvert sur `src/transcribe.py` (début du fichier) [+ `src/subtitles.py` dans un 2ᵉ onglet si place] | `transcribe_audio()`, `whisper.load_model()`, les imports — preuve du code IA |
| 4 | **Tests qui passent** | Terminal à la racine : `python -m unittest discover -s tests -v` | `Ran 29 tests … OK` |
| 5 | **Transcription réelle** | Lancer `python -m src.transcribe data/test.mp3 --model base --language fr`, puis ouvrir `outputs/test.srt` | Le `.srt` avec les timecodes (`00:00:00,000 --> …`) + le texte correspondant : **la preuve que l’IA fonctionne de bout en bout** |
| 6 | **Aide / langues** *(bonus)* | Terminal : `python -m src.transcribe --list-languages` | `mg = malagasy`, `fr`, `en`… (100 langues) |

> 💡 Pour la capture n°5, prenez un audio de **parole** (≈30 s, pas une chanson) :
> le texte sera propre et la capture convaincante.

## 4️⃣ 🚫 Captures à NE PAS envoyer (elles n’existent pas encore)

| Capture impossible | Pourquoi | Sera possible quand… |
|---|---|---|
| Swagger `/docs` de l’API | API codée (PR nº10), pas encore lancée chez toi | Après merge : `uvicorn api.main:app --reload --port 8000` → http://localhost:8000/docs |
| CI verte GitHub Actions | Pas de `.github/workflows/` | P3 aura créé le workflow (badge vert dans le README) |
| `docker build` réussi | Pas de `Dockerfile` | P4 aura livré le Dockerfile (port 7860) |
| Space HF en ligne + lien | Aucun déploiement | P5 aura poussé le Space Docker sur huggingface.co |
| Rapport Evidently (data drift) | Pas de `monitoring/` | P6 aura créé `monitoring/rapport.py` → `rapport.html` |

**N’envoyez pas une ancienne capture du schéma du cours en les présentant comme les vôtres.**

---

## 5️⃣ Pour être complet avant l’envoi final (ordre minimal)

1. **P2 — API FastAPI** `api/main.py` : `GET /health` + `POST /transcribe` (upload → `{language, text, srt}`), modèle chargé une seule fois. → débloque tout le reste.
2. **P3 — CI** `.github/workflows/tests.yml` : tests à chaque push + badge dans le README.
3. **P4 — Docker** `Dockerfile` + `.dockerignore` (Python + ffmpeg + Whisper + API, port **7860**).
4. **P5 — HF Spaces** : créer le Space (SDK Docker), y pousser le code, tester depuis un téléphone → **coller l’URL dans le README**.
5. **P6 — Monitoring** *(si le temps le permet)* : logs des requêtes + rapport Evidently.
6. Rendre le repo GitHub **public**, régénérer `docs/pipeline.png` avec les statuts à jour, refaire les captures du §4.

Détail des tâches : [`PLAN_EQUIPE.md`](../PLAN_EQUIPE.md).

---

## 6️⃣ ✉️ Message type à envoyer au prof (quand c’est complet)

> Bonjour Monsieur,
>
> Voici notre projet **Audio2SRT-Whisper** — pipeline MLOps de transcription
> audio (malagasy, français, anglais) en texte et sous-titres `.srt` avec Whisper.
>
> 1. **Architecture du pipeline :** ci-joint (« capture pipeline ») + `docs/pipeline.png` dans le repo
> 2. **Repository (code de l’IA + endpoint API) :** https://github.com/tsilavotsiory/Projet-IA-
> 3. **Déploiement final (Hugging Face Spaces) :** https://huggingface.co/spaces/`<votre-compte>`/`<nom-du-space>`
>
> Merci, cordialement.
