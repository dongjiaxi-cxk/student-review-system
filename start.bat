@echo off
title 学生期末复习做题系统 - 启动脚本

:: 获取脚本所在目录（支持任意路径）
set "PROJECT_DIR=%~dp0"

echo ============================================
echo   学生期末复习做题系统 - 一键启动
echo ============================================
echo.

:: 0. 检查 Python 环境（优先使用 Anaconda 的 python，避免 PATH 中旧版 Python 干扰）
echo [0/4] 检查 Python 环境...
set "PYTHON="
if exist "D:\anaconda\python.exe" set "PYTHON=D:\anaconda\python.exe"
if not defined PYTHON (
    if exist "%LOCALAPPDATA%\anaconda3\python.exe" set "PYTHON=%LOCALAPPDATA%\anaconda3\python.exe"
)
if not defined PYTHON (
    where python >nul 2>&1
    if %errorlevel% equ 0 set "PYTHON=python"
)
if not defined PYTHON (
    echo       [错误] 未找到 Python！
    echo       请安装 Python 3.8+ 并确保已添加到系统 PATH
    echo       下载地址：https://www.python.org/downloads/
    pause
    exit /b 1
)
echo       Python: %PYTHON%
%PYTHON% -c "import pydantic, fastapi; print('       ver: pydantic', pydantic.VERSION, 'fastapi', fastapi.__version__)" 2>nul || echo       [提示] 未能确认 pydantic/fastapi，将在后续步骤处理

:: 1. 检查 MySQL 服务
echo [1/4] 检查 MySQL 服务...
sc query MySQL80 2>nul | findstr "RUNNING" >nul 2>&1
if %errorlevel% neq 0 (
    echo       MySQL 未运行，正在启动...
    powershell -Command "Start-Process powershell -Verb RunAs -ArgumentList '-Command', 'net start MySQL80; Start-Sleep 2'" -Wait 2>nul
    timeout /t 3 /nobreak >nul
    sc query MySQL80 2>nul | findstr "RUNNING" >nul 2>&1
    if %errorlevel% neq 0 (
        echo       [错误] MySQL 启动失败！请手动启动 MySQL80 服务。
        echo       方法：以管理员身份运行 CMD，输入 net start MySQL80
        pause
        exit /b 1
    )
)
echo       MySQL 服务正常运行 [OK]

:: 2. 检查端口 8000 是否被占用
echo [2/4] 检查后端端口 8000...
netstat -ano | findstr ":8000.*LISTENING" >nul 2>&1
if %errorlevel% equ 0 (
    echo       端口 8000 已被占用，正在清理旧进程...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000.*LISTENING"') do (
        taskkill /F /PID %%a >nul 2>&1
    )
    timeout /t 2 /nobreak >nul
)
echo       端口 8000 可用 [OK]

:: 3. 检查 .env 配置文件
echo [3/4] 检查数据库配置...
if not exist "%PROJECT_DIR%student-review-server\.env" (
    if exist "%PROJECT_DIR%student-review-server\.env.example" (
        echo       未找到 .env 文件，正在从 .env.example 创建...
        copy "%PROJECT_DIR%student-review-server\.env.example" "%PROJECT_DIR%student-review-server\.env" >nul 2>&1
        echo       [提示] 已创建 .env 文件，请编辑并填入你的 MySQL 密码！
        echo       文件位置：%PROJECT_DIR%student-review-server\.env
        pause
        exit /b 1
    )
)
echo       数据库配置已就绪 [OK]

:: 4. 安装后端依赖（首次运行时）
echo [4/4] 检查后端依赖...
%PYTHON% -c "import fastapi; from pydantic import BaseModel; assert hasattr(BaseModel, 'model_validate'), '需 pydantic v2'" >nul 2>&1
if %errorlevel% neq 0 (
    echo       首次运行，正在安装后端依赖...
    cd /d "%PROJECT_DIR%student-review-server"
    %PYTHON% -m pip install -r requirements.txt -q
    cd /d "%PROJECT_DIR%"
    echo       后端依赖安装完成 [OK]
) else (
    echo       后端依赖已就绪 [OK]
)

:: 5. 安装前端依赖（首次运行时）
echo [5/5] 检查前端依赖...
if not exist "%PROJECT_DIR%student-review-web\node_modules" (
    echo       首次运行，正在安装前端依赖...
    cd /d "%PROJECT_DIR%student-review-web"
    call npm install
    cd /d "%PROJECT_DIR%"
    echo       前端依赖安装完成 [OK]
) else (
    echo       前端依赖已就绪 [OK]
)

:: 6. 启动后端
echo.
echo --- 正在启动服务 ---
start "后端服务" cmd /k "cd /d "%PROJECT_DIR%student-review-server" && echo 后端启动中... && %PYTHON% -m uvicorn app.main:app --reload --port 8000"

:: 等待后端启动完成
echo       等待后端启动...
set /a retry=0
:wait_backend
timeout /t 2 /nobreak >nul
curl -s -o nul http://127.0.0.1:8000/ 2>nul
if %errorlevel% equ 0 (
    echo       后端服务启动成功 [OK]
    goto backend_ok
)
set /a retry+=1
if %retry% lss 10 goto wait_backend
echo       [警告] 后端启动超时，请检查后端窗口是否有错误
:backend_ok

:: 7. 启动前端
start "前端服务" cmd /k "cd /d "%PROJECT_DIR%student-review-web" && echo 前端启动中... && npm run serve"

:: 等待前端启动完成
echo       等待前端启动...
set /a retry=0
:wait_frontend
timeout /t 3 /nobreak >nul
curl -s -o nul http://127.0.0.1:8080/ 2>nul
if %errorlevel% equ 0 (
    echo       前端服务启动成功 [OK]
    goto frontend_ok
)
set /a retry+=1
if %retry% lss 15 goto wait_frontend
echo       [警告] 前端启动超时，请检查前端窗口是否有错误
:frontend_ok

echo.
echo ============================================
echo   所有服务启动完成！
echo ============================================
echo.
echo   前端地址：http://localhost:8080
echo   后端地址：http://localhost:8000
echo   API文档： http://localhost:8000/docs
echo.
echo   测试账号：
echo     管理员：admin / admin123
echo     学  生：student / 123456
echo.
echo   按任意键打开浏览器...
pause >nul
start http://localhost:8080

echo.
echo   提示：关闭此窗口不会停止服务
echo   要停止服务，请关闭"后端服务"和"前端服务"两个黑色窗口
echo   或运行 stop.bat
echo.
pause
