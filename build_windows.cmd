@echo off
setlocal
cd /d %~dp0

py -3 -m venv .venv || python -m venv .venv
call ".venv\Scripts\activate.bat"

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

if exist build rd /s /q build
if exist dist rd /s /q dist
if exist BrowserSearchAutomator.exe del /f /q BrowserSearchAutomator.exe

python -m PyInstaller --noconfirm --clean --onefile --name BrowserSearchAutomator --windowed main.py

if exist "dist\BrowserSearchAutomator.exe" copy /Y "dist\BrowserSearchAutomator.exe" ".\BrowserSearchAutomator.exe"

echo.
echo Готово. Нажми любую клавишу для выхода...
pause >nul
endlocal
