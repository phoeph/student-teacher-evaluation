#!/bin/bash
# 端口清理工具 - macOS/Linux版

echo "=== 学生评教系统 - 端口清理工具 ==="
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到Python3"
    echo "请先安装Python 3.7+"
    exit 1
fi

# 运行Python清理工具
python3 kill_port.py $1