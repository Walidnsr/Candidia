#!/usr/bin/env bash
# Lanceur Candidia pour macOS / Linux
cd "$(dirname "$0")" || exit 1
echo "============================================"
echo "   Candidia - démarrage en cours..."
echo "============================================"
echo
echo "L'app va s'ouvrir dans ton navigateur (http://localhost:8501)."
echo "Laisse ce terminal ouvert pendant l'utilisation (Ctrl+C pour arrêter)."
echo
python3 -m streamlit run app.py --server.port 8501
