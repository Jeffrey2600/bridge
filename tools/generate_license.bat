@echo off
REM License Generator Batch File for Windows
REM This file makes it easy to run the license generator tool

echo ============================================
echo Weighbridge System - License Generator
echo ============================================
echo.

cd /d "%~dp0.."
python tools\license_generator.py

pause
