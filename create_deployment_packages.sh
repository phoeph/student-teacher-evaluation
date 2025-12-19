#!/bin/bash
# 学生评教系统部署包创建工具 (macOS/Linux)

echo "=== 学生评教系统部署包创建工具 ==="
echo

# 创建部署目录
mkdir -p deployment/admin
mkdir -p deployment/student

echo "📦 正在创建管理员端部署包..."

# 复制管理员端必需文件
cp -r admin deployment/admin/
cp start_admin.bat deployment/admin/
cp start_admin.sh deployment/admin/
cp config.json deployment/admin/
cp requirements.txt deployment/admin/

# 复制管理员端文档
cp README.md deployment/admin/
cp QUICK_START.md deployment/admin/
cp USAGE_GUIDE.md deployment/admin/
cp WINDOWS_GUIDE.md deployment/admin/
cp DEPLOYMENT_GUIDE.md deployment/admin/

# 创建管理员端数据目录
mkdir -p deployment/admin/evaluation_data

echo "✅ 管理员端部署包已创建: deployment/admin/"

echo
echo "👨‍🎓 正在创建学生端部署包..."

# 复制学生端完整文件夹
cp -r student/* deployment/student/

echo "✅ 学生端部署包已创建: deployment/student/"

echo
echo "📋 创建部署说明文件..."

# 创建管理员端部署说明
cat > deployment/admin/部署说明.txt << EOF
# 管理员端部署说明

1. 确保已安装Python 3.8+
2. 运行启动脚本:
   - Windows: 双击 start_admin.bat
   - macOS/Linux: ./start_admin.sh
3. 输入 1 启动数据接收服务
4. 记录显示的IP地址给学生使用
5. 详细说明请查看 README.md
EOF

# 创建学生端部署说明
cat > deployment/student/使用说明.txt << EOF
# 学生端使用说明

1. 将此文件夹复制到学生电脑桌面
2. 双击 index.html 打开评价页面
3. 首次提交时输入管理员提供的服务器地址
4. 完成所有评价后点击提交
EOF

echo "✅ 部署说明文件已创建"

echo
echo "🎯 部署包创建完成！"
echo
echo "📁 文件位置:"
echo "   管理员端: deployment/admin/"
echo "   学生端:   deployment/student/"
echo
echo "📋 下一步:"
echo "   1. 将 deployment/admin/ 文件夹给系统管理员"
echo "   2. 将 deployment/student/ 文件夹分发给所有学生电脑"
echo "   3. 按照各自的'部署说明.txt'进行操作"
echo