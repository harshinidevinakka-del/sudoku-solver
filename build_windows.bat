@echo off
setlocal

where pyinstaller >nul 2>nul
if errorlevel 1 (
    echo PyInstaller is not installed.
    echo Install it with: python -m pip install pyinstaller
    exit /b 1
)

if not exist assets mkdir assets
powershell -ExecutionPolicy Bypass -File scripts\make_icon.ps1
if errorlevel 1 (
    echo Failed to generate app icon.
    exit /b 1
)

pyinstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --windowed ^
  --name SudokuSolver ^
  --icon assets\app_icon.ico ^
  --version-file assets\app_version_info.txt ^
  sudoku_solver.py

if errorlevel 1 (
    echo Build failed.
    exit /b 1
)

echo Build complete. Executable is in dist\SudokuSolver.exe
endlocal
