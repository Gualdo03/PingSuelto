@echo off
<<<<<<< HEAD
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
=======
:: Lanzador silencioso — usa pythonw para no mostrar ventana de consola
:: Si el ocultado por ShowWindow en main.py no fuera suficiente,
:: pythonw.exe garantiza que la consola nunca aparezca.
start "" pythonw "%~dp0main.py" %*
>>>>>>> dea7042ecbd12bc4a834de86457ffd46b262f3fe
