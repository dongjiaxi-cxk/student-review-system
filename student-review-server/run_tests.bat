@echo off
title 接口自动化测试 - 学生期末复习做题系统

:: 获取脚本所在目录
set "PROJECT_DIR=%~dp0"

echo ============================================
echo   学生期末复习做题系统 - 接口自动化测试
echo ============================================
echo.

:: 1. 检查 Python 环境（优先使用 Anaconda，避免 PATH 中旧版 Python 干扰）
echo [1/3] 检查 Python 环境...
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
    pause
    exit /b 1
)
echo       Python: %PYTHON%
echo.

:: 2. 安装测试依赖
echo [2/3] 检查测试依赖...
%PYTHON% -c "import pytest" >nul 2>&1
if %errorlevel% neq 0 (
    echo       正在安装 pytest...
    %PYTHON% -m pip install pytest -q
)
%PYTHON% -c "import requests" >nul 2>&1
if %errorlevel% neq 0 (
    echo       正在安装 requests...
    %PYTHON% -m pip install requests -q
)
echo       测试依赖已就绪 [OK]
echo.

:: 3. 检查后端服务是否运行
echo [3/3] 检查后端服务...
curl -s -o nul http://127.0.0.1:8000/ 2>nul
if %errorlevel% neq 0 (
    echo       [警告] 后端服务未运行（http://localhost:8000）
    echo       请先启动后端服务：
    echo         方法1：双击 start.bat 一键启动
    echo         方法2：cd student-review-server ^&^& python -m uvicorn app.main:app --reload --port 8000
    echo.
    pause
    exit /b 1
)
echo       后端服务正常运行 [OK]
echo.

:: 4. 运行测试
echo ============================================
echo   开始运行接口自动化测试...
echo ============================================
echo.

cd /d "%PROJECT_DIR%"
%PYTHON% -m pytest tests/ -v --tb=short -q --no-header 2>&1

echo.
echo ============================================
echo   测试执行完成！
echo ============================================
echo.
echo   提示：
echo     - 运行指定模块：pytest tests/test_01_auth.py -v
echo     - 运行指定用例：pytest tests/test_01_auth.py::TestLogin::test_login_admin_success -v
echo     - 只显示失败用例：pytest tests/ -v --tb=short -x
echo     - 显示详细输出：pytest tests/ -v -s
echo.
pause
