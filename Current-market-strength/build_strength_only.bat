@echo off
cd /d "%~dp0"
echo Building Strength dashboards from existing data (no download)...
python strength_build.py
echo.
echo Done. See the "strength_output" folder.
pause
