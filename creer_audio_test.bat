@echo off
REM Double-clique pour creer data\test.mp3 avec la voix de Windows.
REM Aucun micro, aucun telechargement : l'audio de test est fabrique sur place.
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0creer_audio_test.ps1"
echo.
pause
