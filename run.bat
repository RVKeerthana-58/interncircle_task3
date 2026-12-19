@echo off
setlocal
cd /d "%~dp0"
title Personal Expense Tracker
chcp 65001 >nul 2>&1
set PYTHONUTF8=1

REM ==========================================================
REM  run.bat - One-click launcher for Windows 10 / 11
REM  1. Checks Python   2. Creates venv   3. Activates venv
REM  4. Installs dependencies   5. Launches main.py
REM ==========================================================

REM --- 1. Check that Python is installed ---
set "PYTHON_CMD="
python --version >nul 2>&1
if not errorlevel 1 set "PYTHON_CMD=python"
if not defined PYTHON_CMD (
    py --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=py"
)
if not defined PYTHON_CMD goto :no_python

REM --- Check that the version is 3.10 or newer ---
%PYTHON_CMD% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if errorlevel 1 goto :old_python

REM --- 2. Create the virtual environment if it does not exist ---
if exist "venv\Scripts\activate.bat" goto :activate
echo Creating virtual environment, please wait...
%PYTHON_CMD% -m venv venv
if errorlevel 1 goto :venv_failed

REM --- 3. Activate the virtual environment ---
:activate
call "venv\Scripts\activate.bat"
if errorlevel 1 goto :activate_failed

REM --- 4. Install dependencies (only if requirements.txt lists any) ---
findstr /R "^[A-Za-z]" requirements.txt >nul 2>&1
if errorlevel 1 goto :run_app
echo Installing dependencies...
python -m pip install -r requirements.txt --quiet --disable-pip-version-check
if errorlevel 1 goto :pip_failed

REM --- 5. Launch the application ---
:run_app
python main.py
if errorlevel 1 goto :app_failed
echo.
pause
exit /b 0

:no_python
echo.
echo [ERROR] Python was not found on this computer.
echo   1. Download Python 3.10 or newer from https://www.python.org/downloads/
echo   2. During installation, tick "Add Python to PATH".
echo   3. Close this window and run run.bat again.
goto :fail

:old_python
echo.
echo [ERROR] Your Python version is too old. Python 3.10 or newer is required.
echo Download the latest version from https://www.python.org/downloads/
goto :fail

:venv_failed
echo.
echo [ERROR] Could not create the virtual environment.
echo Make sure the ZIP file was fully extracted and the folder is not read-only.
goto :fail

:activate_failed
echo.
echo [ERROR] Could not activate the virtual environment.
echo Delete the "venv" folder and run run.bat again.
goto :fail

:pip_failed
echo.
echo [ERROR] Installing dependencies failed. Check your internet connection.
goto :fail

:app_failed
echo.
echo [ERROR] The program stopped with an error. Please read the message above.
goto :fail

:fail
echo.
pause
exit /b 1
