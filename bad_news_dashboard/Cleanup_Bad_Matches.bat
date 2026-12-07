@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   Cleanup: fix wrongly-matched companies
echo ============================================
echo.
echo IMPORTANT: close the dashboard server window first (if it's open),
echo then come back and press any key to continue.
pause

where python >nul 2>nul
if %errorlevel% neq 0 (
    where py >nul 2>nul
    if %errorlevel% neq 0 (
        echo Could not find Python on this computer.
        pause
        exit /b 1
    )
    set PYCMD=py
) else (
    set PYCMD=python
)

%PYCMD% cleanup_bad_matches.py
if %errorlevel% neq 0 (
    echo.
    echo Cleanup did not finish - see the error above.
) else (
    echo.
    echo Done. You can now re-run Start_Dashboard.bat.
)
echo.
pause
