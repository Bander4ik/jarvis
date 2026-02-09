@echo off
title Jarvis AI Agent
echo Starting Jarvis AI Agent...

:: Check if .env exists
if not exist .env (
    echo [WARNING] .env file not found! 
    echo Please copy .env.example to .env and add your API keys.
    pause
    exit /b
)

:: Run the agent
python main.py

:: Pause if execution fails or ends
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Agent stopped with error code %ERRORLEVEL%
    pause
) else (
    echo.
    echo [INFO] Agent session finished.
    pause
)
