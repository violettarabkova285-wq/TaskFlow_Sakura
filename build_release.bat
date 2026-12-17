@echo off
setlocal
cd /d "%~dp0"
call build_exe.bat
if errorlevel 1 exit /b 1

where ISCC.exe >nul 2>nul
if errorlevel 1 (
  if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
  ) else if exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
    set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
  ) else (
    echo [INFO] EXE готов. Для установщика установите Inno Setup 6 и повторите build_release.bat.
    pause
    exit /b 0
  )
) else (
  set "ISCC=ISCC.exe"
)
if not exist release mkdir release
"%ISCC%" installer\TaskFlowSakura.iss
if errorlevel 1 exit /b 1
echo [OK] Установщик находится в папке release.
pause
