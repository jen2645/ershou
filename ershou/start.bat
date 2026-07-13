@echo off
echo ========================================
echo    Second-hand Platform - Launcher
echo ========================================
echo.

echo [1/4] Checking Python environment...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.8+
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python environment OK (v%PYTHON_VERSION%)

echo.
echo [2/4] Checking MySQL service...
sc query MySQL >nul 2>&1
if errorlevel 1 (
    sc query MySQL80 >nul 2>&1
    if errorlevel 1 (
        echo [WARN] MySQL service not detected
        echo Please ensure MySQL is installed and running
    ) else (
        echo [OK] MySQL service OK
    )
) else (
    echo [OK] MySQL service OK
)

echo.
echo [3/4] Installing dependencies...
python -m pip install pymysql flask -q
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed

echo.
echo [4/4] Starting web application...
echo.
echo ========================================
echo    Server started!
echo    URL: http://127.0.0.1:5000
echo ========================================
echo.
echo Test accounts:
echo   Username: zhangsan  Password: 123456
echo   Username: lisi       Password: 123456
echo   Username: admin      Password: 123456 (Admin)
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

python app_web.py

pause