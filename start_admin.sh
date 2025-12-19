#!/bin/bash
# 学生评教系统管理员端启动脚本 (macOS)

echo "=== 学生评教系统管理员端 ==="
echo "正在启动..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python"
    echo "可以从 https://www.python.org/downloads/ 下载安装"
    read -p "按回车键退出..."
    exit 1
fi

echo "Python版本: $(python3 --version)"

# 检查并安装依赖
echo "检查依赖项..."
if ! python3 -c "import openpyxl" 2>/dev/null; then
    echo "正在安装openpyxl库..."
    if command -v pip3 &> /dev/null; then
        pip3 install --user openpyxl 2>/dev/null || echo "警告: openpyxl安装失败，Excel导出功能可能不可用"
    else
        echo "警告: 未找到pip3，Excel导出功能可能不可用"
    fi
fi

# 切换到admin目录
cd "$(dirname "$0")/admin"

# 检查tkinter是否可用
echo "检查图形界面支持..."
if python3 -c "import tkinter" 2>/dev/null; then
    echo "✅ 检测到GUI支持，启动图形界面..."
    python3 admin_gui.py
else
    echo "⚠️  未检测到tkinter支持，启动控制台界面..."
    echo "💡 如需图形界面，请安装: brew install python-tk"
    echo ""
    python3 admin_console.py
fi

echo "程序已退出"