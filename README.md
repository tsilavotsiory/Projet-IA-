# Audio2SRT-Whisper — Transcripteur audio → sous-titres `.srt` (Whisper)

> 🏷️ **Nom du projet : Audio2SRT-Whisper** — Pipeline MLOps de transcription
> audio multilingue (malagasy · français · anglais) en texte et sous-titres `.srt`.
> 📦 État des livrables à rendre au prof + captures à envoyer :
> [`docs/LIVRAISON_PROF.md`](docs/LIVRAISON_PROF.md) — pas à pas exact (VS Code, Git, GitHub, captures) :
> [`docs/GUIDE_CAPTURES_PAS_A_PAS.md`](docs/GUIDE_CAPTURES_PAS_A_PAS.md).

[![Tests](https://github.com/tsilavotsiory/Projet-IA-/actions/workflows/tests.yml/badge.svg)](https://github.com/tsilavotsiory/Projet-IA-/actions/workflows/tests.yml)

> 🚀 **Démo en ligne (Hugging Face Spaces)** : https://tsilavotsiory-projet-ia-audio-srt.static.hf.space — transcription Whisper exécutée dans le navigateur (Space statique gratuit, aucun serveur requis).

Outil qui prend un fichier audio (`.mp3`, `.wav`, `.m4a`, …) et génère
automatiquement le **fichier sous-titre `.srt`** correspondant,
avec le modèle open-source **Whisper d'OpenAI**.

## Répartition de l'équipe (6 personnes = 6 étapes du pipeline)

| # | Étape | Tâche | Statut |
|---|---|---|---|
| **1** | **Modèle / « Entraînement »** | **Cœur Whisper : audio → `.srt`, test en local** | ✅ **Démarré ici (Personne 1)** |
| 2 | Code | API FastAPI qui appelle `src/transcribe.py` (upload d'un audio) | ⬜ TODO — Personne 2 |
| 3 | CI/CD | GitHub Actions : lancer les tests à chaque push | ✅ **Fait (Personne 3)** — branche `p3-ci` |
| 4 | Build | `Dockerfile` (+ `docker-compose.yml` si besoin) | ⬜ TODO — Personne 4 |
| 5 | Deploy | Mise en ligne sur **Hugging Face Spaces** (lien demandé par le prof) | ⬜ TODO — Personne 5 |
| 6 | Monitor | Evidently / logs : durée des audios, langue, erreurs, data drift | ⬜ TODO — Personne 6 |

> 📋 **Plan détaillé de l'équipe : [PLAN_EQUIPE.md](PLAN_EQUIPE.md)** — fiches de tâches
> P2 → P6 (fichiers à créer, étapes, critères « terminé quand »), ordre de travail,
> règles Git à 6 et checklist des **3 livrables à envoyer au prof**.
> Schéma de l'architecture complète : [`docs/pipeline.png`](docs/pipeline.png).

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
| `extension non supportee (.aac)` | convertis d'abord : `ffmpeg -i entree.aac sortie.mp3` (`.aac`, `.aiff`, `.opus`, `.wma`, `.mkv` sont acceptés depuis la v0.2) |
| `can't open file ... [fichier.py](http://fichier.py)` | tu as collé un lien Markdown au lieu du nom : tape le nom du fichier à la main |
| `SyntaxError` dans un `python -c "..."` | les `*` viennent de la mise en forme du chat (`_` et `*` deviennent de l'italique) : recopie la commande sans `*` |
| Installation très longue | Normal : PyTorch fait plusieurs centaines de Mo |
| `ERROR: Operation cancelled by user` | Tu as appuyé sur `Ctrl+C` pendant `pip install` : rien n'est cassé, relance la même commande (le cache pip évite de re-télécharger) |
| `KeyboardInterrupt` pendant `demucs` ou `whisper` | `Ctrl+C` (ou une touche pressée dans le terminal) : rien n'est cassé, relance. Le chargement de PyTorch prend 20 à 40 s **sans rien afficher** : c'est normal, ne touche pas au clavier |
| Transcription lente sur CPU | Commencer par `--model tiny`, audio court |
| Texte de mauvaise qualité | Passer à `--model small`, préciser `--language fr` |

## 🌍 Tester plusieurs langues (dont le malagasy)

### Voir les langues comprises par Whisper

```bash
python -m src.transcribe --list-languages
```

100 entrées `code=nom` (`mg=malagasy`, `fr=french`, `en=english`, `sw=swahili`, ...).

### Choisir la langue

Options utiles : `--no-condition` (coupe les boucles), `--prompt "texte"`
(amorce d'orthographe), `--model turbo` (meilleur rapport qualité/vitesse).

`--language` accepte **le code ou le nom**, en majuscules ou non :

```bash
python -m src.transcribe data/test.mp3 --language mg        # malagasy
python -m src.transcribe data/test.mp3 --language malagasy   # pareil
python -m src.transcribe data/test.mp3 --language mlg        # code ISO 639-3, pareil
python -m src.transcribe data/test.mp3                       # sans --language : detection auto
```

Une langue inconnue est refusée **avant** de télécharger le modèle, avec des
suggestions. Les langues très peu dotées (malagasy, maori, lingala, tibétain...)
affichent un avertissement de qualité.

### Tester tous tes audios d'un coup

1. Nomme chaque fichier avec le code de sa langue devant :
   `data\mg_test.mp3`, `data\fr_test.mp3`, `data\en_test.mp3`, `data\sw_test.mp3`...
   *(un fichier sans préfixe reconnu est transcrit en détection automatique)*
2. Double-clique sur **`tester_langues.bat`** (ou `.	ester_langues.ps1 -Model small`).
3. Le rapport arrive dans **`outputs\rapport_langues.txt`** :

```text
FICHIER                ATTENDU    DETECTE      DEBUT DU TEXTE
----------------------------------------------------------------------------
mg_test.mp3            mg         sw           ...
fr_test.mp3            fr         fr           Bonjour tout le monde...
```

Colonne **DETECTE** = ce que Whisper reconnaît tout seul : c'est l'info la plus
utile pour savoir si ta langue est bien prise en charge.

### 🔍 Vérifier ce que Whisper *entend* (sans transcrire)

Le plus simple, sans option spéciale :

```bash
python detecter.py data/test1.m4a
```

```text
CODE  LANGUE                PROBABILITE
----------------------------------------------
te    telugu                 27.9 %
es    spanish                20.5 %
id    indonesian              7.7 %
...
=> Langue la plus probable : te - telugu (27.9 %)
   Le modele hesite beaucoup (score < 50 %).
```

⚠️ **Résultat réel obtenu sur `data/test1.m4a` (chanson malagasy) : `mg`
n'apparaît même pas dans le top 5.** Sur de la musique, Whisper n'identifie
aucune langue : les scores sont tous bas et dispersés. C'est la preuve que
`--language mg` **force** une langue que l'audio ne contient pas — d'où le
pseudo-malagasy inventé.

Variant avec le module `src` :


```bash
python -m src.transcribe data/test1.m4a --detect-only --model tiny
```

```text
Langues detectees par Whisper (tiny) sur data/test1.m4a :
  mg   malagasy              42.0 %
  en   english               21.0 %
  sw   swahili               11.0 %
  ...
```

- `mg` en tête → Whisper **entend** du malagasy : le problème est la production
  du texte (vocabulaire absent de l'entraînement), pas ta voix.
- une autre langue en tête avec un score élevé → l'audio est peut-être musical,
  bruité ou dans une autre langue.

### 🎵 Une chanson ne se transcrit pas

Whisper n'est pas un transcripteur de paroles : sur de la musique il **hallucine**
(phrases inventées, répétitions, `wwwwwwww`). Constaté sur `data/test1.m4a`
(chanson malagasy) : sortie inexploitable même avec `--no-condition`.
Pour tester correctement, il faut un **enregistrement de parole** de 30 s.

### 🔁 « Le texte est du charabia / il répète la même phrase »

C'est le symptôme classique : Whisper **boucle** (`Watchanli lu ku a yznaam` ×4)
quand il ne comprend pas l'audio. Trois causes, dans l'ordre de fréquence :

1. **La langue est très peu dotée** dans Whisper (malagasy, maori, lingala...) ;
2. **Le modèle est trop petit** pour cette langue (`tiny` est un jouet) ;
3. **Ce n'est pas de la parole** : Whisper ne sait pas transcrire un chant, une
   musique ou un audio très bruité — il invente.

Remèdes, du plus rapide au plus efficace :

```bash
# 1. couper les boucles
python -m src.transcribe data/test.mp3 --model small --language mg --no-condition

# 2. aider l'orthographe avec une amorce
python -m src.transcribe data/test.mp3 --model small --language mg --prompt "malagasy officiel"

# 3. tester si c'est la langue ou l'audio : le même extrait en français
python -m src.transcribe data/test.mp3 --model small --language fr
```

Le script affiche désormais automatiquement une alerte **qualité** quand il
détecte une boucle ou une langue peu dotée.

> 📌 Pour un résultat réellement utilisable en malagasy, il faut un modèle
> spécialisé (tableau ci-dessous) : Whisper de base ne suffira pas, quel que
> soit le modèle.

### ⚠️ Cas du malagasy : supporté, mais peu fiable

Whisper **liste** bien le malagasy (`"mg": "malagasy"` dans
`whisper/tokenizer.py`), mais avec très peu de données d'entraînement : attends-toi
à un texte approximatif, même avec `--model large`. Pistes pour un vrai résultat
(à faire à l'étape 2/3 du projet, pas à l'étape 1) :

| Solution | Remarque |
|---|---|
| `Sunbird/asr-whisper-51-african-languages` | Whisper fine-tuné sur 51 langues africaines, malagasy WER ≈ 13,7 % (93,5 h d'entraînement) — via `faster-whisper` |
| `facebook/mms-1b-all` avec `target_lang="mlg"` | Meta MMS, adaptateur malagasy dédié (1 162 langues) — via `transformers` |
| `Flo976/w2v-bert-malagasy` | w2v-BERT 2.0 spécialisé malagasy, ≈ 13,4 % WER sur phrases courtes |
| Fine-tuning Whisper sur tes propres audios | le plus juste pour ton accent/domaine, mais demande des données annotées |

> Méthode de travail conseillée pour comparer : transcris le **même** audio
> malagasy avec `--model tiny`, puis `base`, puis `small`, et compare les trois
> `.txt` dans `outputs/`. C'est la preuve expérimentale demandée à l'étape 1.

## 🎵 Transcrire les paroles d'une chanson (`paroles.bat`)

### Où ? Toujours dans le même dossier : `D:\Projet IA`

Il n'y a **aucun fichier à modifier**. Tu tapes les commandes dans le terminal
de VS Code, ouvert sur le dossier du projet. Le script range tout lui-même :

| Dossier | Rôle | Qui l'écrit |
|---|---|---|
| `data\` | tu **déposes** ta chanson ici (`.mp3`, `.aac`, `.m4a`, ...) | toi |
| `separated\` | la **voix isolée** : `separated\htdemucs\<nom>\vocals.wav` | `paroles.bat` |
| `outputs\` | le **résultat** : `<nom>.txt` (texte) et `<nom>.srt` (sous-titres) | `paroles.bat` |

### Comment ? Deux clics

1. Copie ta chanson dans `D:\Projet IA\data\`
2. **Double-clic sur `paroles.bat`** → il liste les audios de `data\` et demande
   lequel transcrire (ou glisse directement le fichier **sur** `paroles.bat`)
3. Il fait tout : séparation de la voix (demucs) → transcription (Whisper) →
   affichage des premières lignes, résultat dans `outputs\`

### En terminal (avec options)

```powershell
# la chanson entiere, modele small (bon compromis)
.\paroles.ps1 -Audio "data\The Beatles - Hey Jude (128).aac" -Model small -Language en

# plus rapide pour tester
.\paroles.ps1 -Audio "data\ma_chanson.mp3" -Model tiny -Language en
```

Les guillemets autour du chemin sont **obligatoires** s'il y a des espaces.

### Si tu le fais à la main (sans `paroles.bat`)

```powershell
# 1) isoler la voix (ici 6 min 35 pour 45 s d'audio : c'est lent sur CPU)
python -m demucs --two-stems=vocals data/en_heyjude.m4a
#    -> separated\htdemucs\en_heyjude\vocals.wav + no_vocals.wav

# 2) transcrire la voix seule, avec un bon modèle
python -m src.transcribe "separated\htdemucs\en_heyjude\vocals.wav" --model small --language en --no-condition

# 3) renommer le résultat (sinon chaque chanson écrase outputs\vocals.txt)
copy outputs\vocals.txt outputs\en_heyjude.txt
copy outputs\vocals.srt outputs\en_heyjude.srt

type outputs\en_heyjude.txt
```

Résultat obtenu sur Hey Jude (45 s, `small` + voix isolée) :

```text
It's now or never. Hey Jude, don't make it bad. Take a sad song and make it
better. Remember to let her into your heart. Then you can start to make it better.
```

> ⚠️ `It's now or never` au début est une **hallucination** sur le silence /
> l'instrumental : ce n'est pas dans la chanson. Whisper invente souvent une
> phrase au tout début d'un extrait.

### Ce que fait demucs, concrètement

`demucs --two-stems=vocals` sépare la chanson en 2 pistes : `vocals.wav` (la voix)
et `no_vocals.wav` (les instruments). Whisper transcrit **uniquement la voix** :
beaucoup moins d'hallucinations sur l'intro instrumentale et les `na na na`.

> ⚠️ Une chanson reste un exercice difficile : intro instrumentale, chœurs
> superposés, final a cappella. Attends-toi à des passages vides ou approximatifs.

## 🧪 Analyse automatique d'une chanson malagasy (`analyser_malagasy.bat`)

**Tout en un double-clic** : extrait court → voix isolée → malagasy + français → comparaison.

```powershell
.\analyser_malagasy.bat                              # prend data\test.mp3, choix auto de l'extrait
.\analyser_malagasy.bat data\test.mp3 120 45         # extrait de 45 s à partir de 2 min
```

Ce que fait le script :

1. lit la durée du fichier et coupe un extrait de **45 s** (par défaut au tiers de la
   chanson, pour éviter l'intro instrumentale) — c'est **5 min au lieu de 30 min**
2. `demucs` isole la voix → `separated\htdemucs\_extrait\vocals.wav`
3. Whisper transcrit la voix en **malagasy** → `outputs\_analyse_<nom>_mg.txt`
4. Whisper transcrit **la même voix** en **français** (témoin) → `outputs\_analyse_<nom>_fr.txt`
5. `comparer.py` compare les deux → `outputs\_comparaison.txt`

### Comment conclure

| Observation | Conclusion |
|---|---|
| français lisible **et** malagasy incohérent | c'est **la langue** qui manque à Whisper → modèle spécialisé (Sunbird) |
| les **deux** sont illisibles | mauvais passage (instrumental, chœurs) → relancer avec `-Debut 120` |
| malagasy cohérent | excellente nouvelle : Whisper s'en sort sur ce passage |

## 🥊 Comparer deux transcriptions (`comparer.py`)

Pour répondre à « Whisper entend-il vraiment du malagasy ou invente-t-il ? » :
on transcrit **le même audio** en `mg` puis en `fr`, et on compare.

```powershell
# même voix isolée, deux langues
python -m src.transcribe "separated\htdemucs\test1\vocals.wav" --model small --language mg --no-condition
copy outputs\vocals.txt outputs\test1_mg.txt
python -m src.transcribe "separated\htdemucs\test1\vocals.wav" --model small --language fr --no-condition
copy outputs\vocals.txt outputs\test1_fr.txt

python comparer.py outputs\test1_mg.txt outputs\test1_fr.txt --noms "MALAGASY (mg)" "FRANCAIS (fr)"
```

Sortie :

```text
INDICATEUR                MALAGASY (mg)           FRANCAIS (fr)
------------------------------------------------------------------------------
mots                      59                      24
mots uniques              42                      24
diversite (%)             71.2                    100.0
boucle detectee           non                     non
------------------------------------------------------------------------------
```

- **diversité basse (< 35 %)** + boucle détectée = hallucination
- le français propre sur le **même** audio prouve que le pipeline est bon :
  c'est alors la **langue** qui manque à Whisper

Ajoute `--cote-a-cote` pour afficher les deux textes en colonnes.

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
| **`tester_langues.bat`** | transcrit tous les audios de `data\` et compare les langues détectées |
| **`paroles.bat`** | paroles d'une chanson : sépare la voix (demucs) puis transcrit |
| **`comparer.py`** | compare deux transcriptions (malagasy vs français) avec statistiques |
| **`analyser_malagasy.bat`** | **tout en un** : extrait + voix isolée + malagasy + français + comparaison |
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
│   ├── subtitles.py    # Personne 1 : segments Whisper -> fichier .srt
│   └── languages.py    # Personne 1 : les 100 langues de Whisper (+ alias, validation)
├── tests/
│   ├── test_subtitles.py     # conversion des segments en .srt
│   ├── test_languages.py     # codes/noms de langues (mg, mlg, malagasy...)
│   └── test_transcribe.py    # erreurs de la ligne de commande (sans Whisper)
├── data/               # audios de test locaux (ignorés par Git)
├── outputs/            # .srt / .txt générés (ignorés par Git)
├── separated/          # voix isolée par demucs (ignoré par Git)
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
