---
title: Projet IA - Audio vers sous-titres
emoji: 🎙️
colorFrom: blue
colorTo: violet
sdk: docker
app_port: 7860
---

# 🎙️ Projet IA — Audio vers sous-titres

Envoie un fichier audio ou une vidéo : elle est transcrite automatiquement
(texte) et transformée en **sous-titres au format `.srt`**, téléchargeables
directement — par exemple pour les ouvrir avec VLC ou les publier sur une vidéo.

## Comment l’utiliser

1. **Choisis ton fichier** : glisse-dépose ton audio, ou clique pour le sélectionner.
   Formats acceptés : mp3, wav, m4a, ogg, flac, mp4… (25 Mo maximum).
2. **Choisis le modèle Whisper** :
   - `tiny` — rapide, pour un premier test
   - `base` — **recommandé**, bon équilibre vitesse / qualité
   - `small` / `medium` — plus précis, mais plus lents
   - `turbo` — précis et rapide
3. **Choisis la langue** si tu la connais (français, malagasy, anglais…).
   Sinon, laisse la détection automatique.
   💡 Pour le **malagasy**, choisis explicitement « Malagasy » : Whisper le détecte mal tout seul.
4. Clique sur **« Lancer la transcription »**, puis lis le résultat,
   copie le texte ou télécharge le fichier `.srt`.

## Bon à savoir

- ⏳ Le premier appel peut prendre du temps : le modèle se charge au démarrage.
- 📱 Le site fonctionne aussi sur téléphone — parfait pour tester depuis un autre appareil.
- 🗑️ Les fichiers envoyés sont traités temporairement, le temps de la transcription, puis supprimés.
- Pour les développeurs : la documentation technique de l’API est sur la page `/docs`.

---

*Projet scolaire — transcription audio automatique avec le modèle Whisper (OpenAI).*
