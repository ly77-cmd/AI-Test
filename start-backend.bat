@echo off
chcp 65001 >nul
title AI Test Platform - Backend
echo ========================================
echo   Starting Backend Server (FastAPI)
echo   URL: http://localhost:3000
echo   API Docs: http://localhost:3000/docs
echo ========================================
cd /d "%~dp0backend"
python -m uvicorn app.main:app --host 0.0.0.0 --port 3000 --reload
pause
