#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows兼容性测试脚本
测试修复后的文件对话框和目录打开功能
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import os
import platform
from datetime import datetime


def test_file_dialog():
    """测试文件对话框"""
    print("测试文件对话框...")
    
    try:
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口
        
        # 测试保存对话框 - 使用修复后的参数
        filename = filedialog.asksaveasfilename(
            title="测试保存Excel文件",
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")],
            initialfile=f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        
        if filename:
            print(f"✅ 文件对话框测试成功: {filename}")
            return True
        else:
            print("❌ 用户取消了文件选择")
            return False
            
    except Exception as e:
        print(f"❌ 文件对话框测试失败: {str(e)}")
        return False
    finally:
        try:
            root.destroy()
        except:
            pass


def test_open_directory():
    """测试打开目录功能"""
    print("测试打开目录功能...")
    
    try:
        # 创建测试目录
        test_dir = "test_data_directory"
        if not os.path.exists(test_dir):
            os.makedirs(test_dir)
        
        # 跨平台打开目录
        system = platform.system()
        print(f"检测到系统: {system}")
        
        if system == "Windows":
            command = f'explorer "{test_dir}"'
        elif system == "Darwin":  # macOS
            command = f'open "{test_dir}"'
        else:  # Linux
            command = f'xdg-open "{test_dir}"'
        
        print(f"执行命令: {command}")
        result = os.system(command)
        
        if result == 0:
            print("✅ 打开目录测试成功")
            return True
        else:
            print(f"❌ 打开目录失败，返回码: {result}")
            return False
            
    except Exception as e:
        print(f"❌ 打开目录测试失败: {str(e)}")
        return False


def test_tkinter_availability():
    """测试tkinter可用性"""
    print("测试tkinter可用性...")
    
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox, filedialog
        
        # 创建测试窗口
        root = tk.Tk()
        root.title("tkinter测试")
        root.geometry("300x200")
        
        # 添加测试组件
        ttk.Label(root, text="tkinter测试窗口").pack(pady=20)
        ttk.Button(root, text="关闭", command=root.destroy).pack()
        
        print("✅ tkinter可用，测试窗口已创建")
        print("请关闭测试窗口继续...")
        
        root.mainloop()
        return True
        
    except ImportError as e:
        print(f"❌ tkinter不可用: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ tkinter测试失败: {str(e)}")
        return False


def main():
    """主测试函数"""
    print("=== Windows兼容性测试 ===")
    print(f"操作系统: {platform.system()} {platform.release()}")
    print(f"Python版本: {platform.python_version()}")
    print()
    
    results = []
    
    # 测试tkinter
    results.append(("tkinter可用性", test_tkinter_availability()))
    
    # 测试文件对话框
    results.append(("文件对话框", test_file_dialog()))
    
    # 测试打开目录
    results.append(("打开目录", test_open_directory()))
    
    # 显示测试结果
    print("\n=== 测试结果汇总 ===")
    all_passed = True
    
    for test_name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print()
    if all_passed:
        print("🎉 所有测试通过！Windows兼容性良好。")
    else:
        print("⚠️  部分测试失败，请检查系统环境。")
    
    # 清理测试目录
    try:
        import shutil
        if os.path.exists("test_data_directory"):
            shutil.rmtree("test_data_directory")
            print("测试目录已清理")
    except:
        pass


if __name__ == "__main__":
    main()