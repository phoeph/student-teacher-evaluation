#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web版管理员控制台界面（无GUI版本）
提供完整的交互式菜单，支持Web服务器功能
"""

import os
import sys
import time
import threading
from datetime import datetime

from web_server import WebServer
from data_analyzer import DataAnalyzer


class WebAdminConsole:
    def __init__(self):
        # 确保数据目录在admin目录下
        admin_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(admin_dir, "evaluation_data")
        
        self.web_server = WebServer(data_dir=data_dir)
        self.analyzer = DataAnalyzer(data_dir=data_dir)
        self.running = True
    
    def show_banner(self):
        """显示欢迎横幅"""
        print("=" * 70)
        print("     天津外国语大学静海团泊实验学校学生评教系统")
        print("                    Web版管理员控制台")
        print("       学生直接访问IP地址进行评价，无需安装任何文件")
        print("=" * 70)
        print(f"启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
    
    def show_menu(self):
        """显示主菜单"""
        print("\n📋 主菜单:")
        print("1. 启动Web服务器")
        print("2. 停止Web服务器")
        print("3. 查看服务器状态")
        print("4. 刷新数据统计")
        print("5. 导出数据报告")
        print("6. 打开数据目录")
        print("7. 系统帮助")
        print("0. 退出程序")
        print("-" * 50)
    
    def get_user_choice(self):
        """获取用户选择"""
        try:
            choice = input("请选择操作 (0-7): ").strip()
            return choice
        except (KeyboardInterrupt, EOFError):
            return "0"
    
    def start_server(self):
        """启动Web服务器"""
        print("\n🚀 启动Web服务器...")
        
        success, message = self.web_server.start_server()
        
        if success:
            print(f"✅ {message}")
            print(f"📋 请将上述地址告知学生，学生在浏览器中输入该地址即可直接进行评价")
            print(f"📊 实时统计: 已接收 {self.web_server.received_count} 份评价")
            
            # 启动状态监控
            self.start_status_monitor()
        else:
            print(f"❌ 启动失败: {message}")
    
    def stop_server(self):
        """停止Web服务器"""
        print("\n🛑 停止Web服务器...")
        
        success, message = self.web_server.stop_server()
        
        if success:
            print(f"✅ {message}")
            print(f"📊 最终统计: 共接收 {self.web_server.received_count} 份评价")
        else:
            print(f"❌ 停止失败: {message}")
    
    def show_server_status(self):
        """显示服务器状态"""
        print("\n📊 服务器状态:")
        print("-" * 40)
        
        status = self.web_server.get_status()
        
        print(f"运行状态: {'🟢 运行中' if status['is_running'] else '🔴 已停止'}")
        print(f"服务地址: http://{status['local_ip']}:{status['port']}")
        print(f"已接收数据: {status['received_count']} 份")
        print(f"数据目录: {status['data_dir']}")
        
        # 显示最近接收的文件
        files = self.web_server.get_received_files()
        if files:
            print(f"\n📁 最近接收的文件 (共{len(files)}个):")
            for i, file_info in enumerate(files[:5]):  # 只显示最近5个
                print(f"  {i+1}. {file_info['filename']} ({file_info['size']} bytes)")
        else:
            print("\n📁 暂无接收到的文件")
    
    def refresh_statistics(self):
        """刷新数据统计"""
        print("\n📈 刷新数据统计...")
        
        # 加载数据
        success, message = self.analyzer.load_all_data()
        if not success:
            print(f"❌ 加载数据失败: {message}")
            return
        
        print(f"✅ {message}")
        
        if not self.analyzer.raw_data:
            print("📊 暂无数据可分析")
            return
        
        # 计算统计
        success, message = self.analyzer.calculate_statistics()
        if not success:
            print(f"❌ 计算统计失败: {message}")
            return
        
        print(f"✅ {message}")
        
        # 显示统计结果
        self.show_statistics()
    
    def show_statistics(self):
        """显示统计信息"""
        stats = self.analyzer.get_statistics()
        
        if not stats:
            print("📊 暂无统计数据")
            return
        
        print("\n📊 数据统计结果:")
        print("=" * 50)
        
        # 基本统计
        summary = stats.get('summary', {})
        print(f"📝 总提交数: {summary.get('total_submissions', 0)} 份")
        
        # 按年级统计
        by_grade = summary.get('by_grade', {})
        if by_grade:
            print(f"\n📚 按年级统计:")
            for grade, count in by_grade.items():
                print(f"  {grade}: {count} 份")
        
        # 整体平均分
        overall = stats.get('overall', {})
        if 'all_scores' in overall:
            all_scores = overall['all_scores']
            print(f"\n🎯 整体评价:")
            print(f"  平均分: {all_scores['average']}")
            print(f"  最高分: {all_scores['max']}")
            print(f"  最低分: {all_scores['min']}")
            print(f"  评价总数: {all_scores['count']}")
        
        # 学科排名
        by_subject = stats.get('by_subject', {})
        if by_subject:
            print(f"\n🏆 学科平均分排名 (前10名):")
            
            subject_averages = []
            for subject, subject_stats in by_subject.items():
                if 'overall' in subject_stats:
                    avg = subject_stats['overall']['average']
                    count = subject_stats['overall']['total_evaluations']
                    subject_averages.append((subject, avg, count))
            
            # 按平均分排序
            subject_averages.sort(key=lambda x: x[1], reverse=True)
            
            for i, (subject, avg, count) in enumerate(subject_averages[:10], 1):
                print(f"  {i:2d}. {subject}: {avg} 分 ({count} 人评价)")
    
    def export_report(self):
        """导出数据报告"""
        print("\n📤 导出数据报告...")
        
        # 确保有统计数据
        if not self.analyzer.get_statistics():
            print("📊 正在计算统计数据...")
            success, message = self.analyzer.load_all_data()
            if success:
                success, message = self.analyzer.calculate_statistics()
            
            if not success:
                print(f"❌ 数据分析失败: {message}")
                return
        
        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 尝试导出Excel
        excel_file = f"evaluation_report_{timestamp}.xlsx"
        success, message = self.analyzer.export_to_excel(excel_file)
        
        if success:
            print(f"✅ {message}")
            
            # 询问是否生成HTML报告
            try:
                choice = input("\n是否同时生成HTML统计报告？(y/n): ").strip().lower()
                if choice in ['y', 'yes', '是']:
                    html_file = f"evaluation_report_{timestamp}.html"
                    html_success, html_message = self.analyzer.export_to_html(html_file)
                    if html_success:
                        print(f"✅ {html_message}")
                    else:
                        print(f"⚠️ HTML报告生成失败: {html_message}")
            except (KeyboardInterrupt, EOFError):
                pass
        else:
            print(f"❌ Excel导出失败: {message}")
            print("💡 请检查是否安装了openpyxl库: pip install openpyxl")
            print("💡 或检查文件是否被其他程序占用")
    
    def open_data_directory(self):
        """打开数据目录"""
        data_dir_path = os.path.abspath(self.web_server.data_dir)
        print(f"\n📁 数据目录: {data_dir_path}")
        
        if not os.path.exists(data_dir_path):
            os.makedirs(data_dir_path)
            print("✅ 已创建数据目录")
        
        try:
            # 在Finder中打开目录 (macOS)
            import subprocess
            subprocess.run(['open', data_dir_path], check=True)
            print("✅ 已在Finder中打开数据目录")
        except subprocess.CalledProcessError as e:
            print(f"❌ 打开目录失败: {str(e)}")
            print(f"💡 请手动打开目录: {data_dir_path}")
        except Exception as e:
            print(f"❌ 打开目录失败: {str(e)}")
            print(f"💡 请手动打开目录: {data_dir_path}")
            
            # 显示目录内容作为备选方案
            try:
                files = os.listdir(data_dir_path)
                if files:
                    print(f"\n📂 目录内容 ({len(files)} 个文件):")
                    for i, filename in enumerate(files[:10], 1):  # 只显示前10个
                        print(f"  {i}. {filename}")
                    if len(files) > 10:
                        print(f"  ... 还有 {len(files) - 10} 个文件")
                else:
                    print("\n📂 目录为空")
            except Exception:
                pass
    
    def show_help(self):
        """显示帮助信息"""
        print("\n📖 系统帮助:")
        print("=" * 60)
        print("🎯 Web版使用流程:")
        print("  1. 选择 '1' 启动Web服务器")
        print("  2. 记录显示的IP地址，告知学生")
        print("  3. 学生在浏览器中输入该地址直接进行评价")
        print("  4. 定期选择 '4' 查看统计数据")
        print("  5. 选择 '5' 导出最终报告")
        print()
        print("🌐 Web版特点:")
        print("  • 学生无需安装任何文件")
        print("  • 直接在浏览器中访问IP地址")
        print("  • 支持所有现代浏览器")
        print("  • 自动连接服务器，无需配置")
        print()
        print("🔧 功能说明:")
        print("  • Web服务器: 提供学生访问页面和数据接收")
        print("  • 实时统计: 按年级、班级、学科统计")
        print("  • 报告导出: Excel或HTML格式")
        print("  • 数据管理: 自动保存和备份")
        print()
        print("⚠️  注意事项:")
        print("  • 确保网络连通性")
        print("  • 定期备份数据")
        print("  • 服务器运行期间不要关闭程序")
        print("  • 学生访问地址: http://您的IP:18888")
        print()
        print("🆘 故障排除:")
        print("  • 端口被占用: 重启程序或更改端口")
        print("  • 学生无法连接: 检查防火墙设置")
        print("  • 数据丢失: 查看 evaluation_data 目录")
        print("  • 测试页面: http://您的IP:18888/web-test.html")
    
    def start_status_monitor(self):
        """启动状态监控线程"""
        def monitor():
            last_count = 0
            while self.running and self.web_server.is_running:
                current_count = self.web_server.received_count
                if current_count > last_count:
                    print(f"\n📨 新收到 {current_count - last_count} 份评价 (总计: {current_count})")
                    last_count = current_count
                time.sleep(5)  # 每5秒检查一次
        
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()
    
    def run(self):
        """运行控制台应用"""
        self.show_banner()
        
        try:
            while self.running:
                self.show_menu()
                choice = self.get_user_choice()
                
                if choice == '1':
                    self.start_server()
                elif choice == '2':
                    self.stop_server()
                elif choice == '3':
                    self.show_server_status()
                elif choice == '4':
                    self.refresh_statistics()
                elif choice == '5':
                    self.export_report()
                elif choice == '6':
                    self.open_data_directory()
                elif choice == '7':
                    self.show_help()
                elif choice == '0':
                    print("\n👋 正在退出...")
                    self.running = False
                    if self.web_server.is_running:
                        self.web_server.stop_server()
                    print("✅ 程序已退出")
                    break
                else:
                    print("❌ 无效选择，请重新输入")
                
                if choice != '0':
                    input("\n按回车键继续...")
                    
        except KeyboardInterrupt:
            print("\n\n👋 检测到 Ctrl+C，正在退出...")
            self.running = False
            if self.web_server.is_running:
                self.web_server.stop_server()
            print("✅ 程序已退出")


if __name__ == "__main__":
    console = WebAdminConsole()
    console.run()