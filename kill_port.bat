@echo off
chcp 65001 >nul
REM 端口清理工具 - Windows版

echo === 学生评教系统 - 端口清理工具 ===
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到Python
    echo 请先安装Python
    pause
    exit /b 1
)

REM 运行Python清理工具
python kill_port.py %1

pause