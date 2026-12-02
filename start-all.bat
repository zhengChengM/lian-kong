@echo off
chcp 65001 >nul
setlocal

rem Chain Trace - start all three apps. Args are passed to start-all.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-all.ps1" %*
set EXITCODE=%ERRORLEVEL%

echo.
if not "%EXITCODE%"=="0" (
    echo Startup finished with errors, exit code: %EXITCODE%
)
pause
exit /b %EXITCODE%
