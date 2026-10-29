@echo off
REM Double-clic : transcrit data\mg_voix.m4a en malagasy avec un modele specialise.
REM Usage : transcrire_malagasy.bat [chemin_audio]
chcp 65001 >nul
set "SCRIPT=%~dp0transcrire_malagasy.py"

if not "%~1"=="" (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "& { python '%SCRIPT%' '%~1' }"
) else (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "& { python '%SCRIPT%' }"
)
echo.
pause
