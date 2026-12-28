@echo off
cd /d "%~dp0"
start "Backend" cmd /k pipenv run python backend.py
start "Frontend" cmd /k pipenv run streamlit run frontend.py