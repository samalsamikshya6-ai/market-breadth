@echo off
cd /d "%~dp0"
echo ============================================
echo   STRENGTH FINDER  -  refresh data + rebuild
echo ============================================
echo.
echo [1/2] Downloading latest NSE data (this can take a few minutes)...
python market_breadth.py --no-open
if errorlevel 1 (
  echo.
  echo WARNING: data refresh had a problem. Building from existing data...
)
echo.
echo [2/2] Building the three Strength dashboards...
python strength_build.py
if errorlevel 1 (
  echo.
  echo ERROR: build failed. Make sure Python is installed and you are in the NSE folder.
)
echo.
echo Done. Your dashboards are in the "strength_output" folder and should open in your browser.
pause
