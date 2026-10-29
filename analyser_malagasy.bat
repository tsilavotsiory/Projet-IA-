@echo off
REM Double-clic : analyse complete d'une chanson malagasy (extrait + voix + mg/fr).
REM Par defaut : data\test.mp3, extrait choisi automatiquement.
REM Autre passage : analyser_malagasy.bat data\test.mp3 120 45
chcp 65001 >nul
set "SCRIPT=%~dp0analyser_malagasy.ps1"

if "%~1"=="" goto seul
if "%~2"=="" goto avecaudio
if "%~3"=="" goto avecdebut
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -Audio "%~1" -Debut %~2 -Duree %~3
goto fin

:avecdebut
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -Audio "%~1" -Debut %~2
goto fin

:avecaudio
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -Audio "%~1"
goto fin

:seul
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%"

:fin
echo.
pause
