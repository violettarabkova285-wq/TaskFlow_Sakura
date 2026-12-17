@echo off
setlocal
cd /d "%~dp0"
echo ========================================
echo   TaskFlow Sakura - сборка приложения
echo ========================================

python -m pip install --upgrade pip
if errorlevel 1 goto :error
python -m pip install -r requirements-gui.txt pyinstaller
if errorlevel 1 goto :error

where g++ >nul 2>nul
if not errorlevel 1 (
  echo [INFO] Сборка C++17 модуля...
  g++ -shared -O2 -std=c++17 -static-libgcc -static-libstdc++ -o taskflow_priority.new.dll cpp\priority.cpp
  if not errorlevel 1 move /y taskflow_priority.new.dll taskflow_priority.dll >nul
  if errorlevel 1 echo [WARNING] C++ модуль не собран. Существующая DLL (если есть) сохранена.
) else if exist "C:\msys64\ucrt64\bin\g++.exe" (
  echo [INFO] Сборка C++17 модуля через MSYS2...
  "C:\msys64\ucrt64\bin\g++.exe" -shared -O2 -std=c++17 -static-libgcc -static-libstdc++ -o taskflow_priority.new.dll cpp\priority.cpp
  if not errorlevel 1 move /y taskflow_priority.new.dll taskflow_priority.dll >nul
  if errorlevel 1 echo [WARNING] C++ модуль не собран. Существующая DLL (если есть) сохранена.
) else (
  echo [WARNING] GCC не найден. EXE будет собран без C++ ускорителя.
)

python -m PyInstaller --noconfirm --clean TaskFlowSakura.spec
if errorlevel 1 goto :error

echo.
echo [OK] Сборка готова: dist\TaskFlowSakura\TaskFlowSakura.exe
echo Данные пользователя хранятся отдельно в %%APPDATA%%\TaskFlow Sakura
echo Для создания установщика установите Inno Setup и запустите build_release.bat.
pause
exit /b 0

:error
echo.
echo [ERROR] Сборка завершилась с ошибкой.
pause
exit /b 1
