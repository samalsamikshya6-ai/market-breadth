@echo off
REM ============================================================
REM  Liquidity Map - local build
REM  Double-click this file. It fetches the latest NSE session,
REM  rebuilds the dashboard and opens it in your browser.
REM ============================================================
setlocal
cd /d "%~dp0"

set PY=
for %%C in (py python python3) do (
  if not defined PY (
    %%C --version >nul 2>&1 && set PY=%%C
  )
)

if not defined PY (
  echo.
  echo  Python was not found on this PC.
  echo  Install it from https://www.python.org/downloads/
  echo  and tick "Add python.exe to PATH" during setup, then run this again.
  echo.
  pause
  exit /b 1
)

echo Using %PY%
echo.
%PY% build_liquidity.py %*
set RC=%ERRORLEVEL%

echo.
if %RC% NEQ 0 (
  echo  Build failed ^(exit code %RC%^). The message above says why.
) else (
  echo  Done. The page is in the "output" folder.
)
echo.
pause
