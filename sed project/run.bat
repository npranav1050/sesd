@echo off
title FinTrack Pro - Personal Expense Tracker
echo ===================================================
echo   FinTrack Pro - Personal Expense ^& Budget Tracker
echo ===================================================
echo.
echo Application URL: http://127.0.0.1:5000
echo Demo Login:      alex_cs / Demo@123
echo.
echo Opening browser...
start http://127.0.0.1:5000
echo Starting Flask application...
python app.py
pause
