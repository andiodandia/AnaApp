@echo off
echo Searching for processes on port 8000...
echo.

netstat -ano | findstr ":8000" > temp_port_check.txt

if %ERRORLEVEL% NEQ 0 (
    echo No processes found on port 8000. Port is free!
    del temp_port_check.txt 2>nul
    pause
    exit /b 0
)

echo Found processes on port 8000:
type temp_port_check.txt
echo.

for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000"') do (
    echo Killing PID %%a...
    taskkill /PID %%a /F 2>nul
)

echo.
echo Verifying port 8000 is now free...
timeout /t 2 /nobreak >nul

netstat -ano | findstr ":8000" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo Warning: Some processes may still be running on port 8000
    netstat -ano | findstr ":8000"
) else (
    echo Port 8000 is now completely free!
)

del temp_port_check.txt 2>nul
echo.
pause
