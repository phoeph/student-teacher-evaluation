#!/bin/bash
# tkinter安装工具 - macOS/Linux版

echo "=== 学生评教系统 - tkinter安装工具 ==="
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到Python3"
    echo "请先安装Python 3.7+"
    exit 1
fi

# 运行Python安装工具
python3 install_tkinter.py