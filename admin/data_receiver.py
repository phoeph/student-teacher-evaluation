#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据接收服务
负责接收学生提交的评价数据
"""

import json
import os
import socket
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time
import queue


class DataReceiver:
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
            
            return True, f"服务器已启动，地址: http://{local_ip}:{self.port}"
            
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
            return True, "服务器已停止"
            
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
    
    def _create_handler(self):
        """创建请求处理器类"""
        receiver = self
        
        class EvaluationHandler(BaseHTTPRequestHandler):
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
                
                if parsed_path.path == '/ping':
                    # 健康检查
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    
                    response = {
                        'status': 'ok',
                        'received_count': receiver.received_count,
                        'timestamp': datetime.now().isoformat()
                    }
                    self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
                
                elif parsed_path.path == '/status':
                    # 服务器状态
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    
                    response = {
                        'server_ip': receiver.get_local_ip(),
                        'port': receiver.port,
                        'received_count': receiver.received_count,
                        'data_dir': receiver.data_dir,
                        'is_running': receiver.is_running
                    }
                    self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
                
                else:
                    self.send_error(404, "Not Found")
            
            def do_POST(self):
                """处理POST请求"""
                if self.path == '/submit':
                    try:
                        # 读取请求数据
                        content_length = int(self.headers['Content-Length'])
                        post_data = self.rfile.read(content_length)
                        
                        # 解析JSON数据
                        data = json.loads(post_data.decode('utf-8'))
                        
                        # 验证和保存数据
                        success, message = receiver.handle_submission(data)
                        
                        if success:
                            self.send_response(200)
                            response = {
                                'success': True,
                                'message': message,
                                'received_count': receiver.received_count
                            }
                        else:
                            self.send_response(400)
                            response = {
                                'success': False,
                                'message': message
                            }
                        
                        self.send_header('Content-Type', 'application/json')
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self.end_headers()
                        
                        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
                        
                    except Exception as e:
                        self.send_error(500, f"Internal Server Error: {str(e)}")
                
                else:
                    self.send_error(404, "Not Found")
            
            def log_message(self, format, *args):
                """自定义日志格式"""
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")
        
        return EvaluationHandler
    
    def _get_unique_timestamp(self):
        """获取唯一的时间戳（确保每秒只有一个）"""
        with self.timestamp_lock:
            current_time = datetime.now()
            current_timestamp = current_time.strftime('%Y-%m-%d %H:%M:%S')
            
            # 如果与上次时间戳相同，则等待到下一秒
            if self.last_timestamp == current_timestamp:
                # 等待到下一秒
                next_second = current_time.replace(microsecond=0) + timedelta(seconds=1)
                wait_time = (next_second - current_time).total_seconds()
                if wait_time > 0:
                    time.sleep(wait_time)
                current_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            self.last_timestamp = current_timestamp
            return current_timestamp
    
    def _process_submission_queue(self):
        """处理提交队列，确保时间戳唯一性"""
        while True:
            try:
                # 从队列中获取提交数据
                data, response_callback = self.submission_queue.get(timeout=1)
                
                # 获取唯一时间戳
                unique_timestamp = self._get_unique_timestamp()
                
                # 更新数据中的时间戳
                data['timestamp'] = unique_timestamp + 'Z'  # 添加Z表示UTC时间
                
                # 验证和保存数据
                success, message = self._save_data_directly(data)
                
                if success:
                    self.received_count += 1
                    final_message = f"数据保存成功，已接收 {self.received_count} 份评价"
                    print(f"[排队处理] {final_message} (时间戳: {unique_timestamp})")
                else:
                    final_message = message
                    print(f"[排队处理] 保存失败: {message}")
                
                # 调用回调函数返回结果
                response_callback(success, final_message)
                
                # 标记任务完成
                self.submission_queue.task_done()
                
            except queue.Empty:
                # 队列为空，继续等待
                if not self.is_running:
                    break
                continue
            except Exception as e:
                print(f"[排队处理] 处理队列时出错: {str(e)}")
                continue
    
    def handle_submission(self, data):
        """处理学生提交的数据（使用排队机制）"""
        try:
            # 验证数据格式
            if not self.validate_data(data):
                return False, "数据格式验证失败"
            
            # 使用排队机制处理提交
            result = {'success': False, 'message': ''}
            result_event = threading.Event()
            
            def response_callback(success, message):
                result['success'] = success
                result['message'] = message
                result_event.set()
            
            # 将数据加入队列
            self.submission_queue.put((data.copy(), response_callback))
            
            # 等待处理完成（最多等待10秒）
            if result_event.wait(timeout=10):
                return result['success'], result['message']
            else:
                return False, "提交处理超时，请重试"
                
        except Exception as e:
            return False, f"处理数据时出错: {str(e)}"
    
    def validate_data(self, data):
        """验证数据格式"""
        try:
            # 检查必需字段
            required_fields = ['timestamp', 'grade', 'class', 'subjects']
            for field in required_fields:
                if field not in data:
                    print(f"缺少必需字段: {field}")
                    return False
            
            # 检查年级班级格式
            if not data['grade'] or not data['class']:
                print("年级或班级信息为空")
                return False
            
            # 检查学科数据
            subjects = data['subjects']
            if not isinstance(subjects, dict) or len(subjects) == 0:
                print("学科数据格式错误")
                return False
            
            # 验证学科和维度
            expected_subjects = [
                '语文', '数学', '英语', '物理', '化学', '生物',
                '历史', '地理', '政治', '音乐', '体育', '美术',
                '信息', '心理', '劳技', '通用', '其他'
            ]
            
            expected_dimensions = [
                '教学态度', '教学内容', '教学方法', '组织教学', '仪表语言',
                '学生参与', '作业情况', '辅导答疑', '准备出勤', '教学效果'
            ]
            
            for subject, dimensions in subjects.items():
                if subject not in expected_subjects:
                    print(f"未知学科: {subject}")
                    return False
                
                if not isinstance(dimensions, dict):
                    print(f"学科 {subject} 的维度数据格式错误")
                    return False
                
                for dimension, score in dimensions.items():
                    if dimension not in expected_dimensions:
                        print(f"学科 {subject} 包含未知维度: {dimension}")
                        return False
                    
                    if score is not None and score not in [5, 7, 9, 10]:
                        print(f"学科 {subject} 维度 {dimension} 的分数无效: {score}")
                        return False
            
            return True
            
        except Exception as e:
            print(f"数据验证出错: {str(e)}")
            return False
    
    def _save_data_directly(self, data):
        """直接保存数据到文件（内部方法）"""
        try:
            # 生成文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]
            grade = data['grade'].replace('年级', '')
            class_name = data['class'].replace('班', '')
            filename = f"evaluation_{grade}_{class_name}_{timestamp}.json"
            
            filepath = os.path.join(self.data_dir, filename)
            
            # 保存数据
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"数据已保存到: {filepath}")
            return True, f"数据已保存: {filename}"
            
        except Exception as e:
            print(f"保存数据失败: {str(e)}")
            return False, f"保存失败: {str(e)}"
    
    def save_data(self, data):
        """保存数据到文件（向后兼容方法）"""
        return self._save_data_directly(data)
    
    def get_status(self):
        """获取服务器状态"""
        return {
            'is_running': self.is_running,
            'port': self.port,
            'local_ip': self.get_local_ip(),
            'received_count': self.received_count,
            'data_dir': self.data_dir
        }
    
    def get_received_files(self):
        """获取已接收的文件列表"""
        if not os.path.exists(self.data_dir):
            return []
        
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
        
        return sorted(files, key=lambda x: x['modified'], reverse=True)


if __name__ == "__main__":
    # 命令行运行时的简单测试
    receiver = DataReceiver()
    
    print("启动数据接收服务...")
    success, message = receiver.start_server()
    
    if success:
        print(message)
        print("按 Ctrl+C 停止服务器")
        
        try:
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n正在停止服务器...")
            receiver.stop_server()
            print("服务器已停止")
    else:
        print(f"启动失败: {message}")