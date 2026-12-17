@echo off
cd /d "%~dp0"
python -m pip install -r requirements-gui.txt
python gui.py
pause
