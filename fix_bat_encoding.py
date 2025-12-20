#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复bat文件编码为UTF-8 with BOM
"""

import os
import glob

def add_utf8_bom(filepath):
    """为文件添加UTF-8 BOM"""
    try:
        # 读取原文件内容
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 写入时添加BOM
        with open(filepath, 'w', encoding='utf-8-sig') as f:
            f.write(content)
        
        return True, "成功添加BOM"
        
    except Exception as e:
        return False, f"错误: {str(e)}"

def check_has_bom(filepath):
    """检查文件是否已有BOM"""
    try:
        with open(filepath, 'rb') as f:
            first_bytes = f.read(3)
        return first_bytes == b'\xef\xbb\xbf'
    except:
        return False

def main():
    """主函数"""
    print("=== BAT文件UTF-8 BOM修复工具 ===")
    print()
    
    # 查找所有bat文件
    bat_files = glob.glob("*.bat")
    
    if not bat_files:
        print("❌ 未找到任何.bat文件")
        return
    
    print(f"找到 {len(bat_files)} 个.bat文件:")
    print()
    
    for bat_file in sorted(bat_files):
        print(f"🔧 处理文件: {bat_file}")
        
        # 检查是否已有BOM
        if check_has_bom(bat_file):
            print(f"   ✅ 已经是UTF-8 with BOM编码")
        else:
            print(f"   🔄 添加UTF-8 BOM...")
            success, message = add_utf8_bom(bat_file)
            
            if success:
                print(f"   ✅ {message}")
            else:
                print(f"   ❌ {message}")
        
        print()
    
    print("=" * 50)
    print("🎉 所有.bat文件处理完成！")
    print()
    print("💡 验证结果:")
    
    # 验证结果
    for bat_file in sorted(bat_files):
        has_bom = check_has_bom(bat_file)
        status = "✅" if has_bom else "❌"
        print(f"{status} {bat_file}")

if __name__ == "__main__":
    main()