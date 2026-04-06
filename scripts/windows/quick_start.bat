@echo off
cd /d "%~dp0..\.."
echo ================================================================
echo      SELF-HEALING ETL PIPELINE - QUICK START
echo ================================================================
echo.
echo This script will:
echo   1. Activate the virtual environment
echo   2. Install core dependencies
echo   3. Run the demo
echo.
echo Press Ctrl+C to cancel or
pause

echo.
echo [STEP 1] Activating virtual environment...
call etl_venv_310\Scripts\activate.bat

echo.
echo [STEP 2] Installing core dependencies...
echo [INFO] This may take a few minutes...
python -m pip install --upgrade pip --quiet
pip install numpy pandas scikit-learn matplotlib --quiet
pip install fastapi uvicorn streamlit plotly --quiet
pip install mlflow python-dotenv pyyaml tqdm --quiet

echo.
echo [STEP 3] Running demo...
echo ----------------------------------------------------------------
python scripts\demo_windows.py

echo.
echo ================================================================
echo      QUICK START COMPLETE!
echo ================================================================
echo.
echo What's next?
echo   - Start the pipeline: python scripts\start_pipeline.py --mode pipeline
echo   - Launch dashboard: python scripts\start_pipeline.py --mode dashboard
echo   - View documentation: python -m mkdocs serve (if mkdocs installed)
echo   - Check logs: dir logs\
echo.
pause