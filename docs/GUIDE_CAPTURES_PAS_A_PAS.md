# 📸 Guide pas à pas — récupérer `pipeline.png`, faire les captures et les envoyer

> Ton projet s’appelle **Audio2SRT-Whisper**.
> Ce guide est pour **Windows + VS Code** (comme tes fichiers `.bat` / `.ps1`).
> Fais les étapes **dans l’ordre**, une par une. Après chaque commande, vérifie
> le « ✅ Résultat attendu ». Capture d’écran Windows = touches **`Windows + Maj + S`**
> (tu sélectionnes la zone, l’image part dans le presse-papiers).

---

## ⚠️ Pourquoi tu n’as pas `docs/pipeline.png` chez toi ?

Le fichier **existe sur GitHub**, dans le repo `tsilavotsiory/Projet-IA-`,
branche `main`, dossier `docs/` — je l’ai vérifié le 28/12/2026.
Donc sur ton PC, soit :

1. ton dossier du projet n’a **pas été mis à jour** (`git pull` pas fait), ou
2. tu ouvres **un autre dossier** que celui du projet Git (ex. une vieille copie).

👉 L’**Étape 1** ci-dessous règle les deux cas.

---

## ÉTAPE 0 — Ouvrir le BON dossier dans VS Code (1 minute)

