# Guide VS Code — Personne 1 (démarrage, pas à pas)

> Ton seul objectif : mettre un fichier audio dans `data/`, lancer **une** commande,
> et récupérer le fichier sous-titre dans `outputs/`. Rien d'autre.
> Les commandes ci-dessous sont écrites pour **Windows + VS Code**
> (les différences Mac/Linux sont indiquées quand il y en a).

---

## 🚑 Solution express — les scripts qui font tout (aucun `cd` à faire)

Le dossier du terminal est la cause n°1 de TOUTES les erreurs de ce guide.
Ces quatre fichiers, à la racine du projet, s'en occupent pour toi :
tu les **double-cliques**, ils se replacent tout seuls au bon endroit.

| Fichier | Ce qu'il fait |
|---|---|
| **`demarrer.bat`** | installe tout : `.venv` + `pip install -r requirements.txt` + tests (1re fois, long) |
| **`verifier.bat`** | vérifie l'installation : version de Python, 6 tests, aide, `ffmpeg` (10 s) |
| **`creer_audio_test.bat`** | **pas d'audio sous la main ?** il fabrique `data\test.mp3` avec la voix de Windows |
| **`transcrire.bat`** | transcrit un audio de `data\` en `.srt` (glisse-dépose ton fichier dessus !) |
| **`tester_langues.bat`** | transcrit **tous** les audios de `data\` et compare les langues détectées |
| **`diagnostic.bat`** | écrit `diagnostic.txt` avec tous les infos utiles si ça bloque |

Exemple : tu enregistres `test.mp3` → tu le **glisses sur `transcrire.bat`** →
le `.srt` apparaît dans `outputs\`. Pas de commande, pas de dossier à gérer.

> 📌 Pourquoi `pip install -r requirements.txt` échoue chez toi : `requirements.txt`
> est dans `D:\Projet IA\Projet-IA-\`, mais le terminal est ouvert dans
> `D:\Projet IA\`. `pip` cherche le fichier **dans le dossier courant**, pas dans
> les sous-dossiers. Deux solutions au choix :
>
> ```powershell
> # A) se déplacer d'abord (le plus propre)
> cd "D:\Projet IA\Projet-IA-"
> pip install -r requirements.txt
>
> # B) donner le chemin complet, sans bouger
> pip install -r "D:\Projet IA\Projet-IA-\requirements.txt"
> ```

---

## Étape 0 — À installer une seule fois sur ton PC

1. **VS Code** : https://code.visualstudio.com
2. **Python 3.9 ou +** : https://www.python.org/downloads/
   ⚠️ À l'installation, coche **« Add Python to PATH »**.
3. **Git** : https://git-scm.com/downloads
4. **ffmpeg** (obligatoire pour Whisper) : ouvre un terminal Windows
   (touche `Windows`, tape `cmd`, Entrée) et lance :
   ```powershell
   winget install ffmpeg
   ```
   Puis **ferme et rouvre** le terminal et VS Code.
   *(Mac : `brew install ffmpeg` — Linux : `sudo apt install ffmpeg`)*
5. Dans VS Code, installe l'extension **Python** (de Microsoft) :
   icône « Extensions » à gauche → cherche `Python` → *Install*.

---

## Étape 1 — Récupérer le projet depuis GitHub (méthode terminal)

Ouvre le terminal de VS Code (**Terminal → Nouveau terminal**) et tape
**exactement** cette ligne — ⚠️ **sans les deux-points `:`** — puis Entrée :

```powershell
git clone https://github.com/tsilavotsiory/Projet-IA-.git
```

Attends la fin du téléchargement. Git a créé un **sous-dossier `Projet-IA-`**.

Ensuite, ouvre CE dossier dans VS Code (étape indispensable) :

1. Menu **Fichier → Ouvrir le dossier…**
2. Sélectionne le dossier **`Projet-IA-`** qui vient d'être créé → *Sélectionner le dossier*.
3. Si VS Code demande si tu fais confiance aux auteurs → **Oui, je fais confiance aux auteurs**.

✅ Dans l'explorateur à gauche, tu dois voir : `src/`, `tests/`, `data/`, `outputs/`,
`requirements.txt`, `README.md`, `GUIDE_VSCODE.md`.

✅ Et dans le terminal (rouvre-le avec **Terminal → Nouveau terminal**), la ligne
doit se terminer par **`Projet-IA->`** — si elle se termine par un autre dossier,
c'est que tu n'as pas ouvert le bon dossier : refais cette étape.

> ❌ Erreur `git: ':' is not a git command` ? C'est que tu as tapé `git : clone …`.
> Dans le terminal on écrit `git clone …` (sans `:`). Le texte « Git: Clone » avec
> deux-points, c'est le nom d'une commande du menu `Ctrl+Shift+P`, **pas** une
> commande de terminal. Ne mélange pas les deux.

---

## ⚠️ Règle d'or — toutes les commandes partent de la racine du projet

**La racine du projet**, c'est le dossier qui contient `requirements.txt`, `src/`,
`tests/`, `data/`, `outputs/` — en général un dossier nommé `Projet-IA-`
(par exemple `D:\Projet IA\Projet-IA-`).

🔎 **Test visuel en 1 seconde** : dans l'explorateur à gauche, tu dois voir
`src`, `tests`, `data`, `outputs` **directement**, sans ouvrir de sous-dossier.
Si tu dois déplier un dossier `Projet-IA-` pour les voir, c'est que VS Code a
ouvert le **dossier parent** : chaque nouveau terminal s'ouvre alors dans le
parent, et toutes les commandes échouent. Correction définitive :
**Fichier → Ouvrir le dossier… → choisis `Projet-IA-`** (pas `Projet IA`).

👉 **Regarde toujours le début de la ligne du terminal avant de taper une commande.**
Il doit se terminer par `Projet-IA>` :

```text
(.venv) PS D:\Projet IA\Projet-IA>     ✅ BON : on est à la racine
(.venv) PS D:\Projet IA\Projet-IA-\src> ❌ MAUVAIS : on est dans src/
(.venv) PS D:\Projet IA>                ❌ MAUVAIS : on est un dossier trop haut
```

Pour vérifier / se remettre au bon endroit :

```powershell
Get-Location          # affiche le dossier courant
dir                   # tu dois voir : src  tests  data  outputs  requirements.txt
cd ..                 # remonter d'un dossier (si tu es dans src/)
cd "D:\Projet IA\Projet-IA-"   # ou aller directement à la racine
```

### 🎯 Le raccourci qui règle tous les cas

Si ton prompt affiche `...\Projet-IA-\src>`, tape **une seule chose** :

```powershell
cd ..
```

Le prompt doit alors devenir `(.venv) PS D:\Projet IA\Projet-IA->`, et les commandes
`pip`, `unittest` et `python -m src.transcribe` fonctionnent immédiatement.

Presque **toutes** les erreurs « fichier introuvable » viennent de là :

| Commande | Lancée depuis `src/` → erreur | Où il faut la lancer |
|---|---|---|
| `pip install -r requirements.txt` | `Could not open requirements file … 'requirements.txt'` | racine |
| `python -m unittest discover -s tests -v` | `ImportError: Start directory is not importable: 'tests'` | racine |
| `python -m src.transcribe …` | `No module named 'src'` | racine |

---

## Étape 2 — Ouvrir le terminal de VS Code et tout préparer

Ouvre le terminal : menu **Terminal → Nouveau terminal** (ou `` Ctrl + ` ``).
Vérifie d'abord que tu es bien à la **racine** (voir « Règle d'or » ci-dessus) :
la ligne doit finir par `Projet-IA>`. Puis copie-colle ces commandes **une par une** :

