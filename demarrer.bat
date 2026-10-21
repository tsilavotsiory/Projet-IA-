@echo off
REM Double-clique sur ce fichier : il installe et verifie tout, quel que soit
REM le dossier depuis lequel il est lance (il se replace tout seul).
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0demarrer.ps1"
echo.
pause
