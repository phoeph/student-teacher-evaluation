@echo off
chcp 65001 >nul
echo === 天津外国语大学静海团泊实验学校学生评教系统 ===
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未找到Python环境
    echo.
    echo 请先安装Python 3.7+并添加到PATH
    echo 下载地址：https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo ✅ Python环境检测正常
echo.

REM 运行修复脚本
echo 🔧 开始修复Windows兼容性问题...
echo.
python fix_windows_excel.py

echo.
echo 修复完成！
pause