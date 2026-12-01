@echo off
cd /d "%~dp0"

set PYTHONDONTWRITEBYTECODE=1

where pythonw >nul 2>&1
if %errorlevel% equ 0 (
    start "" pythonw -B "%~dp0main.py" %*
    exit /b 0
)

where python >nul 2>&1
if %errorlevel% equ 0 (
    start "" python -B "%~dp0main.py" %*
    exit /b 0
)

where py >nul 2>&1
if %errorlevel% equ 0 (
    start "" py -3 -B "%~dp0main.py" %*
    exit /b 0
)

echo [ERROR] No se encontro Python en el sistema.
pause
exit /b 1
