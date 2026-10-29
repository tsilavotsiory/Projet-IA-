@echo off
REM Transcrire les PAROLES d'une chanson (separation voix + Whisper).
REM
REM 2 facons :
REM   1) double-clic : il liste les audios de data\ et demande lequel
REM   2) glisser-deposer un fichier audio SUR ce fichier
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0paroles.ps1" -Audio "%~1"
echo.
pause
