@echo off
echo ========================================
echo    Second-hand Platform - DB Init
echo ========================================
echo.

set /p MYSQL_PASSWORD=Enter MySQL root password: 

echo.
echo [1/3] Creating database...
mysql -u root -p%MYSQL_PASSWORD% -e "CREATE DATABASE IF NOT EXISTS ershou_platform DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" 2>nul
if errorlevel 1 (
    echo [ERROR] Failed to create database
    pause
    exit /b 1
)
echo [OK] Database created

echo.
echo [2/3] Creating tables...
mysql -u root -p%MYSQL_PASSWORD% ershou_platform < ershou_platform.sql 2>nul
if errorlevel 1 (
    echo [ERROR] Failed to create tables
    pause
    exit /b 1
)
echo [OK] Tables created

echo.
echo [3/3] Importing sample data...
mysql -u root -p%MYSQL_PASSWORD% ershou_platform < insert_sample_data.sql 2>nul
if errorlevel 1 (
    echo [ERROR] Failed to import data
    pause
    exit /b 1
)
echo [OK] Data imported

echo.
echo ========================================
echo    Database initialized successfully!
echo ========================================
echo.
echo Run start.bat to launch the application
echo.
pause