@echo off
title VKAT - Verifiable Keyboard-Accessibility Testing
cd /d "%~dp0"
echo ========================================================
echo  Launching VKAT Software Dashboard...
echo ========================================================
call .venv\Scripts\activate.bat
python -m vkat.cli ui
pause