```powershell
python --version        # doit afficher Python 3.x
ffmpeg -version         # doit afficher la version de ffmpeg
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

- Après `activate`, tu dois voir `(.venv)` au début de la ligne : c'est bon signe.
- 💡 Le dossier `.venv` doit être **dans** `Projet-IA-` (au même niveau que `requirements.txt`).
  Si tu l'as créé un dossier plus haut (dans `D:\Projet IA`), le plus simple est de le
  supprimer et de refaire `python -m venv .venv` depuis la racine du projet.
  Sinon, l'activation se fait avec `..\.venv\Scripts\Activate.ps1`.
- `pip install` est **long la première fois** (PyTorch est gros, plusieurs centaines de Mo).
  Laisse finir, ne ferme pas VS Code.
- Si `activate` affiche une erreur rouge sur les « scripts désactivés » (Windows) :
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
  ```
  (réponds `O` ou `Y`), puis relance `.\.venv\Scripts\Activate.ps1`.
- *(Mac/Linux : l'activation se fait avec `source .venv/bin/activate`)*

Ensuite, dis à VS Code d'utiliser cet environnement :
`Ctrl + Shift + P` → **`Python: Select Interpreter`** → choisis celui qui contient **`.venv`**.

> 🔁 Les jours suivants, tu n'auras qu'à rouvrir le terminal et relancer
> `.\.venv\Scripts\Activate.ps1`. L'installation, c'est une seule fois.

---

## Étape 3 — Test rapide (sans audio, 10 secondes)

⚠️ Toujours depuis la **racine** du projet (`...\Projet-IA>`), **pas** depuis `src/`.
Dans le même terminal :

```powershell
python -m unittest discover -s tests -v
python -m src.transcribe --help
```

✅ Si tu vois `OK` pour les tests et l'aide s'afficher : ton installation est bonne.

---

## Étape 4 — Mettre un audio de test

1. Enregistre un petit audio de 10 à 30 secondes (le dictaphone du téléphone suffit)
   ou prends n'importe quel `.mp3` court.
   **Pas de micro ?** Double-clique sur **`creer_audio_test.bat`** : il génère
   `data\test.mp3` en synthèse vocale Windows (phrase française déjà prête).
2. Dans l'explorateur de VS Code, **glisse-dépose** le fichier dans le dossier **`data/`**.
3. Renomme-le **`test.mp3`** (clic droit sur le fichier → *Renommer*).
   *(Un `test.wav` marche aussi, adapte juste la commande de l'étape 5.)*

---

## Étape 5 — Lancer la transcription 🎙️ → 📄

```powershell
python -m src.transcribe data/test.mp3 --model tiny --language fr
```

- La **première fois**, Whisper télécharge le modèle : c'est normal, attends.
- `--model tiny` = rapide, juste pour vérifier que tout marche.
- Quand ça marche, relance avec un meilleur modèle (texte plus juste, plus lent) :
  ```powershell
  python -m src.transcribe data/test.mp3 --model base --language fr
  ```

✅ Résultat dans `outputs/` :

- **`test.srt`** ← le fichier sous-titre demandé (clique dessus dans VS Code pour le lire)
- `test.txt` ← le même texte sans les temps

Pour le vérifier « pour de vrai » : ouvre la vidéo/l'audio dans **VLC** →
menu *Sous-titres → Ajouter un fichier de sous-titres* → choisis `outputs/test.srt`.

---

## Étape 5 bis — Tester d'autres langues (malagasy, anglais, ...)

1. Voir les langues disponibles :
   ```powershell
   python -m src.transcribe --list-languages
   ```
2. Transcrire en malagasy :
   ```powershell
   python -m src.transcribe data/test.mp3 --model small --language mg --no-condition
   ```
   (`mg`, `mlg` et `malagasy` sont équivalents ; sans `--language`, Whisper détecte tout seul)
   - `--model small` : meilleur que `tiny`, encore raisonnable sur CPU
   - `--no-condition` : évite les boucles de répétition
3. **Si le texte est incompréhensible** (répétitions, mots inventés) : c'est
   normal pour le malagasy avec Whisper. Le script t'affiche maintenant une
   alerte `ATTENTION - qualite de la transcription`. Voir le README,
   section « Le texte est du charabia ».
4. Pour comparer plusieurs audios/langues d'un coup : nomme les fichiers
   `mg_test.mp3`, `fr_test.mp3`, `en_test.mp3` dans `data\`, puis double-clique sur
   **`tester_langues.bat`** → rapport dans `outputs\rapport_langues.txt`.

> ⚠️ Le malagasy est **dans** la liste de Whisper mais avec très peu de données :
> le texte sera approximatif. Détails et alternatives (modèles spécialisés) dans
> le README, section « Tester plusieurs langues ».

---

## Étape 6 — Envoyer sur GitHub (seulement si tu as modifié du code)

Les audios de `data/` et les résultats de `outputs/` sont **ignorés par Git** (trop lourds) :
si tu as juste fait des tests, il n'y a rien à envoyer, et c'est normal.

Si tu modifies du code (.py, README…) :

1. Icône **Contrôle de code source** à gauche (les 3 ronds reliés) ou `Ctrl + Shift + G`.
2. Clique le **`+`** à côté de chaque fichier modifié.
3. Écris un message (ex. `test transcription ok`) → bouton **Valider (Commit)**.
4. Bouton **Synchroniser les modifications (Sync/Push)**.

---

## 🆘 Erreurs fréquentes

| Ce que tu vois | Solution |
|---|---|
| `git: ':' is not a git command` | Tu as tapé `git : clone …` dans le terminal : la bonne commande est `git clone …` **sans les deux-points** (Étape 1) |
| `ERROR: Could not open requirements file: … 'requirements.txt'` | Tu es dans `src/` (ou ailleurs). Fais `cd ..` jusqu'à ce que la ligne finisse par `Projet-IA>` (Règle d'or) |
| `ImportError: Start directory is not importable: 'tests'` | Même cause : `unittest` est lancé depuis `src/`, où le dossier `tests/` n'existe pas. `cd ..` puis relance |
| `ModuleNotFoundError: No module named 'src'` | Même cause : la commande `python -m src.transcribe …` se lance depuis la racine, pas depuis `src/` |
| `FFmpeg is not installed` / `ffmpeg introuvable` | ffmpeg pas installé ou terminal pas rouvert après `winget install ffmpeg` (Étape 0) |
| `'python' n'est pas reconnu…` | Python pas dans le PATH : réinstalle-le en cochant « Add Python to PATH », ou essaie la commande `py` au lieu de `python` |
| `FileNotFoundError` / `ffmpeg` introuvable | ffmpeg pas installé (Étape 0), puis **redémarre VS Code** |
| Erreur rouge « scripts désactivés » à l'activation | Commande `Set-ExecutionPolicy…` de l'Étape 2 |
| `.\.venv\Scripts\Activate.ps1` « n'est pas reconnu » | Le `.venv` n'est pas dans le projet (créé un dossier trop haut) : recrée-le depuis la racine avec `python -m venv .venv` |
| `No module named whisper` | Tu as oublié `.\.venv\Scripts\Activate.ps1` ou `pip install -r requirements.txt` |
| Transcription très lente | Normal sur CPU : reste en `--model tiny` / `base` avec un audio court |
| Texte en mauvaise langue / faux | Ajoute `--language fr` et passe à `--model small` |

---

## ✅ Ta part est terminée quand…

- [ ] les tests de l'Étape 3 affichent `OK`
- [ ] un vrai audio a produit `outputs/test.srt` avec un texte correct
- [ ] tu as prévenu l'équipe que la Personne 2 peut commencer
      (elle branchera FastAPI sur `src/transcribe.py`, sans toucher à ton code)
