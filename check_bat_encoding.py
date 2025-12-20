#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查bat文件的编码是否为UTF-8 with BOM
"""

import os
import glob

def check_file_encoding(filepath):
    """检查文件是否为UTF-8 BOM编码"""
    try:
        with open(filepath, 'rb') as f:
            first_bytes = f.read(3)
            
        # UTF-8 BOM 是 EF BB BF
        if first_bytes == b'\xef\xbb\xbf':
            return True, "UTF-8 with BOM"
        elif first_bytes.startswith(b'\xff\xfe'):
            return False, "UTF-16 LE"
        elif first_bytes.startswith(b'\xfe\xff'):
            return False, "UTF-16 BE"
        else:
            # 尝试读取为UTF-8
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                return False, "UTF-8 without BOM"
            except UnicodeDecodeError:
                return False, "Unknown encoding"
                
    except Exception as e:
        return False, f"Error: {str(e)}"

def main():
    """主函数"""
    print("=== BAT文件编码检查工具 ===")
    print()
    
    # 查找所有bat文件
    bat_files = glob.glob("*.bat")
    
    if not bat_files:
        print("❌ 未找到任何.bat文件")
        return
    
    print(f"找到 {len(bat_files)} 个.bat文件:")
    print()
    
    all_correct = True
    
    for bat_file in sorted(bat_files):
        has_bom, encoding_info = check_file_encoding(bat_file)
        
        if has_bom:
            status = "✅"
            status_text = "正确"
        else:
            status = "❌"
            status_text = "需要修复"
            all_correct = False
        
        print(f"{status} {bat_file}")
        print(f"   编码: {encoding_info}")
        print(f"   状态: {status_text}")
        print()
    
    print("=" * 50)
    if all_correct:
        print("🎉 所有.bat文件都已正确设置为UTF-8 with BOM编码！")
    else:
        print("⚠️  部分.bat文件需要修复编码")
        print("请确保所有.bat文件都保存为UTF-8 with BOM编码")
    
    print()
    print("💡 提示：")
    print("- UTF-8 with BOM 可以确保Windows正确显示中文字符")
    print("- 在文本编辑器中保存时选择 'UTF-8 with BOM' 编码")

if __name__ == "__main__":
    main()