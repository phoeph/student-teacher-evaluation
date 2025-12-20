@echo off
chcp 65001 >nul
echo === 天津外国语大学静海团泊实验学校学生评教系统 ===
echo.

REM 创建部署目录
if not exist "deployment" mkdir deployment
if not exist "deployment\admin" mkdir deployment\admin
if not exist "deployment\student" mkdir deployment\student

echo 📦 正在创建管理员端部署包...

REM 复制管理员端必需文件
xcopy admin deployment\admin\admin\ /E /I /Y >nul
copy start_admin.bat deployment\admin\ >nul
copy start_admin.sh deployment\admin\ >nul
copy config.json deployment\admin\ >nul
copy requirements.txt deployment\admin\ >nul

REM 复制管理员端文档
copy README.md deployment\admin\ >nul
copy QUICK_START.md deployment\admin\ >nul
copy USAGE_GUIDE.md deployment\admin\ >nul
copy WINDOWS_GUIDE.md deployment\admin\ >nul
copy DEPLOYMENT_GUIDE.md deployment\admin\ >nul

REM 创建管理员端数据目录
if not exist "deployment\admin\evaluation_data" mkdir deployment\admin\evaluation_data

echo ✅ 管理员端部署包已创建: deployment\admin\

echo.
echo 👨‍🎓 正在创建学生端部署包...

REM 复制学生端完整文件夹
xcopy student deployment\student\ /E /I /Y >nul

echo ✅ 学生端部署包已创建: deployment\student\

echo.
echo 📋 创建部署说明文件...

REM 创建管理员端部署说明
echo # 管理员端部署说明 > deployment\admin\部署说明.txt
echo. >> deployment\admin\部署说明.txt
echo 1. 确保已安装Python 3.8+ >> deployment\admin\部署说明.txt
echo 2. 双击 start_admin.bat 启动系统 >> deployment\admin\部署说明.txt
echo 3. 输入 1 启动数据接收服务 >> deployment\admin\部署说明.txt
echo 4. 记录显示的IP地址给学生使用 >> deployment\admin\部署说明.txt
echo 5. 详细说明请查看 README.md >> deployment\admin\部署说明.txt

REM 创建学生端部署说明
echo # 学生端部署说明 > deployment\student\使用说明.txt
echo. >> deployment\student\使用说明.txt
echo 1. 将此文件夹复制到学生电脑桌面 >> deployment\student\使用说明.txt
echo 2. 双击 index.html 打开评价页面 >> deployment\student\使用说明.txt
echo 3. 首次提交时输入管理员提供的服务器地址 >> deployment\student\使用说明.txt
echo 4. 完成所有评价后点击提交 >> deployment\student\使用说明.txt

echo ✅ 部署说明文件已创建

echo.
echo 🎯 部署包创建完成！
echo.
echo 📁 文件位置:
echo    管理员端: deployment\admin\
echo    学生端:   deployment\student\
echo.
echo 📋 下一步:
echo    1. 将 deployment\admin\ 文件夹给系统管理员
echo    2. 将 deployment\student\ 文件夹分发给所有学生电脑
echo    3. 按照各自的"部署说明.txt"进行操作
echo.
pause