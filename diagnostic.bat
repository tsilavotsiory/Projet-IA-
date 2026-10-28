@echo off
REM Double-clique sur ce fichier : il cree diagnostic.txt avec toutes les infos
REM utiles (dossier, python, paquets, ffmpeg, tests). Envoie ensuite son contenu.
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0diagnostic.ps1"
echo.
pause
