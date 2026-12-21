@echo off
setlocal
cd /d "%~dp0"
echo === AI Invoice Reader - installation ===
echo.

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (where python >nul 2>nul && set "PY=python")
if not defined PY (
  echo Python is not installed. Install Python 3.11 or 3.12 from https://www.python.org/downloads/
  echo and tick "Add python.exe to PATH", then run install.bat again.
  pause
  exit /b 1
)

%PY% --version
echo.
echo Installing packages...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo Package installation failed. See the messages above.
  pause
  exit /b 1
)

for /f "delims=" %%i in ('%PY% -c "import sys,os;print(os.path.join(os.path.dirname(sys.executable),'pythonw.exe'))"') do set "PYW=%%i"

echo.
echo Creating desktop shortcut...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'AI Invoice Reader.lnk')); $s.TargetPath='%PYW%'; $s.Arguments='\"%~dp0app.pyw\"'; $s.WorkingDirectory='%~dp0'; $s.Save()"

echo.
echo Done. Start the app with the "AI Invoice Reader" shortcut on the desktop (or double-click app.pyw).
pause
