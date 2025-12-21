#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台tkinter安装工具
支持Windows、macOS、Linux
"""

import os
import sys
import subprocess
import platform


def check_tkinter():
    """检查tkinter是否可用"""
    try:
        import tkinter
        return True
    except ImportError:
        return False


def install_tkinter_windows():
    """Windows上安装tkinter"""
    print("🪟 Windows系统检测到")
    print("在Windows上，tkinter通常随Python一起安装")
    print("如果缺失，通常是因为Python安装时未勾选tcl/tk组件")
    print()
    
    print("解决方案：")
    print("1. 重新安装Python，确保勾选'tcl/tk and IDLE'选项")
    print("2. 或者从Python官网下载完整版Python")
    print("3. 下载地址: https://www.python.org/downloads/")
    print()
    
    # 尝试使用pip安装（通常不会成功，但可以试试）
    print("尝试使用pip安装tk...")
    try:
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', '--user', 'tk'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ pip安装成功，请重启程序")
            return True
        else:
            print("❌ pip安装失败（这是正常的）")
    except Exception as e:
        print(f"❌ pip安装出错: {e}")
    
    return False


def install_tkinter_macos():
    """macOS上安装tkinter"""
    print("🍎 macOS系统检测到")
    
    # 检查是否有Homebrew
    if subprocess.run(['which', 'brew'], capture_output=True).returncode == 0:
        print("✅ 检测到Homebrew")
        print("正在安装python-tk...")
        
        try:
            result = subprocess.run(['brew', 'install', 'python-tk'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ python-tk安装成功")
                return True
            else:
                print(f"❌ Homebrew安装失败: {result.stderr}")
        except Exception as e:
            print(f"❌ Homebrew安装出错: {e}")
    
    else:
        print("❌ 未检测到Homebrew")
        print("请先安装Homebrew，然后安装python-tk:")
        print("1. 安装Homebrew:")
        print('   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"')
        print("2. 安装python-tk:")
        print("   brew install python-tk")
    
    return False


def install_tkinter_linux():
    """Linux上安装tkinter"""
    print("🐧 Linux系统检测到")
    
    # 检测包管理器并安装
    if subprocess.run(['which', 'apt-get'], capture_output=True).returncode == 0:
        print("✅ 检测到apt包管理器")
        print("正在安装python3-tk...")
        
        try:
            # 更新包列表
            subprocess.run(['sudo', 'apt-get', 'update'], check=True)
            # 安装python3-tk
            result = subprocess.run(['sudo', 'apt-get', 'install', '-y', 'python3-tk'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ python3-tk安装成功")
                return True
            else:
                print(f"❌ apt安装失败: {result.stderr}")
        except Exception as e:
            print(f"❌ apt安装出错: {e}")
    
    elif subprocess.run(['which', 'yum'], capture_output=True).returncode == 0:
        print("✅ 检测到yum包管理器")
        print("正在安装tkinter...")
        
        try:
            result = subprocess.run(['sudo', 'yum', 'install', '-y', 'tkinter'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ tkinter安装成功")
                return True
            else:
                print(f"❌ yum安装失败: {result.stderr}")
        except Exception as e:
            print(f"❌ yum安装出错: {e}")
    
    elif subprocess.run(['which', 'dnf'], capture_output=True).returncode == 0:
        print("✅ 检测到dnf包管理器")
        print("正在安装python3-tkinter...")
        
        try:
            result = subprocess.run(['sudo', 'dnf', 'install', '-y', 'python3-tkinter'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ python3-tkinter安装成功")
                return True
            else:
                print(f"❌ dnf安装失败: {result.stderr}")
        except Exception as e:
            print(f"❌ dnf安装出错: {e}")
    
    else:
        print("❌ 未检测到支持的包管理器")
        print("请手动安装python3-tk:")
        print("Ubuntu/Debian: sudo apt-get install python3-tk")
        print("CentOS/RHEL: sudo yum install tkinter")
        print("Fedora: sudo dnf install python3-tkinter")
    
    return False


def main():
    """主函数"""
    print("=" * 60)
    print("    学生评教系统 - tkinter安装工具")
    print("=" * 60)
    print()
    
    # 检查当前tkinter状态
    print("🔍 检查tkinter状态...")
    if check_tkinter():
        print("✅ tkinter已安装并可用")
        print("🎉 无需安装，可以使用图形界面")
        return
    
    print("❌ tkinter未安装或不可用")
    print()
    
    # 根据操作系统安装
    system = platform.system()
    success = False
    
    if system == "Windows":
        success = install_tkinter_windows()
    elif system == "Darwin":  # macOS
        success = install_tkinter_macos()
    elif system == "Linux":
        success = install_tkinter_linux()
    else:
        print(f"❌ 不支持的操作系统: {system}")
    
    print()
    
    # 安装后再次检查
    if success:
        print("🔍 验证安装结果...")
        if check_tkinter():
            print("✅ tkinter安装成功！")
            print("🎉 现在可以使用图形界面了")
        else:
            print("❌ tkinter安装后仍不可用")
            print("💡 可能需要重启终端或重新安装Python")
    else:
        print("❌ tkinter安装失败")
        print("💡 请按照上述说明手动安装")
    
    print()
    print("📋 安装完成后，请重新运行启动脚本")


if __name__ == "__main__":
    main()