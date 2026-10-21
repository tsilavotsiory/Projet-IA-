@echo off
REM Transcrit un audio en .srt, sans se soucier du dossier courant.
REM
REM 3 facons de l'utiliser :
REM   1) glisse-depose ton fichier audio SUR ce fichier transcrire.bat
REM   2) double-clic : il liste les audios de data\ et demande le nom
REM   3) en terminal : transcrire.bat data\test.mp3
chcp 65001 >nul
pushd "%~dp0"

set PY=python
if exist ".venv\Scripts\python.exe" set PY=.venv\Scripts\python.exe

if not "%~1"=="" set "FICHIER=%~1"
if not "%~1"=="" goto run

echo Audios presents dans data\ :
dir /b data 2>nul
echo.
set "FICHIER="
set /p FICHIER=Nom du fichier (ex: data\test.mp3) :
if "%FICHIER%"=="" goto fin

:run
echo.
echo Transcription de "%FICHIER%" avec le modele tiny (rapide)...
echo (Le 1er lancement telecharge le modele : c'est normal.)
echo.
%PY% -m src.transcribe "%FICHIER%" --model tiny --language fr
echo.
echo Resultat dans le dossier outputs\ (fichier .srt).

:fin
popd
echo.
pause
exit /b 0
