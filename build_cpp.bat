@echo off
setlocal
where g++ >nul 2>nul
if errorlevel 1 (
  if exist "C:\msys64\ucrt64\bin\g++.exe" (
    set "PATH=C:\msys64\ucrt64\bin;%PATH%"
  ) else (
    echo [ERROR] g++ not found. Install MSYS2 UCRT64 GCC or add it to PATH.
    pause
    exit /b 1
  )
)
g++ -shared -O2 -std=c++17 -o taskflow_priority.dll cpp\priority.cpp
if errorlevel 1 (echo [ERROR] C++ module build failed.& pause & exit /b 1)
echo [OK] taskflow_priority.dll created.
pause
