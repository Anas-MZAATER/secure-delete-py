@echo off
setlocal

cd /d "%~dp0"

echo ========================================
echo          SecureDelete
echo ========================================
echo.

python --version >nul 2>&1

if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [INFO] First launch detected.
    echo [INFO] Creating virtual environment...

    python -m venv .venv

    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )

    echo [INFO] Installing dependencies...

    ".venv\Scripts\python.exe" -m pip install -r requirements-dev.txt

    if errorlevel 1 (
        echo [ERROR] Dependency installation failed.
        pause
        exit /b 1
    )

    echo.
    echo [OK] Initial setup completed.
    echo.
)

echo [INFO] Starting SecureDelete...
echo.

".venv\Scripts\python.exe" secure_delete.py

pause