@echo off
chcp 65001 >nul
title AI Test Platform - Frontend
echo ========================================
echo   Starting Frontend Server (Vite)
echo   URL: http://localhost:5173
echo ========================================
cd /d "%~dp0frontend"
npm run dev
pause
