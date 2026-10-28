@echo off
REM Double-clique sur ce fichier pour verifier l'installation (tests + aide).
REM Il se place tout seul dans le dossier du projet : le dossier courant
REM n'a aucune importance.
chcp 65001 >nul
pushd "%~dp0"

echo Dossier du projet : %CD%
echo.

set PY=python
if exist ".venv\Scripts\python.exe" set PY=.venv\Scripts\python.exe
echo Python utilise : %PY%
%PY% --version
echo.

echo === Tests (attendu : Ran 6 tests ... OK) ===
%PY% -m unittest discover -s tests -v
echo.

echo === Aide de la commande de transcription ===
%PY% -m src.transcribe --help
echo.

echo === ffmpeg ===
where ffmpeg >nul 2>&1 && (ffmpeg -version 2>&1 | findstr /b "ffmpeg version") || echo ffmpeg INTROUVABLE - lance : winget install ffmpeg

popd
echo.
pause
