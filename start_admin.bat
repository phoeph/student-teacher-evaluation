@echo off
chcp 65001 >nul
REM 天津外国语大学静海团泊实验学校学生评教系统管理员端启动脚本 (Windows)

echo === 天津外国语大学静海团泊实验学校学生评教系统 ===
echo 正在启动...
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python
    echo 可以从 https://www.python.org/downloads/ 下载安装
    echo 安装时请勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo Python版本:
python --version
echo.

REM 检查并安装依赖
echo 检查依赖项...
python -c "import openpyxl" >nul 2>&1
if errorlevel 1 (
    echo 正在安装openpyxl库...
    python -m pip install --user openpyxl >nul 2>&1
    if errorlevel 1 (
        echo 警告: openpyxl安装失败，Excel导出功能可能不可用
    ) else (
        echo ✓ openpyxl安装成功
    )
)
echo.

REM 切换到admin目录
cd /d "%~dp0admin"

REM 检查tkinter是否可用
echo 检查图形界面支持...
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo ⚠ 未检测到tkinter支持，启动控制台界面...
    echo 💡 如需图形界面，请重新安装Python并确保勾选了tcl/tk组件
    echo.
    python admin_console.py
) else (
    echo ✓ 检测到GUI支持，启动图形界面...
    echo.
    python admin_gui.py
)

echo.
echo 程序已退出
pause