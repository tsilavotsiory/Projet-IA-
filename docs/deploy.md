# 🚀 Déploiement Hugging Face Spaces (P5)

> Objectif : le **lien public** à envoyer au prof (livrable n°3).
> Quelqu’un ouvre le lien → envoie un audio → reçoit la transcription + les sous-titres.

**État actuel du projet pour ce déploiement :**
- ✅ API FastAPI + interface web à la racine `/` (PR #11, P2)
- ✅ `Dockerfile` prêt (branche `p4-docker`, P4) : Python, ffmpeg, Whisper, API, port 7860
- ⬜ Reste à faire : créer le Space, y pousser les fichiers, tester le build

> ⚠️ **Ordre conseillé :** laisser le chef merger d’abord la PR #9 (CI), puis la #11 (API), puis la PR Docker. Ensuite seulement, créer le Space avec les fichiers à jour.

---

## Étape 1 — Créer le compte et le Space (5 minutes)

1. Aller sur **huggingface.co** → créer un compte (compte de l’équipe ou du chef de projet).
2. **New Space** → nommer par exemple `projet-ia-audio-srt`.
3. Choisir le SDK **Docker**.
4. Visibilité : **Public** (le prof doit pouvoir ouvrir le lien sans compte).
5. Laisser le modèle de départ (« blank ») : on va remplacer les fichiers par les nôtres.

Le Space a sa propre adresse, par exemple :
`https://huggingface.co/spaces/<compte>/projet-ia-audio-srt`

---

## Étape 2 — Mettre les fichiers du projet dans le Space

Le Space est un dépôt Git. On y pousse **seulement** ce qui sert à faire tourner l’application :

| À pousser | Pourquoi |
|---|---|
| `Dockerfile` | Hugging Face construit l’image Docker avec ce fichier |
| `requirements.txt`, `requirements-api.txt` | Les bibliothèques Python |
| `src/` | Le cœur Whisper (P1) |
| `api/` | L’API + la page web (P2) |

**À ne pas pousser :** le dossier `.git` du projet GitHub, `data/` (audios), `outputs/`, et **aucun token** (ni GitHub, ni Hugging Face) dans les fichiers.

Deux façons de faire, au choix :

- **Via le navigateur (simple)** : dans le Space, bouton « Files » → « Add file » → déposer les fichiers ci-dessus, en respectant les dossiers `src/` et `api/`.
- **Via Git (pour les habitués)** : cloner le dépôt du Space, copier les fichiers, `git add`, `git commit`, `git push`.

---

## Étape 3 — Le README du Space (important)

Le `README.md` du Space doit **commencer** par cet en-tête YAML spécial Hugging Face, sinon le Space ne démarrera pas en mode Docker.

✅ **Prêt à copier :** le fichier [`huggingface_README.md`](huggingface_README.md) de ce dossier contient déjà exactement ce qu’il faut (en-tête YAML + présentation). Copiez tout son contenu dans le `README.md` du Space. Pour référence, il ressemble à ceci :

```markdown
---
title: Projet IA - Audio vers sous-titres
emoji: 🎙️
colorFrom: blue
colorTo: violet
sdk: docker
app_port: 7860
---

# 🎙️ Projet IA — Audio vers sous-titres

Envoie un fichier audio ou une vidéo : Whisper le transcrit et génère
les sous-titres au format `.srt`, téléchargeables directement.

- **Modèle `base`** : bon équilibre vitesse / qualité (conseillé)
- **Modèle `tiny`** : très rapide, pour un premier test
- **Langue** : détection automatique, ou choisis le malagasy (`mg`) pour les audios en malagasy

Projet scolaire — transcription automatique avec Whisper (OpenAI).
```

---

## Étape 4 — Laisser Hugging Face construire (10 à 20 minutes la première fois)

1. Dès que les fichiers sont poussés, Hugging Face **construit l’image Docker** tout seul (c’est le `docker build` du Dockerfile : installation de PyTorch CPU, Whisper, puis téléchargement du modèle `base`, ~140 Mo).
2. Suivre la progression dans l’onglet **Logs** du Space. Ne pas s’inquiéter si c’est long la première fois.
3. Quand le statut passe au vert (« Running »), le site est en ligne.

---

## Étape 5 — Tester pour de vrai (le critère du prof)

1. Ouvrir l’URL du Space depuis **un autre appareil** (téléphone, ordinateur d’un camarade) — pas seulement le sien.
2. Envoyer un **petit audio de test** (30 secondes à 1 minute), modèle `tiny` pour un résultat rapide, puis refaire avec `base`.
3. Vérifier : le **texte** s’affiche, le **.srt** se télécharge et s’ouvre dans VLC (Sous-titres → Ajouter un fichier de sous-titres).
4. Vérifier aussi les pages techniques : `/health` doit répondre `{"status": "ok"}`, et `/docs` afficher la documentation de l’API.

---

## Étape 6 — Publier le lien

1. Coller l’URL publique du Space en haut du `README.md` du dépôt GitHub.
2. La noter dans le message au prof, avec les 2 autres livrables :
   capture du pipeline + lien du dépôt (+ l’API).

---

## 🛠️ Petits problèmes fréquents

| Symptôme | Piste |
|---|---|
| Le build bloque ou expire | La première construction télécharge beaucoup (PyTorch + modèle) : relancer une fois, la deuxième sera plus rapide grâce au cache. |
| « Application failed to start » | Vérifier que le port est bien **7860** partout (Dockerfile, YAML du README du Space) et que le `README.md` du Space commence bien par le `---`. |
| Transcription très lente | Normal sur le CPU gratuit de Hugging Face : utiliser un audio court et le modèle `tiny` pour la démo. |
| Erreur 413 / fichier refusé | L’API limite les fichiers à **25 Mo** : compresser ou couper l’audio. |
| Texte en malagasy faux | Choisir la langue `mg` dans le menu (Whisper détecte mal le malagasy tout seul) et essayer le modèle `small`. |
| Page d’accueil mais pas de résultat | Ouvrir les « Logs » du Space : l’erreur de transcription y est détaillée. |

---

## ✅ Checklist P5

- [ ] Compte Hugging Face créé
- [ ] Space créé (SDK Docker, public)
- [ ] Fichiers poussés (`Dockerfile`, `requirements*.txt`, `src/`, `api/`)
- [ ] README du Space avec l’en-tête YAML (port 7860)
- [ ] Build terminé, Space en statut « Running »
- [ ] Test réel depuis un autre appareil : upload → texte + `.srt` téléchargé
- [ ] Lien du Space collé dans le README du dépôt GitHub → **livrable n°3 envoyé au prof**
