#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整的Web服务器
提供学生评价页面和数据接收功能
支持动态学科配置
"""

import json
import os
import socket
import mimetypes
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time
import queue

# 导入学科配置管理器
try:
    from subject_config import subject_config
except ImportError:
    # 如果导入失败，使用默认配置
    subject_config = None


class WebServer:
    def __init__(self, port=18888, data_dir="evaluation_data"):
        self.port = port
        self.data_dir = data_dir
        self.received_count = 0
        self.server = None
        self.server_thread = None
        self.is_running = False
        
        # 时间戳排队机制
        self.submission_queue = queue.Queue()
        self.queue_thread = None
        self.last_timestamp = None
        self.timestamp_lock = threading.Lock()
        
        # 确保数据目录存在
        os.makedirs(self.data_dir, exist_ok=True)
        
        # 获取项目根目录
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.student_dir = os.path.join(self.project_root, 'student')
    
    def start_server(self):
        """启动HTTP服务器"""
        if self.is_running:
            return False, "服务器已在运行"
        
        try:
            # 创建服务器
            self.server = HTTPServer(('', self.port), self._create_handler())
            
            # 启动排队处理线程
            self.queue_thread = threading.Thread(target=self._process_submission_queue)
            self.queue_thread.daemon = True
            self.queue_thread.start()
            
            # 在单独线程中运行服务器
            self.server_thread = threading.Thread(target=self.server.serve_forever)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            self.is_running = True
            
            # 获取本机IP地址
            local_ip = self.get_local_ip()
            
            return True, f"Web服务器已启动，学生访问地址: http://{local_ip}:{self.port}"
            
        except Exception as e:
            return False, f"服务器启动失败: {str(e)}"
    
    def stop_server(self):
        """停止HTTP服务器"""
        if not self.is_running:
            return False, "服务器未运行"
        
        try:
            if self.server:
                self.server.shutdown()
                self.server.server_close()
            
            self.is_running = False
            return True, "Web服务器已停止"
            
        except Exception as e:
            return False, f"停止服务器失败: {str(e)}"
    
    def get_local_ip(self):
        """获取本机IP地址"""
        try:
            # 连接到外部地址来获取本机IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "localhost"
    
    def get_status(self):
        """获取服务器状态"""
        return {
            'is_running': self.is_running,
            'local_ip': self.get_local_ip(),
            'port': self.port,
            'received_count': self.received_count,
            'data_dir': self.data_dir
        }
    
    def _create_handler(self):
        """创建请求处理器类"""
        server = self
        
        class WebHandler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                """重写日志方法，减少输出"""
                pass
            
            def do_OPTIONS(self):
                """处理预检请求"""
                self.send_response(200)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
                self.send_header('Access-Control-Allow-Headers', 'Content-Type')
                self.end_headers()
            
            def do_GET(self):
                """处理GET请求"""
                parsed_path = urlparse(self.path)
                path = parsed_path.path
                
                # API接口
                if path == '/api/ping':
                    self._send_json_response({
                        'status': 'ok',
                        'received_count': server.received_count,
                        'timestamp': datetime.now().isoformat()
                    })
                
                elif path == '/api/status':
                    self._send_json_response(server.get_status())
                
                elif path == '/api/config':
                    # 返回学科配置 - 强制重新加载配置
                    if subject_config:
                        # 强制重新加载配置文件
                        subject_config.__init__()
                        config_data = subject_config.export_config_for_web()
                        print(f"API配置请求 - 启用学科: {len(subject_config.get_enabled_subjects())}个")
                    else:
                        # 默认配置
                        config_data = {
                            "subjects": {
                                '主要学科': ['语文', '数学', '英语'],
                                '理科': ['物理', '化学', '生物'],
                                '文科': ['历史', '地理', '政治'],
                                '艺体': ['音乐', '体育', '美术'],
                                '其他': ['信息', '心理', '劳技', '通用', '其他']
                            },
                            "dimensions": [
                                '教学态度', '教学内容', '教学方法', '组织教学', '仪表语言',
                                '学生参与', '作业情况', '辅导答疑', '准备出勤', '教学效果'
                            ],
                            "options": {
                                'A': {'text': '优秀', 'score': 10},
                                'B': {'text': '良好', 'score': 9},
                                'C': {'text': '一般', 'score': 7},
                                'D': {'text': '较差', 'score': 5}
                            }
                        }
                    
                    self._send_json_response(config_data)
                
                # 静态文件服务
                else:
                    self._serve_static_file(path)
            
            def do_POST(self):
                """处理POST请求"""
                if self.path == '/api/submit':
                    try:
                        # 读取请求数据
                        content_length = int(self.headers['Content-Length'])
                        post_data = self.rfile.read(content_length)
                        
                        # 解析JSON数据
                        data = json.loads(post_data.decode('utf-8'))
                        
                        # 添加到排队系统
                        server.submission_queue.put(data)
                        
                        # 返回成功响应
                        self._send_json_response({
                            'success': True,
                            'message': '评价提交成功',
                            'received_count': server.received_count + server.submission_queue.qsize()
                        })
                        
                    except json.JSONDecodeError:
                        self._send_error_response(400, '无效的JSON数据')
                    except Exception as e:
                        self._send_error_response(500, f'服务器错误: {str(e)}')
                
                else:
                    self._send_error_response(404, '接口不存在')
            
            def _serve_static_file(self, path):
                """提供静态文件服务"""
                # 默认首页
                if path == '/' or path == '':
                    path = '/index.html'
                
                # 构建文件路径
                file_path = os.path.join(server.student_dir, path.lstrip('/'))
                
                # 安全检查：确保文件在student目录内
                try:
                    file_path = os.path.realpath(file_path)
                    student_dir_real = os.path.realpath(server.student_dir)
                    if not file_path.startswith(student_dir_real):
                        self._send_error_response(403, '禁止访问')
                        return
                except:
                    self._send_error_response(403, '禁止访问')
                    return
                
                # 检查文件是否存在
                if not os.path.exists(file_path) or not os.path.isfile(file_path):
                    self._send_error_response(404, '文件不存在')
                    return
                
                try:
                    # 获取文件类型
                    content_type, _ = mimetypes.guess_type(file_path)
                    if content_type is None:
                        content_type = 'application/octet-stream'
                    
                    # 读取文件内容
                    with open(file_path, 'rb') as f:
                        content = f.read()
                    
                    # 发送响应
                    self.send_response(200)
                    self.send_header('Content-Type', content_type)
                    self.send_header('Content-Length', str(len(content)))
                    self.send_header('Cache-Control', 'no-cache')
                    self.end_headers()
                    self.wfile.write(content)
                    
                except Exception as e:
                    self._send_error_response(500, f'读取文件失败: {str(e)}')
            
            def _send_json_response(self, data):
                """发送JSON响应"""
                response_data = json.dumps(data, ensure_ascii=False).encode('utf-8')
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(response_data)))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(response_data)
            
            def _send_error_response(self, code, message):
                """发送错误响应"""
                error_data = {
                    'success': False,
                    'error': message,
                    'code': code
                }
                response_data = json.dumps(error_data, ensure_ascii=False).encode('utf-8')
                
                self.send_response(code)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(response_data)))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(response_data)
        
        return WebHandler
    
    def _process_submission_queue(self):
        """处理提交队列，确保时间戳唯一"""
        while True:
            try:
                # 从队列获取数据
                data = self.submission_queue.get(timeout=1)
                
                # 处理时间戳
                with self.timestamp_lock:
                    current_time = datetime.now()
                    
                    # 如果与上次时间戳相同，等待到下一秒
                    if self.last_timestamp and current_time.replace(microsecond=0) <= self.last_timestamp:
                        wait_time = (self.last_timestamp + timedelta(seconds=1) - current_time).total_seconds()
                        if wait_time > 0:
                            time.sleep(wait_time)
                        current_time = datetime.now()
                    
                    self.last_timestamp = current_time.replace(microsecond=0)
                    timestamp = self.last_timestamp.strftime('%Y%m%d_%H%M%S')
                
                # 保存数据
                success, message = self._save_submission(data, timestamp)
                
                if success:
                    self.received_count += 1
                    print(f"✅ 收到评价提交 #{self.received_count} - {data.get('grade', '')} {data.get('class', '')}")
                else:
                    print(f"❌ 保存失败: {message}")
                
                # 标记任务完成
                self.submission_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"❌ 处理提交队列时出错: {str(e)}")
                continue
    
    def _save_submission(self, data, timestamp):
        """保存提交的数据"""
        try:
            # 验证数据完整性
            required_fields = ['grade', 'class', 'evaluations']
            for field in required_fields:
                if field not in data:
                    return False, f"缺少必需字段: {field}"
            
            # 添加服务器时间戳
            data['server_timestamp'] = timestamp
            data['received_at'] = datetime.now().isoformat()
            
            # 生成文件名
            grade = data['grade'].replace('年级', '')
            class_name = data['class'].replace('班', '')
            filename = f"evaluation-{grade}-{class_name}-{timestamp}.json"
            filepath = os.path.join(self.data_dir, filename)
            
            # 保存到文件
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return True, f"数据已保存: {filename}"
            
        except Exception as e:
            return False, f"保存数据失败: {str(e)}"
    
    def get_received_files(self):
        """获取已接收的文件列表"""
        try:
            files = []
            for filename in os.listdir(self.data_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.data_dir, filename)
                    stat = os.stat(filepath)
                    files.append({
                        'filename': filename,
                        'size': stat.st_size,
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
                    })
            
            # 按修改时间排序
            files.sort(key=lambda x: x['modified'], reverse=True)
            return files
            
        except Exception as e:
            print(f"获取文件列表失败: {str(e)}")
            return []


if __name__ == "__main__":
    # 测试服务器
    server = WebServer()
    success, message = server.start_server()
    
    if success:
        print(message)
        print("按 Ctrl+C 停止服务器")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n正在停止服务器...")
            server.stop_server()
            print("服务器已停止")
    else:
        print(f"启动失败: {message}")