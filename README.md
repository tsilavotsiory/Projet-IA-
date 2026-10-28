# Projet IA — Transcripteur audio en texte (Whisper)

Outil qui prend un fichier audio (`.mp3`, `.wav`, `.m4a`, …) et génère
automatiquement le **fichier sous-titre `.srt`** correspondant,
avec le modèle open-source **Whisper d'OpenAI**.

## Répartition de l'équipe (6 personnes = 6 étapes du pipeline)

| # | Étape | Tâche | Statut |
|---|---|---|---|
| **1** | **Modèle / « Entraînement »** | **Cœur Whisper : audio → `.srt`, test en local** | ✅ **Démarré ici (Personne 1)** |
| 2 | Code | API FastAPI qui appelle `src/transcribe.py` (upload d'un audio) | ⬜ TODO — Personne 2 |
| 3 | CI/CD | GitHub Actions : lancer les tests à chaque push | ⬜ TODO — Personne 3 |
| 4 | Build | `Dockerfile` (+ `docker-compose.yml` si besoin) | ⬜ TODO — Personne 4 |
| 5 | Deploy | Mise en ligne pour les utilisateurs | ⬜ TODO — Personne 5 |
| 6 | Monitor | Evidently / logs : durée des audios, langue, erreurs, data drift | ⬜ TODO — Personne 6 |

> Remarque : Whisper est déjà entraîné par OpenAI. L'étape 1 consiste donc à
> charger le modèle pré-entraîné et à prouver la transcription de bout en bout,
> pas à entraîner un modèle avec scikit-learn. DVC/MLflow de la photo pourront
> servir plus tard (versionner les audios de test / enregistrer les essais de modèles)
> si l'équipe ou l'enseignant l'exige — ce n'est pas nécessaire pour démarrer.

---

## 👉 TA PART (Personne 1) : démarrer en 5 commandes

> 🖥️ **Tu utilises VS Code ? Suis plutôt [GUIDE_VSCODE.md](GUIDE_VSCODE.md)** :
> le même démarrage, expliqué clic par clic.

### Prérequis (une seule fois, sur ta machine)

1. **Python 3.9+**
2. **ffmpeg** (obligatoire pour Whisper, ce n'est pas un paquet pip) :
   - Ubuntu/Debian : `sudo apt install ffmpeg`
   - macOS : `brew install ffmpeg`
   - Windows : `winget install ffmpeg` (puis rouvrir le terminal)
   - Vérifier : `ffmpeg -version`

> ⚠️ **Toutes les commandes ci-dessous se lancent depuis la racine du projet**
> (le dossier qui contient `requirements.txt`, `src/`, `tests/`). Si ton terminal
> affiche `.../src>`, remonte avec `cd ..`. C'est la cause n°1 des erreurs
> « fichier introuvable » / « module not found ».

### Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt  # long la 1re fois (PyTorch est gros), c'est normal
```

### Test rapide sans modèle (vérifie déjà ton code)

```bash
python -m unittest discover -s tests -v
python -m src.transcribe --help
```

*(la forme courte `python src/transcribe.py --help` fonctionne aussi)*

### Vraie transcription

Mets un petit audio de test dans `data/` (voir `data/README.md`), puis :

```bash
# 1er essai : modèle "tiny" = rapide, juste pour vérifier que tout marche
python -m src.transcribe data/test.mp3 --model tiny --language fr

# Quand ça marche : modèle "base" (ou "small") = meilleur texte, plus lent
python -m src.transcribe data/test.mp3 --model base --language fr
```

Résultat dans `outputs/` :

- `test.srt` ← **le livrable demandé** (ouvrable avec VLC : *Sous-titres → Ajouter un fichier de sous-titres*)
- `test.txt` ← le même texte, sans les temps

Exemple de contenu `.srt` obtenu :

```srt
1
00:00:00,000 --> 00:00:02,500
Bonjour tout le monde

2
00:00:02,500 --> 00:00:04,000
Bienvenue dans le projet
```

### ✅ Tu as fini ta part quand…

- [ ] `python -m unittest discover -s tests -v` passe
- [ ] un vrai audio produit un `.srt` correct dans `outputs/`
- [ ] tu as **commit + push** ce code, et prévenu l'équipe

La Personne 2 pourra alors brancher FastAPI sur la fonction
`transcribe_audio()` de `src/transcribe.py` **sans modifier ton code**.

### Problème fréquent

| Erreur | Cause probable |
|---|---|
| `ERROR: Could not open requirements file … 'requirements.txt'` | Commande lancée depuis `src/` : `cd ..` puis relance |
| `ImportError: Start directory is not importable: 'tests'` | Idem : lancer les tests depuis la racine du projet |
| `ModuleNotFoundError: No module named 'src'` | Idem : `python -m src.transcribe …` se lance depuis la racine |
| `FileNotFoundError: ffmpeg` / `No such file or directory` | ffmpeg non installé (voir Prérequis) |
| Installation très longue | Normal : PyTorch fait plusieurs centaines de Mo |
| Transcription lente sur CPU | Commencer par `--model tiny`, audio court |
| Texte de mauvaise qualité | Passer à `--model small`, préciser `--language fr` |

## 🚑 Scripts Windows (double-clic, aucun `cd` à faire)

> 📂 **Peu importe le nom du dossier** : la « racine du projet » est simplement le
> dossier qui contient `requirements.txt`, `src/`, `tests/`, `data/`. Que ce soit
> `D:\Projet IA\Projet-IA-` ou `D:\Projet IA` (projet mis à plat), c'est **ce
> dossier-là** qu'il faut utiliser dans toutes les commandes.

| Fichier | Rôle |
|---|---|
| **`demarrer.bat`** | `.venv` + `pip install -r requirements.txt` + tests |
| **`verifier.bat`** | vérifie Python, les 6 tests, l'aide et `ffmpeg` |
| **`creer_audio_test.bat`** | fabrique `data\test.mp3` avec la voix de Windows (pas besoin de micro) |
| **`transcrire.bat`** | transcrit un audio de `data\` (glisse-dépose le fichier dessus) |
| **`diagnostic.bat`** | génère `diagnostic.txt` avec toutes les infos de dépannage |

Ils se replacent **tout seuls** à la racine du projet : le dossier depuis lequel
tu les lances n'a aucune importance (c'est justement ce qui casse `pip` quand le
terminal est au mauvais endroit).

> ⚠️ `pip install -r requirements.txt` ne fonctionne que si le terminal est
> **dans le dossier du projet**. Sinon :
> `ERROR: Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'`.
> Solution : `cd` vers le dossier qui contient ce fichier, ou donne le chemin
> complet : `pip install -r "D:\chemin\Projet-IA-\requirements.txt"`.

## Structure du projet

```text
.
├── src/
│   ├── transcribe.py   # Personne 1 : charge Whisper, transcrit un audio
│   └── subtitles.py    # Personne 1 : segments Whisper -> fichier .srt
├── tests/
│   ├── test_subtitles.py     # conversion des segments en .srt
│   └── test_transcribe.py    # erreurs de la ligne de commande (sans Whisper)
├── data/               # audios de test locaux (ignorés par Git)
├── outputs/            # .srt / .txt générés (ignorés par Git)
├── demarrer.bat        # Windows : double-clic = install + tests
├── verifier.bat        # Windows : double-clic = verification rapide
├── creer_audio_test.bat # Windows : fabrique data/test.mp3 (voix Windows)
├── transcrire.bat      # Windows : glisser un audio dessus -> .srt
├── diagnostic.bat      # Windows : rapport de depannage
├── *.ps1               # scripts appeles par les .bat
└── requirements.txt
# À créer par les autres : api FastAPI (P2), .github/workflows (P3),
# Dockerfile (P4), déploiement (P5), monitoring/ (P6)
```
