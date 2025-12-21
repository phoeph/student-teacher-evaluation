#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的控制台Web服务器启动器
避免复杂的Python代码在BAT脚本中执行
"""

from web_server import WebServer
import time
import sys

def main():
    print('启动Web服务器...')
    server = WebServer()
    
    try:
        success, message = server.start_server()
        
        if success:
            print(f'成功: {message}')
            print('提示: 请将上述地址告知学生，学生在浏览器中输入该地址即可直接进行评价')
            print('按 Ctrl+C 停止服务器')
            
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print('\n正在停止服务器...')
                server.stop_server()
                print('服务器已停止')
        else:
            print(f'失败: {message}')
            input('按回车键退出...')
            
    except Exception as e:
        print(f'启动过程中发生错误: {str(e)}')
        input('按回车键退出...')

if __name__ == "__main__":
    main()