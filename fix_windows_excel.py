#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows Excel导出问题快速修复脚本
自动检测和修复Windows系统上的Excel导出兼容性问题
"""

import os
import sys
import shutil
from datetime import datetime


def backup_file(filepath):
    """备份原文件"""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        shutil.copy2(filepath, backup_path)
        print(f"✅ 已备份原文件: {backup_path}")
        return backup_path
    return None


def fix_admin_gui():
    """修复admin_gui.py中的Windows兼容性问题"""
    filepath = "admin/admin_gui.py"
    
    if not os.path.exists(filepath):
        print(f"❌ 文件不存在: {filepath}")
        return False
    
    print(f"🔧 正在修复: {filepath}")
    
    # 备份原文件
    backup_file(filepath)
    
    # 读取文件内容
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否需要修复
    if 'initialname=' in content:
        print("🔍 发现需要修复的代码...")
        
        # 修复1: initialname -> initialfile
        content = content.replace('initialname=', 'initialfile=')
        print("✅ 修复文件对话框参数")
        
        # 修复2: 跨平台打开目录
        old_open_dir = '''            # 在Finder中打开目录 (macOS)
            os.system(f"open '{data_dir}'")'''
        
        new_open_dir = '''            # 跨平台打开目录
            import platform
            system = platform.system()
            
            if system == "Windows":
                os.system(f'explorer "{data_dir}"')
            elif system == "Darwin":  # macOS
                os.system(f'open "{data_dir}"')
            else:  # Linux
                os.system(f'xdg-open "{data_dir}"')'''
        
        if old_open_dir in content:
            content = content.replace(old_open_dir, new_open_dir)
            print("✅ 修复打开目录功能")
        
        # 写入修复后的内容
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ 文件修复完成")
        return True
    
    else:
        print("✅ 文件已经是最新版本，无需修复")
        return True


def test_fix():
    """测试修复结果"""
    print("\n🧪 测试修复结果...")
    
    try:
        # 测试导入
        sys.path.insert(0, 'admin')
        from admin_gui import AdminGUI
        print("✅ admin_gui.py 导入成功")
        
        # 测试tkinter
        import tkinter as tk
        from tkinter import filedialog
        
        # 创建临时窗口测试文件对话框
        root = tk.Tk()
        root.withdraw()
        
        # 测试修复后的参数
        try:
            filename = filedialog.asksaveasfilename(
                title="测试文件对话框",
                defaultextension=".xlsx",
                filetypes=[("Excel文件", "*.xlsx")],
                initialfile="test_report.xlsx"
            )
            print("✅ 文件对话框参数修复成功")
        except Exception as e:
            print(f"❌ 文件对话框测试失败: {str(e)}")
            return False
        finally:
            root.destroy()
        
        return True
        
    except ImportError as e:
        print(f"❌ 导入测试失败: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False


def main():
    """主修复函数"""
    print("=== Windows Excel导出问题修复工具 ===")
    print(f"修复时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # 检查当前目录
    if not os.path.exists("admin"):
        print("❌ 错误：请在项目根目录运行此脚本")
        print("   当前目录应包含 admin/ 文件夹")
        return False
    
    # 检查Python版本
    if sys.version_info < (3, 7):
        print(f"❌ Python版本过低: {sys.version}")
        print("   需要Python 3.7或更高版本")
        return False
    
    print(f"✅ Python版本: {sys.version}")
    print(f"✅ 当前目录: {os.getcwd()}")
    print()
    
    # 执行修复
    success = fix_admin_gui()
    
    if success:
        print("\n🧪 运行测试...")
        test_success = test_fix()
        
        if test_success:
            print("\n🎉 修复完成！")
            print("\n📋 下一步操作：")
            print("1. 重新启动管理员程序：双击 start_admin.bat")
            print("2. 测试Excel导出功能")
            print("3. 如有问题，运行：python test_windows_compatibility.py")
            return True
        else:
            print("\n⚠️ 修复完成但测试失败")
            print("请手动检查 admin/admin_gui.py 文件")
            return False
    else:
        print("\n❌ 修复失败")
        return False


if __name__ == "__main__":
    try:
        success = main()
        
        print("\n" + "="*50)
        if success:
            print("✅ 修复成功完成")
        else:
            print("❌ 修复失败")
        
        input("\n按回车键退出...")
        
    except KeyboardInterrupt:
        print("\n\n用户取消操作")
    except Exception as e:
        print(f"\n❌ 修复过程中出现错误: {str(e)}")
        input("\n按回车键退出...")