@echo off
title 停止服务

echo 正在停止所有服务...

:: 停止后端（先杀监听 8000 的进程）
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000.*LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)

:: 停止前端
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8080.*LISTENING"') do (
    taskkill /F /PID %%a >nul 2>&1
)

:: 补杀 uvicorn --reload 残留 worker（命令行含 spawn_main 的孤儿 python 进程）
:: 说明：wmic 在 cmd 嵌套引号下组合条件会失效，改用 PowerShell 定位
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and $_.CommandLine -like '*spawn_main*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"

:: 等待端口释放
timeout /t 2 /nobreak >nul

echo   后端服务已停止
echo   前端服务已停止

echo.
echo 所有服务已停止！
timeout /t 3 /nobreak >nul
