@echo off
cd /d "%~dp0"
echo Creation du raccourci sur le Bureau...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Creer_raccourci.ps1"
pause
