# Guide VS Code — Personne 1 (démarrage, pas à pas)

> Ton seul objectif : mettre un fichier audio dans `data/`, lancer **une** commande,
> et récupérer le fichier sous-titre dans `outputs/`. Rien d'autre.
> Les commandes ci-dessous sont écrites pour **Windows + VS Code**
> (les différences Mac/Linux sont indiquées quand il y en a).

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

## Étape 2 — Ouvrir le terminal de VS Code et tout préparer

Ouvre le terminal : menu **Terminal → Nouveau terminal** (ou `` Ctrl + ` ``).
Copie-colle ces commandes **une par une** :

```powershell
python --version        # doit afficher Python 3.x
ffmpeg -version         # doit afficher la version de ffmpeg
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

- Après `activate`, tu dois voir `(.venv)` au début de la ligne : c'est bon signe.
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
| `'python' n'est pas reconnu…` | Python pas dans le PATH : réinstalle-le en cochant « Add Python to PATH », ou essaie la commande `py` au lieu de `python` |
| `FileNotFoundError` / `ffmpeg` introuvable | ffmpeg pas installé (Étape 0), puis **redémarre VS Code** |
| Erreur rouge « scripts désactivés » à l'activation | Commande `Set-ExecutionPolicy…` de l'Étape 2 |
| `No module named whisper` | Tu as oublié `.\.venv\Scripts\Activate.ps1` ou `pip install -r requirements.txt` |
| Transcription très lente | Normal sur CPU : reste en `--model tiny` / `base` avec un audio court |
| Texte en mauvaise langue / faux | Ajoute `--language fr` et passe à `--model small` |

---

## ✅ Ta part est terminée quand…

- [ ] les tests de l'Étape 3 affichent `OK`
- [ ] un vrai audio a produit `outputs/test.srt` avec un texte correct
- [ ] tu as prévenu l'équipe que la Personne 2 peut commencer
      (elle branchera FastAPI sur `src/transcribe.py`, sans toucher à ton code)
