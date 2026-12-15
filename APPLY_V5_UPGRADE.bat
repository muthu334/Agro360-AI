@echo off
cd /d "%~dp0"
set "PYTHON=%USERPROFILE%\Downloads\Agro360_AI_Source\Agro360-AI\.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
 echo Existing Agro360 Python environment not found.
 pause
 exit /b 1
)
"%PYTHON%" "%~dp0apply_upgrade.py"
pause
