@echo off
cd /d "%~dp0..\.."
echo ================================================================
echo    SELF-HEALING ETL DASHBOARD
echo ================================================================
echo.
echo The dashboard is running at: http://127.0.0.1:8051/
echo.
echo Opening in your default browser...
start http://127.0.0.1:8051/
echo.
echo Dashboard Features:
echo   - Live system status monitoring
echo   - Trust score visualization
echo   - Experiment tracking
echo   - Real-time notifications
echo   - Auto-refresh every 10 seconds
echo.
echo Press Ctrl+C in the terminal to stop the dashboard.
pause