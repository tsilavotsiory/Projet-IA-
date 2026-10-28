@echo off
REM Double-clique pour transcrire tous les audios de data\ et comparer les langues.
REM Nomme tes fichiers avec le code langue : mg_test.mp3, fr_test.mp3, en_test.mp3...
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tester_langues.ps1" %*
echo.
pause
