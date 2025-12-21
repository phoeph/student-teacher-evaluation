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
        echo ✓ openpyxl安装成功
    )
)
echo.

REM 检查并清理端口占用
echo 检查端口18888占用情况...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :18888') do (
    set PORT_PID=%%a
)

if defined PORT_PID (
    echo ⚠️  发现端口18888被进程 %PORT_PID% 占用
    echo 正在终止占用进程...
    taskkill /PID %PORT_PID% /F >nul 2>&1
    timeout /t 2 >nul
    
    REM 再次检查
    set PORT_PID=
    for /f "tokens=5" %%a in ('netstat -aon ^| findstr :18888') do (
        set PORT_PID=%%a
    )
    
    if defined PORT_PID (
        echo ❌ 无法终止占用进程，请手动处理
        echo 手动命令: taskkill /PID %PORT_PID% /F
        pause
        exit /b 1
    ) else (
        echo ✅ 端口18888已清理
    )
) else (
    echo ✅ 端口18888可用
)
echo.

REM 切换到admin目录
cd /d "%~dp0admin"

REM 检查tkinter是否可用
echo 检查图形界面支持...
python -c "import tkinter" >nul 2>&1
if errorlevel 1 (
    echo ⚠ 未检测到tkinter支持
    echo 💡 正在尝试安装tkinter...
    
    REM Windows上tkinter通常随Python安装，尝试重新安装或提示用户
    echo 在Windows上，tkinter通常随Python一起安装
    echo 如果缺失，请重新安装Python并确保勾选tcl/tk组件
    echo.
    echo 尝试使用pip安装tk（可能不会成功）...
    python -m pip install --user tk >nul 2>&1
    
    REM 再次检查
    python -c "import tkinter" >nul 2>&1
    if errorlevel 1 (
        echo ❌ tkinter安装失败，启动控制台界面...
        echo 💡 建议重新安装Python并勾选"tcl/tk and IDLE"选项
        echo.
        python -c "
from web_server import WebServer
import time

print('启动Web服务器...')
server = WebServer()
success, message = server.start_server()

if success:
    print(f'✅ {message}')
    print('📋 请将上述地址告知学生，学生在浏览器中输入该地址即可直接进行评价')
    print('按 Ctrl+C 停止服务器')
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print('\n正在停止服务器...')
        server.stop_server()
        print('服务器已停止')
else:
    print(f'❌ 启动失败: {message}')
    input('按回车键退出...')
"
    ) else (
        echo ✅ tkinter安装成功！启动图形界面...
        echo.
        python web_admin_gui.py
    )
) else (
    echo ✓ 检测到GUI支持，启动Web版图形界面...
    echo.
    python web_admin_gui.py
)

echo.
echo 程序已退出
pause