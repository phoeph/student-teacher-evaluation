@echo off
chcp 65001 >nul
REM 天津外国语大学静海团泊实验学校学生评教系统Web版启动脚本 (Windows)

echo === 天津外国语大学静海团泊实验学校学生评教系统 ===
echo                    Web版管理端
echo 学生直接访问IP地址进行评价，无需安装任何文件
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
        echo 依赖openpyxl安装完成
    )
)
echo.

REM 检查并清理端口占用
echo 检查端口18888占用情况...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :18888') do (
    set PORT_PID=%%a
)

if defined PORT_PID (
    echo 警告: 发现端口18888被进程 %PORT_PID% 占用
    echo 正在终止占用进程...
    taskkill /PID %PORT_PID% /F >nul 2>&1
    timeout /t 2 >nul
    
    REM 再次检查
    set PORT_PID=
    for /f "tokens=5" %%a in ('netstat -aon ^| findstr :18888') do (
        set PORT_PID=%%a
    )
    
    if defined PORT_PID (
        echo 错误: 无法终止占用进程，请手动处理
        echo 手动命令: taskkill /PID %PORT_PID% /F
        pause
        exit /b 1
    ) else (
        echo 成功: 端口18888已清理
    )
) else (
    echo 状态: 端口18888可用
)
echo.

REM 切换到admin目录
cd /d "%~dp0admin"

REM 检查tkinter是否可用
echo 检查图形界面支持...
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo 警告: 未检测到tkinter支持
    echo 提示: 正在尝试安装tkinter...
    
    REM Windows上tkinter通常随Python安装，尝试重新安装或提示用户
    echo 在Windows上，tkinter通常随Python一起安装
    echo 如果缺失，请重新安装Python并确保勾选tcl/tk组件
    echo.
    echo 尝试使用pip安装tk（可能不会成功）...
    python -m pip install --user tk >nul 2>&1
    
    REM 再次检查
    python -c "import tkinter" >nul 2>&1
    if errorlevel 1 (
        echo 错误: tkinter安装失败，启动控制台界面...
        echo 提示: 建议重新安装Python并勾选"tcl/tk and IDLE"选项
        echo.
        python console_server.py
    ) else (
        echo 成功: tkinter安装完成！启动图形界面...
        echo.
        python web_admin_gui.py
    )
) else (
    echo 状态: 检测到GUI支持，启动Web版图形界面...
    echo.
    python web_admin_gui.py
)

echo.
echo 程序已退出
pause