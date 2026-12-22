@echo off
setlocal
cd /d "%~dp0"
echo === AI Invoice Reader - build .exe ===
echo.

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (where python >nul 2>nul && set "PY=python")
if not defined PY (
  echo Python is not installed. Install Python 3.11 or 3.12 from https://www.python.org/downloads/
  pause
  exit /b 1
)

rem A clean virtual environment keeps unrelated packages out of the .exe
if not exist .venv-build (
  echo Creating build environment...
  %PY% -m venv .venv-build || goto :fail
)
set "VPY=.venv-build\Scripts\python.exe"
"%VPY%" -m pip install --upgrade pip >nul
"%VPY%" -m pip install -r requirements.txt pyinstaller || goto :fail

echo.
echo Building...
"%VPY%" -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "AI Invoice Reader" ^
  --icon assets\app.ico ^
  --collect-data customtkinter ^
  --hidden-import keyring.backends.Windows ^
  app.pyw || goto :fail

rem Optional: build the installer too, if Inno Setup 6 is installed (https://jrsoftware.org/isinfo.php)
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
for /f "delims=" %%v in ('%VPY% -c "import invoice_reader; print(invoice_reader.__version__)"') do set "APPVER=%%v"
if exist "%ISCC%" (
  echo.
  echo Building installer...
  "%ISCC%" /Q /DAppVersion=%APPVER% installer.iss || goto :fail
) else (
  echo.
  echo Inno Setup not found: skipping the installer. The .exe is ready.
)

echo.
echo Creating desktop shortcut...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'AI Invoice Reader.lnk')); $s.TargetPath='%~dp0dist\AI Invoice Reader.exe'; $s.WorkingDirectory='%~dp0dist'; $s.Save()"

echo.
echo Done: dist\AI Invoice Reader.exe
echo Data and settings are kept in Documents\AI Invoice Reader
echo (or next to the .exe, if a data folder or a file named "portable" is there).
explorer dist
pause
exit /b 0

:fail
echo.
echo Build failed. See the messages above.
pause
exit /b 1