1. Ouvre **l’Explorateur de fichiers** Windows (`Windows + E`).
2. Va dans le dossier de ton projet. C’est le dossier qui contient **en même temps** :
   `README.md`, `requirements.txt`, `src\`, `tests\`, `data\`.
   *(Chez toi ça peut être `D:\Projet IA` ou `D:\Projet IA\Projet-IA-` — l’important est que ces fichiers soient directement dedans, pas dans un sous-dossier.)*
3. **Clic droit sur ce dossier → « Ouvrir avec VS Code »**
   *(si l’option n’y est pas : ouvre VS Code → menu **Fichier → Ouvrir un dossier…** → choisis ce dossier → bouton « Sélectionner un dossier »).*
4. Dans VS Code, à gauche (icône Fichiers), tu dois voir `src`, `tests`, `docs`, `README.md`.
   - Tu ne vois **pas** de dossier `docs` ? → ton dossier n’est pas à jour : fais l’Étape 1.

---

## ÉTAPE 1 — Récupérer `docs/pipeline.png` (choisis UNE méthode)

### Méthode A (la normale) : mettre à jour ton projet avec Git

1. Dans VS Code, ouvre le terminal : menu **Terminal → Nouveau terminal**
   (raccourci : `Ctrl + ù`).
2. Vérifie que tu es **à la racine du projet** : le terminal doit finir par
   `Projet-IA->` ou `Projet IA>`.
   - ❌ Si ça finit par `src>` → tape `cd ..` puis Entrée.
3. Tape ces commandes, une par une, avec **Entrée** après chacune :

```powershell
git status           # doit dire : On branch main / nothing to commit
git pull origin main # télécharge la dernière version depuis GitHub
dir docs             # doit lister : generer_pipeline.py  et  pipeline.png
```

4. ✅ **Résultat attendu :** `dir docs` affiche `pipeline.png` (≈ 128 Ko).
5. Dans VS Code à gauche, clique sur le dossier **`docs`** puis sur **`pipeline.png`** :
   le schéma s’ouvre en aperçu. C’est ta **capture n°1** (Étape 4).

> 💡 Si `git pull` dit « Already up to date » mais que `pipeline.png` n’apparaît
> toujours pas dans VS Code : clique sur l’icône **actualiser** en haut de
> l’explorateur de fichiers VS Code, ou ferme/rouvre le dossier (menu Fichier → Ouvrir un dossier…).

### Méthode B (si la méthode A échoue) : télécharger le fichier depuis le navigateur

1. Va sur : **https://github.com/tsilavotsiory/Projet-IA-/blob/main/docs/pipeline.png**
2. Clique sur le fichier `pipeline.png`, puis sur l’icône **télécharger** (⬇️ « Download raw file »).
3. Le fichier arrive dans `Téléchargements`. **Glisse-le** dans ton dossier
   `Projet-IA\docs\` (Explorateur Windows).
4. ✅ `pipeline.png` est maintenant dans ton projet.

### Méthode C (si `docs\generer_pipeline.py` existe mais pas le `.png`) : régénérer l’image

Dans le terminal VS Code, à la racine du projet :

```powershell
pip install pillow
python docs/generer_pipeline.py
dir docs
```

✅ Résultat attendu : affichage `Schema genere : ...\docs\pipeline.png` et le fichier apparaît dans `docs\`.

---

## ÉTAPE 2 — Préparer l’environnement et lancer les tests (dans VS Code)

Toujours dans le **terminal VS Code**, à la racine du projet :

```powershell
python --version
```

- ✅ Résultat attendu : `Python 3.11.x` ou supérieur.
- Si `python` est introuvable : installe Python depuis python.org (coche « Add python.exe to PATH »), puis ferme/rouvre VS Code.

Ensuite, **double-clique sur `demarrer.bat`** dans l’Explorateur Windows
(à la racine du projet) : il crée l’environnement `.venv`, installe Whisper et lance les tests.
*(Alternative manuelle, dans le terminal :)*

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> ⏳ `pip install` peut durer plusieurs minutes la première fois (PyTorch est gros) : c’est normal, ne ferme pas le terminal.

Puis lance les tests :

```powershell
python -m unittest discover -s tests -v
```

✅ **Résultat attendu :**

```text
Ran 29 tests in ...
OK
```

📸 **CAPTURE N°2 (tests) :** laisse ce résultat affiché dans le terminal
et fais `Windows + Maj + S` sur cette zone.

---

## ÉTAPE 3 — Faire une vraie transcription (la preuve que l’IA marche)

1. Mets un fichier audio de **parole** (~30 secondes, voix claire, pas une chanson)
   dans le dossier `data\` du projet. Nom simple conseillé : `test.mp3`.
   - Pas d’audio sous la main ? **Double-clique sur `creer_audio_test.bat`** :
     il fabrique un `data\test.mp3` avec la voix de Windows.
2. Dans le terminal VS Code (racine du projet), tape :

```powershell
python -m src.transcribe data\test.mp3 --model tiny --language fr
```

3. ✅ **Résultat attendu :** chargement du modèle, puis lignes
   `Sous-titres : ...\outputs\test.srt` et `Texte brut : ...\outputs\test.txt`.
   *(Le 1ᵉʳ lancement télécharge le modèle : encore quelques minutes d’attente normale.)*
4. Quand ça marche, refais avec un meilleur modèle :

```powershell
python -m src.transcribe data\test.mp3 --model base --language fr
```

5. Dans VS Code à gauche, ouvre **`outputs\`** puis clique sur **`test.srt`** :
   tu vois les blocs numérotés avec les temps (`00:00:00,000 --> 00:00:02,500`).
6. 📸 **CAPTURE N°3 (preuve IA) :** capture du fichier `test.srt` ouvert dans VS Code,
   en laissant visibles les timecodes et le texte transcrit.

Bonus (30 secondes) — dans le terminal :

```powershell
python -m src.transcribe --list-languages
python -m src.transcribe --help
```

📸 **CAPTURE N°4 (bonus langues) :** capture du début de la liste
(on doit y voir `mg = malagasy`, `fr = french`, `en = english`).

---

## ÉTAPE 4 — Captures du code dans VS Code

1. Dans VS Code, clique sur **`src\transcribe.py`** pour l’ouvrir.
2. Remonte tout en haut du fichier (les **docstrings** qui expliquent le projet).
3. 📸 **CAPTURE N°5 (code IA) :** capture de cette première page de `transcribe.py`.
4. Ouvre aussi **`src\subtitles.py`** dans un onglet :
   📸 **CAPTURE N°6 (bonus) :** capture de `subtitles.py` (la conversion en `.srt`).

💡 Astuce lisibilité : menu **Affichage → Zoom** ou `Ctrl + +` pour grossir le texte avant la capture.

---

## ÉTAPE 5 — GitHub dans le navigateur (repo public + captures web)

### 5a. Rendre le repo accessible au prof (OBLIGATOIRE)

Ton repo est actuellement **privé** : le prof recevra une erreur s’il clique le lien.

1. Va sur **https://github.com/tsilavotsiory/Projet-IA-** (connecté avec ton compte).
2. Clique sur l’onglet **Settings** (en haut à droite de la page du repo).
3. Tout en bas, section **Danger Zone → Change visibility**.
4. Choisis **Public**, lis l’avertissement, tape le nom du repo pour confirmer, valide.
5. ✅ Le repo est maintenant lisible par le prof sans compte.

### 5b. Vérifier ton Git local (terminal VS Code)

```powershell
git status
git branch --show-current
git log --oneline -5
```

- `git branch --show-current` → doit afficher `main`.
- `git log --oneline -5` → la 1ʳᵉ ligne doit être le merge de la PR #8 (`fcef977`).
- Si `git status` montre des fichiers modifiés que tu ne connais pas : tape `git diff`
  pour voir, mais **n’annule rien sans comprendre** (demande à l’équipe).

### 5c. Captures web à faire

📸 **CAPTURE N°7 (page du repo) :** page d’accueil GitHub du repo
(nom du repo + README visible + dossiers `src/ tests/ docs/`).

📸 **CAPTURE N°8 (pipeline sur GitHub) :** dans le repo, clique sur le dossier
**`docs`** → clique sur **`pipeline.png`** → capture la page du schéma.
*(C’est la même image que ton fichier local : le prof la verra aussi comme ça.)*

---

## ÉTAPE 6 — Merger la CI (branche `p3-ci`, PR nº9) pour avoir le badge vert

La CI GitHub Actions est **déjà codée** mais seulement sur la branche `p3-ci`
(PR nº9 ouverte, pas encore mergée). Le prof, lui, regarde `main` : il faut merger.

1. Sur GitHub, ouvre l’onglet **Pull requests**, puis la PR nº9
   « P3 - CI GitHub Actions : tests automatiques a chaque push ».
2. Vérifie : 1 seul commit, fichiers touchés = `.github/workflows/tests.yml`, `README.md`, `PLAN_EQUIPE.md`.
3. Clique sur **Merge pull request**, puis **Confirm merge**.
4. Retourne dans VS Code (terminal, racine du projet) et mets ton PC à jour :

```powershell
git checkout main
git pull origin main
dir .github\workflows
```

✅ Résultat attendu : `tests.yml` apparaît dans ton projet.

5. Sur GitHub, clique sur l’onglet **Actions** : un run « Tests » doit démarrer
   automatiquement. Attends le **coche verte ✓** (quelques secondes).
6. 📸 **CAPTURE N°9 (CI verte) :** capture de l’onglet Actions avec le run vert
   — et/ou capture du haut du README GitHub avec le **badge CI vert**.

> ⚠️ Ne merge **pas** la PR nº6 (« creation de .github/workflows/ci.yml », ancienne) :
> elle ferait doublon avec la PR nº9. Laisse-la ouverte ou ferme-la plus tard.

---

## ÉTAPE 7 — Ranger et nommer tes captures, puis envoyer

1. Sur le Bureau Windows, crée un dossier **`Captures Prof`**.
2. Colle-y tes captures (`Ctrl + V` après `Windows + Maj + S`, ou enregistre-les
   directement dedans) et renomme-les dans cet ordre :

| Fichier à créer | Capture | Où |
|---|---|---|
| `01_pipeline.png` | Schéma complet des 6 étapes | VS Code (`docs\pipeline.png`) ou GitHub |
| `02_tests_29_OK.png` | `Ran 29 tests … OK` | Terminal VS Code |
| `03_transcription_srt.png` | `outputs\test.srt` avec timecodes | VS Code |
| `04_langues.png` | `--list-languages` (mg/fr/en) | Terminal VS Code |
| `05_code_transcribe.png` | Haut de `src\transcribe.py` | VS Code |
| `06_repo_github.png` | Page du repo public | Navigateur GitHub |
| `07_ci_verte.png` | Actions vertes / badge CI | Navigateur GitHub |

3. Envoie au prof **exactement les 3 pièces demandées** (modèle dans [`LIVRAISON_PROF.md`](LIVRAISON_PROF.md) §6) :
   ① la capture pipeline (`01_…`, + les autres captures en pièces jointes si le prof les accepte)
   ② le lien du repo **public**
   ③ le lien du Space — ⚠️ **voir Étape 8 : il n’existe pas encore**.

---

## ÉTAPE 8 — ⚠️ Ce qui manque encore AVANT un envoi « complet »

Les captures ci-dessus prouvent l’étape 1 (IA) et la CI. Mais le prof demande
aussi **l’endpoint API** et le **lien Spaces**, qui n’existent pas encore.
Dans l’ordre (détail des fiches : [`PLAN_EQUIPE.md`](../PLAN_EQUIPE.md)) :

1. **P2 — API FastAPI** (dans VS Code, terminal activé) :

```powershell
pip install fastapi uvicorn python-multipart
```

   Puis créer `api\main.py` avec `GET /health` et `POST /transcribe` qui appelle
   `transcribe_audio()` de `src\transcribe.py`, tester avec :

```powershell
uvicorn api.main:app --reload
```

   📸 Nouvelle capture possible ensuite : la page **Swagger** `http://localhost:8000/docs`
   dans le navigateur.

