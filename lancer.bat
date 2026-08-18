@echo off
cd /d "%~dp0"
echo Lancement du generateur de factures...
python -m streamlit run app.py
pause
