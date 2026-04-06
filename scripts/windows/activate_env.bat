@echo off
cd /d "%~dp0..\.."
echo ================================================================
echo    Self-Healing ETL Pipeline - Environment Activation
echo ================================================================
echo.

REM Activate virtual environment
call etl_venv_310\Scripts\activate.bat

echo [OK] Virtual environment activated
echo.
echo Python version:
python --version
echo.
echo [INFO] You are now in the virtual environment.
echo [INFO] To install dependencies, run: pip install -r requirements.txt
echo [INFO] To run demo: python scripts\demo_windows.py
echo [INFO] To deactivate: deactivate
echo.
cmd /k