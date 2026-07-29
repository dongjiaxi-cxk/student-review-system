@echo off
chcp 65001 >nul 2>&1
title 停止服务

echo 正在停止所有服务...

:: 停止后端
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000.*LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)
echo   后端服务已停止

:: 停止前端
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8080.*LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)
echo   前端服务已停止

echo.
echo 所有服务已停止！
timeout /t 3 /nobreak >nul
