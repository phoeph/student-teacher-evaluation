#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台端口清理工具
支持Windows、macOS、Linux
"""

import os
import sys
import subprocess
import platform
import time


def find_process_by_port(port):
    """查找占用指定端口的进程ID"""
    system = platform.system()
    
    try:
        if system == "Windows":
            # Windows: netstat -aon | findstr :PORT
            cmd = f'netstat -aon | findstr :{port}'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0 and result.stdout.strip():
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if f':{port}' in line and 'LISTENING' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            return parts[-1]  # PID是最后一列
            
        else:
            # macOS/Linux: lsof -ti:PORT
            cmd = f'lsof -ti:{port}'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip().split('\n')[0]
    
    except Exception as e:
        print(f"查找进程时出错: {e}")
    
    return None


def kill_process(pid):
    """终止指定进程"""
    system = platform.system()
    
    try:
        if system == "Windows":
            # Windows: taskkill /PID pid /F
            cmd = f'taskkill /PID {pid} /F'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
        else:
            # macOS/Linux: kill -9 pid
            cmd = f'kill -9 {pid}'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
    
    except Exception as e:
        print(f"终止进程时出错: {e}")
        return False


def get_process_info(pid):
    """获取进程信息"""
    system = platform.system()
    
    try:
        if system == "Windows":
            cmd = f'tasklist /FI "PID eq {pid}" /FO CSV'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    # 解析CSV格式
                    info = lines[1].replace('"', '').split(',')
                    if len(info) >= 1:
                        return info[0]  # 进程名
        else:
            cmd = f'ps -p {pid} -o comm='
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
    
    except Exception:
        pass
    
    return "未知进程"


def clear_port(port):
    """清理指定端口"""
    print(f"🔍 检查端口 {port} 占用情况...")
    
    pid = find_process_by_port(port)
    
    if not pid:
        print(f"✅ 端口 {port} 可用")
        return True
    
    process_name = get_process_info(pid)
    print(f"⚠️  发现端口 {port} 被进程占用:")
    print(f"   进程ID: {pid}")
    print(f"   进程名: {process_name}")
    
    # 询问是否终止
    try:
        confirm = input("是否终止该进程? (y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("❌ 用户取消操作")
            return False
    except (KeyboardInterrupt, EOFError):
        print("\n❌ 用户取消操作")
        return False
    
    print(f"🔄 正在终止进程 {pid}...")
    
    if kill_process(pid):
        print("✅ 进程终止成功")
        
        # 等待2秒后再次检查
        time.sleep(2)
        
        new_pid = find_process_by_port(port)
        if new_pid:
            print(f"❌ 端口 {port} 仍被占用 (PID: {new_pid})")
            return False
        else:
            print(f"✅ 端口 {port} 已清理")
            return True
    else:
        print("❌ 进程终止失败")
        return False


def main():
    """主函数"""
    print("=" * 50)
    print("    学生评教系统 - 端口清理工具")
    print("=" * 50)
    print()
    
    # 默认清理18888端口
    port = 18888
    
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("❌ 无效的端口号")
            sys.exit(1)
    
    success = clear_port(port)
    
    print()
    if success:
        print("🎉 端口清理完成！")
        sys.exit(0)
    else:
        print("💡 手动清理命令:")
        system = platform.system()
        if system == "Windows":
            print(f"   netstat -aon | findstr :{port}")
            print(f"   taskkill /PID <PID> /F")
        else:
            print(f"   lsof -ti:{port}")
            print(f"   kill -9 <PID>")
        sys.exit(1)


if __name__ == "__main__":
    main()