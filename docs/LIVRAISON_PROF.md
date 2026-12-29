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
| 2 | **Code — FastAPI + `Model.pkl`** | ✅ **FAIT (PR nº11, coéquipier P2)** | `api/main.py` : `GET /health`, `POST /transcribe`, page web d'accueil, interface navigateur. Dépendances séparées dans `requirements-api.txt`. La chaîne empilée PR nº11→12→13→14 donne **45 tests OK** (vérifié le 29/12/2026 sur la tête `p6-monitoring`). `model.pkl`/`scikit-learn` : **non applicable** (Whisper déjà entraîné). Lancer (après merge) : `pip install -r requirements.txt -r requirements-api.txt` puis `uvicorn api.main:app --reload --port 8000` → http://localhost:8000/docs |
| 3 | **CI/CD GitHub** | 🟡 **Codée, non mergée** | `.github/workflows/tests.yml` existe sur la branche **`p3-ci`** (PR **nº9 ouverte**, 1 commit d’avance sur `main`) → à merger via GitHub pour que le prof voie le badge vert sur `main`. Voir `GUIDE_CAPTURES_PAS_A_PAS.md` Étape 6. |
| 4 | **Build Docker** | 🟡 **Codé (PR nº12)** | `Dockerfile` (torch CPU + ffmpeg, modèle `base` pré-téléchargé, port 7860), `.dockerignore`, `docker-compose.yml`. PR empilée sur `p2-api` : à merger **après** la PR nº11. Reste à prouver : `docker build` chez P4/P5. |
| 5 | **Deploy (HF Spaces)** | 🟡 **Docs prêtes (PR nº13), Space à créer** | `docs/deploy.md` + `docs/huggingface_README.md` (procédure pas à pas). ⚠️ **Aucun Space créé, aucun lien à rendre** tant que P5 n'a pas créé le Space Docker et testé l'URL publique. |
| 6 | **Monitor — Evidently** | 🟡 **Codé (PR nº14)** | `monitoring/` : journal JSONL des requêtes API + `rapport.py` (Evidently, dérive) + `rapport.html` d'exemple. PR empilée sur `p5-deploy` : à merger après les PR nº11→13. Réutilise la détection de répétition de P1. |
| — | DVC / MLflow (photo du prof) | ⬜ Optionnel | Non installés. Dans **votre** schéma (`docs/pipeline.png`) ils sont en pointillés « optionnels » : pas bloquant sauf si le prof les exige. |

**Verdict : étape 1 finie + mergée ; étapes 2 à 6 codées en PR ouvertes (nº9, 11, 12, 13, 14).** Il reste à les merger dans cet ordre, puis à lancer/preuver chaque capture, et à **créer réellement le Space HF** (livrable nº3).

---

## 2️⃣ Les 3 livrables demandés (1ʳᵉ capture) : ce qui est prêt

| # | Demandé par le prof | État | Ce que vous avez |
|---|---|---|---|
| 1 | **Capture pipeline : l’architecture complète** | 🟡 **Schéma prêt, captures réelles à faire** | ✅ `docs/pipeline.png` existe (généré par `docs/generer_pipeline.py`). ⬜ Les captures réelles des étapes 2→6 sont impossibles tant qu’elles ne sont pas codées. |
| 2 | **Repository : code de l’IA + l’endpoint API** | 🟡 **Code prêt, à merger** | ✅ Code IA : `src/` ; ✅ endpoint API : `api/main.py` (PR nº11 du coéquipier P2, à merger dans `main` ; la version doublon préparée dans la PR nº10 a été retirée pour ne garder qu'une seule API). ⚠️ Repo **privé** (`tsilavotsiory/Projet-IA-`) : le prof ne peut pas l’ouvrir → le passer **public** ou l’inviter comme collaborateur avant envoi. |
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
| Swagger `/docs` de l’API | API codée (PR nº11), pas encore lancée chez toi | Après merge de la PR nº11 : `uvicorn api.main:app --reload --port 8000` → http://localhost:8000/docs |
| CI verte GitHub Actions | PR nº9 ouverte, non mergée | Merger la PR nº9 → onglet Actions vert + badge dans le README |
| `docker build` réussi | `Dockerfile` codé (PR nº12), pas encore mergé/testé | Merger les PR nº11→12, installer Docker Desktop, `docker build -t audio2srt-whisper .` |
| Space HF en ligne + lien | Procédure écrite (PR nº13), Space non créé | Merger les PR nº11→13 puis suivre `docs/deploy.md` : créer le Space Docker, tester l'URL |
| Rapport Evidently (data drift) | Codé (PR nº14), non mergé | Merger la chaîne nº11→14, ouvrir `monitoring/rapport.html`, régénérer après de vraies requêtes API |

**N’envoyez pas une ancienne capture du schéma du cours en les présentant comme les vôtres.**

---

## 5️⃣ Pour être complet avant l’envoi final (ordre minimal)

0. **Merger les PR dans l'ordre** : nº9 (CI) → nº11 (API P2) → nº12 (Docker P4, empilée sur `p2-api`) → nº13 (docs déploiement P5) → nº14 (monitoring P6) → nº10 (cette doc, docs uniquement). Ne pas merger la vieille PR nº6 (ancienne CI en doublon).
1. **P2 — API FastAPI** : codée (PR nº11). Après merge : `pip install -r requirements.txt -r requirements-api.txt` + `uvicorn api.main:app --reload --port 8000` → capture `/docs`.
2. **P3 — CI** : codée (PR nº9). Après merge : capture Actions verte + badge.
3. **P4 — Docker** : codé (PR nº12). `docker build -t audio2srt-whisper .` → capture.
4. **P5 — HF Spaces** : procédure codée (PR nº13) ; reste à **créer le Space**, tester depuis un téléphone → **coller l’URL dans le README** = livrable nº3.
5. **P6 — Monitoring** : codé (PR nº14) ; ouvrir/régénérer `monitoring/rapport.html` → capture.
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
