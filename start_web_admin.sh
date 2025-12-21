#!/bin/bash
# 天津外国语大学静海团泊实验学校学生评教系统Web版启动脚本 (macOS/Linux)

echo "==================================================================="
echo "     天津外国语大学静海团泊实验学校学生评教系统"
echo "                        Web版管理端"
echo "       学生直接访问IP地址进行评价，无需安装任何文件"
echo "==================================================================="
echo ""

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到Python3"
    echo "请先安装Python 3.7+"
    echo ""
    read -p "按回车键退出..."
    exit 1
fi

echo "Python版本:"
python3 --version
echo ""

# 检查并安装依赖
echo "检查依赖项..."
python3 -c "import openpyxl" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "正在安装openpyxl库..."
    python3 -m pip install --user openpyxl 2>/dev/null
    if [ $? -ne 0 ]; then
        echo "⚠️  警告: openpyxl安装失败，Excel导出功能可能不可用"
    else
        echo "✅ openpyxl安装成功"
    fi
fi
echo ""

# 检查并清理端口占用
echo "检查端口18888占用情况..."
PORT_PID=$(lsof -ti:18888)
if [ ! -z "$PORT_PID" ]; then
    echo "⚠️  发现端口18888被进程 $PORT_PID 占用"
    echo "正在终止占用进程..."
    kill -9 $PORT_PID 2>/dev/null
    sleep 2
    
    # 再次检查
    PORT_PID=$(lsof -ti:18888)
    if [ ! -z "$PORT_PID" ]; then
        echo "❌ 无法终止占用进程，请手动处理"
        echo "手动命令: sudo kill -9 $PORT_PID"
        read -p "按回车键退出..."
        exit 1
    else
        echo "✅ 端口18888已清理"
    fi
else
    echo "✅ 端口18888可用"
fi
echo ""

# 切换到admin目录
cd "$(dirname "$0")/admin"

# 检查tkinter是否可用
echo "检查图形界面支持..."
python3 -c "import tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  未检测到tkinter支持"
    echo "💡 正在尝试安装tkinter..."
    
    # 检测操作系统并尝试安装
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        echo "检测到macOS系统"
        if command -v brew &> /dev/null; then
            echo "使用Homebrew安装python-tk..."
            brew install python-tk 2>/dev/null
        else
            echo "未找到Homebrew，请手动安装："
            echo "1. 安装Homebrew: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo "2. 安装python-tk: brew install python-tk"
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        echo "检测到Linux系统"
        if command -v apt-get &> /dev/null; then
            echo "使用apt安装python3-tk..."
            sudo apt-get update && sudo apt-get install -y python3-tk 2>/dev/null
        elif command -v yum &> /dev/null; then
            echo "使用yum安装tkinter..."
            sudo yum install -y tkinter 2>/dev/null
        elif command -v dnf &> /dev/null; then
            echo "使用dnf安装python3-tkinter..."
            sudo dnf install -y python3-tkinter 2>/dev/null
        else
            echo "未找到包管理器，请手动安装python3-tk"
        fi
    fi
    
    # 再次检查tkinter
    echo "重新检查tkinter..."
    python3 -c "import tkinter" 2>/dev/null
    if [ $? -ne 0 ]; then
        echo "❌ tkinter安装失败，启动控制台界面..."
        echo "💡 请手动安装python3-tk包或重新安装Python"
        echo ""
        
        # 启动控制台版本
        python3 << 'EOF'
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
EOF
    else
        echo "✅ tkinter安装成功！启动图形界面..."
        echo ""
        python3 web_admin_gui.py
    fi
else
    echo "✅ 检测到GUI支持，启动Web版图形界面..."
    echo ""
    python3 web_admin_gui.py
fi

echo ""
echo "程序已退出"
read -p "按回车键退出..."