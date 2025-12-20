#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
管理员GUI界面
提供图形化的数据接收和分析界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import json
from datetime import datetime
import os

from data_receiver import DataReceiver
from data_analyzer import DataAnalyzer


class AdminGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("天津外国语大学静海团泊实验学校学生评教系统 - 管理员端")
        self.root.geometry("800x600")
        
        # 组件实例
        self.receiver = DataReceiver()
        self.analyzer = DataAnalyzer()
        
        # 状态变量
        self.server_status = tk.StringVar(value="未启动")
        self.received_count = tk.StringVar(value="0")
        self.server_info = tk.StringVar(value="")
        
        # 创建界面
        self.create_widgets()
        
        # 启动状态更新线程
        self.start_status_update()
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="天津外国语大学静海团泊实验学校学生评教系统", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # 服务器控制区域
        self.create_server_control(main_frame, 1)
        
        # 数据统计区域
        self.create_statistics_area(main_frame, 2)
        
        # 数据管理区域
        self.create_data_management(main_frame, 3)
        
        # 状态栏
        self.create_status_bar(main_frame, 4)
    
    def create_server_control(self, parent, row):
        """创建服务器控制区域"""
        # 服务器控制框架
        server_frame = ttk.LabelFrame(parent, text="数据接收服务", padding="10")
        server_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        server_frame.columnconfigure(1, weight=1)
        
        # 服务器状态
        ttk.Label(server_frame, text="服务状态:").grid(row=0, column=0, sticky=tk.W)
        status_label = ttk.Label(server_frame, textvariable=self.server_status, 
                                font=('Arial', 10, 'bold'))
        status_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        # 服务器信息
        ttk.Label(server_frame, text="服务地址:").grid(row=1, column=0, sticky=tk.W)
        info_label = ttk.Label(server_frame, textvariable=self.server_info)
        info_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0))
        
        # 接收计数
        ttk.Label(server_frame, text="已接收:").grid(row=2, column=0, sticky=tk.W)
        count_label = ttk.Label(server_frame, textvariable=self.received_count,
                               font=('Arial', 10, 'bold'), foreground='blue')
        count_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0))
        
        # 控制按钮
        button_frame = ttk.Frame(server_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        self.start_btn = ttk.Button(button_frame, text="启动服务", 
                                   command=self.start_server)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.stop_btn = ttk.Button(button_frame, text="停止服务", 
                                  command=self.stop_server, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(button_frame, text="刷新状态", 
                  command=self.refresh_status).pack(side=tk.LEFT)
    
    def create_statistics_area(self, parent, row):
        """创建数据统计区域"""
        stats_frame = ttk.LabelFrame(parent, text="数据统计", padding="10")
        stats_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        stats_frame.columnconfigure(0, weight=1)
        
        # 统计信息显示区域
        self.stats_text = tk.Text(stats_frame, height=8, width=70)
        scrollbar = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=scrollbar.set)
        
        self.stats_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 统计按钮
        stats_button_frame = ttk.Frame(stats_frame)
        stats_button_frame.grid(row=1, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(stats_button_frame, text="刷新统计", 
                  command=self.refresh_statistics).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(stats_button_frame, text="导出Excel", 
                  command=self.export_excel).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(stats_button_frame, text="清空显示", 
                  command=self.clear_statistics).pack(side=tk.LEFT)
    
    def create_data_management(self, parent, row):
        """创建数据管理区域"""
        data_frame = ttk.LabelFrame(parent, text="数据管理", padding="10")
        data_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        button_frame = ttk.Frame(data_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="打开数据目录", 
                  command=self.open_data_directory).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(button_frame, text="导入备份文件", 
                  command=self.import_backup).pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(button_frame, text="备份所有数据", 
                  command=self.backup_all_data).pack(side=tk.LEFT)
    
    def create_status_bar(self, parent, row):
        """创建状态栏"""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.status_text = tk.StringVar(value="就绪")
        ttk.Label(status_frame, textvariable=self.status_text, 
                 relief=tk.SUNKEN, anchor=tk.W).pack(fill=tk.X)
    
    def start_server(self):
        """启动服务器"""
        try:
            success, message = self.receiver.start_server()
            
            if success:
                self.server_status.set("运行中")
                self.server_info.set(message.split(": ")[1])  # 提取地址部分
                self.start_btn.config(state=tk.DISABLED)
                self.stop_btn.config(state=tk.NORMAL)
                self.status_text.set("数据接收服务已启动")
                messagebox.showinfo("成功", message)
            else:
                messagebox.showerror("错误", message)
                
        except Exception as e:
            messagebox.showerror("错误", f"启动服务失败: {str(e)}")
    
    def stop_server(self):
        """停止服务器"""
        try:
            success, message = self.receiver.stop_server()
            
            if success:
                self.server_status.set("已停止")
                self.server_info.set("")
                self.start_btn.config(state=tk.NORMAL)
                self.stop_btn.config(state=tk.DISABLED)
                self.status_text.set("数据接收服务已停止")
                messagebox.showinfo("成功", message)
            else:
                messagebox.showerror("错误", message)
                
        except Exception as e:
            messagebox.showerror("错误", f"停止服务失败: {str(e)}")
    
    def refresh_status(self):
        """刷新服务器状态"""
        status = self.receiver.get_status()
        
        if status['is_running']:
            self.server_status.set("运行中")
            self.server_info.set(f"http://{status['local_ip']}:{status['port']}")
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
        else:
            self.server_status.set("未启动")
            self.server_info.set("")
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
        
        self.received_count.set(str(status['received_count']))
    
    def refresh_statistics(self):
        """刷新统计信息"""
        try:
            self.status_text.set("正在加载数据...")
            
            # 在后台线程中执行数据分析
            def analyze_data():
                success, message = self.analyzer.load_all_data()
                
                if success and self.analyzer.raw_data:
                    success, message = self.analyzer.calculate_statistics()
                    
                    if success:
                        # 在主线程中更新界面
                        self.root.after(0, self.display_statistics)
                    else:
                        self.root.after(0, lambda: self.status_text.set(f"分析失败: {message}"))
                else:
                    self.root.after(0, lambda: self.status_text.set("没有数据可分析"))
            
            threading.Thread(target=analyze_data, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("错误", f"刷新统计失败: {str(e)}")
            self.status_text.set("刷新统计失败")
    
    def display_statistics(self):
        """显示统计信息"""
        try:
            stats = self.analyzer.get_statistics()
            
            # 清空文本区域
            self.stats_text.delete(1.0, tk.END)
            
            # 显示汇总信息
            summary = stats['summary']
            self.stats_text.insert(tk.END, f"=== 评价数据统计汇总 ===\n")
            self.stats_text.insert(tk.END, f"统计时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            self.stats_text.insert(tk.END, f"总提交数: {summary['total_submissions']} 份\n\n")
            
            # 按年级统计
            self.stats_text.insert(tk.END, "按年级统计:\n")
            for grade, count in summary['by_grade'].items():
                self.stats_text.insert(tk.END, f"  {grade}: {count} 份\n")
            
            # 整体平均分
            if 'overall' in stats and 'all_scores' in stats['overall']:
                overall = stats['overall']['all_scores']
                self.stats_text.insert(tk.END, f"\n整体统计:\n")
                self.stats_text.insert(tk.END, f"  平均分: {overall['average']}\n")
                self.stats_text.insert(tk.END, f"  最高分: {overall['max']}\n")
                self.stats_text.insert(tk.END, f"  最低分: {overall['min']}\n")
                self.stats_text.insert(tk.END, f"  评价总数: {overall['count']}\n")
            
            # 学科平均分排名
            if 'by_subject' in stats:
                self.stats_text.insert(tk.END, f"\n学科平均分排名:\n")
                
                subject_averages = []
                for subject, subject_stats in stats['by_subject'].items():
                    if 'overall' in subject_stats:
                        avg = subject_stats['overall']['average']
                        count = subject_stats['overall']['total_evaluations']
                        subject_averages.append((subject, avg, count))
                
                # 按平均分排序
                subject_averages.sort(key=lambda x: x[1], reverse=True)
                
                for i, (subject, avg, count) in enumerate(subject_averages[:10], 1):
                    self.stats_text.insert(tk.END, f"  {i:2d}. {subject}: {avg} 分 ({count} 人评价)\n")
            
            self.status_text.set("统计信息已更新")
            
        except Exception as e:
            messagebox.showerror("错误", f"显示统计失败: {str(e)}")
            self.status_text.set("显示统计失败")
    
    def export_excel(self):
        """导出Excel文件"""
        try:
            # 选择保存路径
            filename = filedialog.asksaveasfilename(
                title="保存Excel文件",
                defaultextension=".xlsx",
                filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")],
                initialfile=f"evaluation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            )
            
            if filename:
                self.status_text.set("正在导出Excel文件...")
                
                # 确保有统计数据
                if not self.analyzer.get_statistics():
                    success, message = self.analyzer.load_all_data()
                    if success:
                        success, message = self.analyzer.calculate_statistics()
                    
                    if not success:
                        messagebox.showerror("错误", f"数据分析失败: {message}")
                        return
                
                # 导出Excel
                success, message = self.analyzer.export_to_excel(filename)
                
                if success:
                    messagebox.showinfo("成功", message)
                    self.status_text.set("Excel文件导出成功")
                else:
                    messagebox.showerror("错误", message)
                    self.status_text.set("Excel文件导出失败")
                    
        except Exception as e:
            messagebox.showerror("错误", f"导出Excel失败: {str(e)}")
            self.status_text.set("导出Excel失败")
    
    def clear_statistics(self):
        """清空统计显示"""
        self.stats_text.delete(1.0, tk.END)
        self.status_text.set("统计显示已清空")
    
    def open_data_directory(self):
        """打开数据目录"""
        try:
            data_dir = self.receiver.data_dir
            
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)
            
            # 跨平台打开目录
            import platform
            system = platform.system()
            
            if system == "Windows":
                os.system(f'explorer "{data_dir}"')
            elif system == "Darwin":  # macOS
                os.system(f'open "{data_dir}"')
            else:  # Linux
                os.system(f'xdg-open "{data_dir}"')
            
        except Exception as e:
            messagebox.showerror("错误", f"打开数据目录失败: {str(e)}")
    
    def import_backup(self):
        """导入备份文件"""
        try:
            filenames = filedialog.askopenfilenames(
                title="选择备份文件",
                filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
            )
            
            if filenames:
                imported_count = 0
                
                for filename in filenames:
                    try:
                        # 读取备份文件
                        with open(filename, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        
                        # 验证并保存数据
                        success, message = self.receiver.handle_submission(data)
                        
                        if success:
                            imported_count += 1
                        else:
                            print(f"导入文件 {filename} 失败: {message}")
                            
                    except Exception as e:
                        print(f"处理文件 {filename} 时出错: {str(e)}")
                        continue
                
                messagebox.showinfo("完成", f"成功导入 {imported_count} 个文件")
                self.refresh_status()  # 更新接收计数
                
        except Exception as e:
            messagebox.showerror("错误", f"导入备份失败: {str(e)}")
    
    def backup_all_data(self):
        """备份所有数据"""
        try:
            # 选择备份目录
            backup_dir = filedialog.askdirectory(title="选择备份目录")
            
            if backup_dir:
                data_dir = self.receiver.data_dir
                
                if not os.path.exists(data_dir):
                    messagebox.showwarning("警告", "数据目录不存在")
                    return
                
                # 创建备份子目录
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_subdir = os.path.join(backup_dir, f"evaluation_backup_{timestamp}")
                os.makedirs(backup_subdir, exist_ok=True)
                
                # 复制所有JSON文件
                import shutil
                copied_count = 0
                
                for filename in os.listdir(data_dir):
                    if filename.endswith('.json'):
                        src = os.path.join(data_dir, filename)
                        dst = os.path.join(backup_subdir, filename)
                        shutil.copy2(src, dst)
                        copied_count += 1
                
                messagebox.showinfo("完成", f"已备份 {copied_count} 个文件到:\n{backup_subdir}")
                
        except Exception as e:
            messagebox.showerror("错误", f"备份数据失败: {str(e)}")
    
    def start_status_update(self):
        """启动状态更新线程"""
        def update_status():
            while True:
                try:
                    # 更新接收计数
                    self.received_count.set(str(self.receiver.received_count))
                    
                    # 每秒更新一次
                    import time
                    time.sleep(1)
                    
                except Exception:
                    break
        
        status_thread = threading.Thread(target=update_status, daemon=True)
        status_thread.start()
    
    def run(self):
        """运行GUI应用"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.stop_server()


if __name__ == "__main__":
    app = AdminGUI()
    app.run()