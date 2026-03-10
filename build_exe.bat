@echo off
REM Build script for Weighbridge System Executable
echo Building Weighbridge System Executable...
echo.

REM Check if PyInstaller is installed
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    python -m pip install pyinstaller
)

REM Clean previous builds
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__

REM Build the executable
echo Building executable...
pyinstaller --clean --noconfirm build.spec

if errorlevel 1 (
    echo.
    echo Build failed! Check the error messages above.
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build completed successfully!
echo ========================================
echo.
echo Executable location: dist\WeighbridgeSystem.exe
echo.
echo You can now distribute the entire 'dist' folder or just the .exe file.
echo Note: The database and tickets will be created in the same folder as the .exe
echo.
pause

