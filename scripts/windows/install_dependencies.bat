@echo off
cd /d "%~dp0..\.."
echo ================================================================
echo    Installing Core Dependencies for Self-Healing ETL
echo ================================================================
echo.

REM Activate virtual environment first
call etl_venv_310\Scripts\activate.bat

echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [INFO] Installing core data science packages...
pip install numpy==1.24.3 pandas==2.0.3 scikit-learn==1.3.0

echo.
echo [INFO] Installing ML packages...
pip install joblib==1.3.2 matplotlib==3.7.2 seaborn==0.12.2

echo.
echo [INFO] Installing web framework...
pip install fastapi==0.103.1 uvicorn==0.23.2 pydantic==2.3.0

echo.
echo [INFO] Installing dashboard packages...
pip install streamlit==1.26.0 plotly==5.16.1

echo.
echo [INFO] Installing utility packages...
pip install tqdm==4.66.1 python-dotenv==1.0.0 pyyaml==6.0.1

echo.
echo [INFO] Installing ML experiment tracking...
pip install mlflow==2.6.0

echo.
echo ================================================================
echo    Installation Complete!
echo ================================================================
echo.
echo Next steps:
echo   1. Run demo: python scripts\demo_windows.py
echo   2. Start pipeline: python scripts\start_pipeline.py
echo.
pause