@echo off
cd /d "%~dp0"
title Candidia - Candidatures Spontanees
echo ============================================
echo    Candidia - demarrage en cours...
echo ============================================
echo.
echo L app va s ouvrir dans ton navigateur.
echo Laisse cette fenetre OUVERTE pendant l utilisation.
echo Pour arreter l app : ferme cette fenetre.
echo.
python -m streamlit run app.py
if errorlevel 1 py -m streamlit run app.py
pause
