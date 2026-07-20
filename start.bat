@echo off
REM ===============================================
REM  A+ Core 2 Quiz Bot launcher
REM  Double-click to start. Leave this window open
REM  and the PC awake for scheduled posts to fire.
REM ===============================================
cd /d "%~dp0"
title A+ Core 2 Quiz Bot
python bot.py
echo.
echo Bot stopped. Press any key to close this window.
pause >nul