2. **P4 — Docker** : créer `Dockerfile` + `.dockerignore`, puis (Docker Desktop installé) :

```powershell
docker build -t audio2srt-whisper .
docker run -p 7860:7860 audio2srt-whisper
```

   📸 Capture possible ensuite : le terminal après `docker build` réussi.

3. **P5 — Hugging Face Spaces** (navigateur) : compte sur huggingface.co →
   *New Space* → SDK **Docker** → pousser le code → tester l’URL publique
   depuis un téléphone. 📸 Capture : le Space en ligne avec un upload réussi.
   Puis colle l’URL du Space dans le `README.md` du repo (`git add .` → `git commit` → `git push`).

4. **P6 — Monitoring Evidently** (si le temps le permet) : dossier `monitoring/`,
   rapport HTML. 📸 Capture : le rapport généré.

👉 **Règle d’envoi :** tant que les étapes 8.1→8.3 ne sont pas faites,
l’envoi au prof est **partiel** (livrables 2 et 3 incomplets). N’invente aucune capture.

---

## 🩺 Problèmes fréquents

| Symptôme | Solution |
|---|---|
| `dir docs` ne montre pas `pipeline.png` | Refaire l’Étape 1 méthode A (`git pull origin main`), sinon méthode B ou C |
| Le terminal affiche `... \src>` | Tu es dans le mauvais dossier : `cd ..` (le terminal doit rester à la racine du projet) |
| `git` n’est pas reconnu | Installer Git for Windows (git-scm.com), cocher « Git from the command line », rouvrir VS Code |
| `pip install` reste bloqué / très long | Normal la 1ʳᵉ fois (PyTorch). Ne ferme pas le terminal, attends la fin |
| `.\.venv\Scripts\Activate.ps1` refusé (« exécution de scripts désactivée ») | `Set-ExecutionPolicy -Scope Process Bypass` puis réessaie ; ou utilise simplement `demarrer.bat` |
| `python -m src.transcribe` dit « No module named src » | Commande lancée hors racine du projet : `cd ..` jusqu’à voir `requirements.txt` avec `dir`, puis relance |
| Le Space / Swagger / Docker introuvables | Normal : voir Étape 8 — ils ne sont pas encore codés, rien à capturer |
