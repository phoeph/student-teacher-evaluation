#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析器
负责分析和汇总评价数据
"""

import json
import os
from collections import defaultdict
from datetime import datetime
import statistics


class DataAnalyzer:
    def __init__(self, data_dir="evaluation_data"):
        self.data_dir = data_dir
        self.raw_data = []
        self.statistics = {}
        
        # 学科分组配置
        self.subject_groups = {
            '主要学科': ['语文', '数学', '英语'],
            '理科': ['物理', '化学', '生物'],
            '文科': ['历史', '地理', '政治'],
            '艺体': ['音乐', '体育', '美术'],
            '其他': ['信息', '心理', '劳技', '通用', '其他']
        }
        
        # 评价维度
        self.dimensions = [
            '教学态度', '教学内容', '教学方法', '组织教学', '仪表语言',
            '学生参与', '作业情况', '辅导答疑', '准备出勤', '教学效果'
        ]
        
        # 分数到等级的映射
        self.score_to_grade = {10: 'A', 9: 'B', 7: 'C', 5: 'D'}
    
    def load_all_data(self):
        """加载所有评价数据"""
        self.raw_data = []
        
        if not os.path.exists(self.data_dir):
            return False, "数据目录不存在"
        
        try:
            files = [f for f in os.listdir(self.data_dir) if f.endswith('.json')]
            
            # 按文件修改时间排序，确保按时间顺序处理
            files_with_time = []
            for filename in files:
                filepath = os.path.join(self.data_dir, filename)
                try:
                    mtime = os.path.getmtime(filepath)
                    files_with_time.append((filename, mtime))
                except:
                    files_with_time.append((filename, 0))
            
            # 按修改时间排序（最新的在后面）
            files_with_time.sort(key=lambda x: x[1])
            sorted_files = [f[0] for f in files_with_time]
            
            print(f"找到 {len(sorted_files)} 个数据文件:")
            for filename in sorted_files:
                print(f"  - {filename}")
            
            for filename in sorted_files:
                filepath = os.path.join(self.data_dir, filename)
                
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        self.raw_data.append(data)
                        print(f"✅ 成功加载: {filename}")
                except Exception as e:
                    print(f"❌ 读取文件 {filename} 失败: {str(e)}")
                    continue
            
            return True, f"成功加载 {len(self.raw_data)} 份评价数据"
            
        except Exception as e:
            return False, f"加载数据失败: {str(e)}"
    
    def calculate_statistics(self):
        """计算统计数据"""
        if not self.raw_data:
            return False, "没有数据可分析"
        
        try:
            # 按年级、班级、学科分组统计
            grouped_data = self.group_by_grade_class_subject()
            
            # 计算各维度统计
            self.statistics = {
                'summary': self._calculate_summary(),
                'by_grade': {},
                'by_subject': {},
                'overall': {}
            }
            
            # 按年级统计
            for grade in grouped_data:
                self.statistics['by_grade'][grade] = {}
                
                for class_name in grouped_data[grade]:
                    self.statistics['by_grade'][grade][class_name] = {}
                    
                    for subject in grouped_data[grade][class_name]:
                        subject_data = grouped_data[grade][class_name][subject]
                        self.statistics['by_grade'][grade][class_name][subject] = \
                            self._calculate_subject_statistics(subject_data)
            
            # 按学科统计（跨年级班级）
            subject_all_data = defaultdict(list)
            for data in self.raw_data:
                evaluations = data.get('evaluations', data.get('subjects', {}))
                for subject, dimensions in evaluations.items():
                    subject_all_data[subject].append(dimensions)
            
            for subject, all_dimensions in subject_all_data.items():
                self.statistics['by_subject'][subject] = \
                    self._calculate_subject_statistics(all_dimensions)
            
            # 整体统计
            self.statistics['overall'] = self._calculate_overall_statistics()
            
            return True, "统计计算完成"
            
        except Exception as e:
            return False, f"统计计算失败: {str(e)}"
    
    def group_by_grade_class_subject(self):
        """按年级、班级、学科分组数据"""
        grouped = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        
        for data in self.raw_data:
            grade = data['grade']
            class_name = data['class']
            
            evaluations = data.get('evaluations', data.get('subjects', {}))
            for subject, dimensions in evaluations.items():
                grouped[grade][class_name][subject].append(dimensions)
        
        return grouped
    
    def _calculate_summary(self):
        """计算总体摘要"""
        summary = {
            'total_submissions': len(self.raw_data),
            'by_grade': defaultdict(int),
            'by_class': defaultdict(lambda: defaultdict(int)),
            'submission_dates': []
        }
        
        for data in self.raw_data:
            grade = data['grade']
            class_name = data['class']
            
            summary['by_grade'][grade] += 1
            summary['by_class'][grade][class_name] += 1
            
            if 'timestamp' in data:
                summary['submission_dates'].append(data['timestamp'])
        
        return dict(summary)
    
    def _calculate_subject_statistics(self, dimensions_list):
        """计算单个学科的统计数据"""
        if not dimensions_list:
            return {}
        
        stats = {}
        
        for dimension in self.dimensions:
            scores = []
            grade_distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
            
            for dimensions in dimensions_list:
                if dimension in dimensions and dimensions[dimension] is not None:
                    score = dimensions[dimension]
                    scores.append(score)
                    
                    grade = self.score_to_grade.get(score, 'Unknown')
                    if grade in grade_distribution:
                        grade_distribution[grade] += 1
            
            if scores:
                stats[dimension] = {
                    'count': len(scores),
                    'average': round(statistics.mean(scores), 2),
                    'median': statistics.median(scores),
                    'min': min(scores),
                    'max': max(scores),
                    'distribution': grade_distribution,
                    'completion_rate': len(scores) / len(dimensions_list)
                }
            else:
                stats[dimension] = {
                    'count': 0,
                    'average': 0,
                    'median': 0,
                    'min': 0,
                    'max': 0,
                    'distribution': grade_distribution,
                    'completion_rate': 0
                }
        
        # 计算学科整体平均分
        all_scores = []
        total_people = len(dimensions_list)  # 实际评价人数
        
        for dimension_stats in stats.values():
            if dimension_stats['count'] > 0:
                # 使用维度平均分计算学科平均分
                all_scores.append(dimension_stats['average'])
        
        if all_scores:
            stats['overall'] = {
                'average': round(statistics.mean(all_scores), 2),
                'total_evaluations': total_people  # 使用实际人数而不是维度总数
            }
        else:
            stats['overall'] = {'average': 0, 'total_evaluations': 0}
        
        return stats
    
    def _calculate_overall_statistics(self):
        """计算整体统计数据"""
        all_scores = []
        dimension_averages = defaultdict(list)
        
        for data in self.raw_data:
            evaluations = data.get('evaluations', data.get('subjects', {}))
            for subject, dimensions in evaluations.items():
                for dimension, score in dimensions.items():
                    if score is not None:
                        all_scores.append(score)
                        dimension_averages[dimension].append(score)
        
        overall_stats = {}
        
        if all_scores:
            overall_stats['all_scores'] = {
                'count': len(all_scores),
                'average': round(statistics.mean(all_scores), 2),
                'median': statistics.median(all_scores),
                'min': min(all_scores),
                'max': max(all_scores)
            }
        
        # 各维度的整体平均
        overall_stats['by_dimension'] = {}
        for dimension, scores in dimension_averages.items():
            if scores:
                overall_stats['by_dimension'][dimension] = {
                    'count': len(scores),
                    'average': round(statistics.mean(scores), 2),
                    'median': statistics.median(scores)
                }
        
        return overall_stats
    
    def export_to_excel(self, output_path):
        """导出数据到Excel文件"""
        try:
            import openpyxl
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            from openpyxl.utils import get_column_letter
            
        except ImportError:
            # 如果没有openpyxl，导出为JSON格式
            return self.export_to_json(output_path.replace('.xlsx', '.json'))
        
        try:
            # 创建工作簿
            wb = openpyxl.Workbook()
            
            # 删除默认工作表
            wb.remove(wb.active)
            
            # 创建汇总表
            self._create_summary_sheet(wb)
            
            # 创建各年级明细表（新增）
            self._create_grade_detail_sheets(wb)
            
            # 创建各年级班级详细表
            self._create_detailed_sheets(wb)
            
            # 创建学科对比表
            self._create_subject_comparison_sheet(wb)
            
            # 保存文件
            wb.save(output_path)
            
            return True, f"Excel文件已导出: {output_path}"
            
        except Exception as e:
            return False, f"导出Excel失败: {str(e)}"
    
    def _create_summary_sheet(self, wb):
        """创建汇总表"""
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        
        ws = wb.create_sheet("汇总统计")
        
        # 设置标题
        ws['A1'] = "学生评教数据汇总统计"
        ws['A1'].font = Font(size=16, bold=True, color="FFFFFF")
        ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
        ws.merge_cells('A1:F1')
        ws.row_dimensions[1].height = 30
        
        # 基本信息
        row = 3
        ws[f'A{row}'] = "统计时间:"
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        row += 1
        ws[f'A{row}'] = "总提交数:"
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'] = self.statistics['summary']['total_submissions']
        
        # 按年级统计
        row += 2
        ws[f'A{row}'] = "按年级统计"
        ws[f'A{row}'].font = Font(bold=True, size=12)
        ws[f'A{row}'].fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
        
        row += 1
        for grade, count in self.statistics['summary']['by_grade'].items():
            ws[f'A{row}'] = grade
            ws[f'B{row}'] = f"{count} 份"
            row += 1
        
        # 整体平均分
        if 'overall' in self.statistics and 'all_scores' in self.statistics['overall']:
            row += 1
            ws[f'A{row}'] = "整体平均分:"
            ws[f'A{row}'].font = Font(bold=True)
            ws[f'B{row}'] = self.statistics['overall']['all_scores']['average']
        
        # 设置列宽
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 25
    
    def _create_grade_detail_sheets(self, wb):
        """创建各年级明细表（纵向展开：每行一个学科评价）"""
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        from openpyxl.utils import get_column_letter
        
        # 从实际数据中获取所有出现过的学科
        all_subjects_in_data = set()
        for data in self.raw_data:
            evaluations = data.get('evaluations', data.get('subjects', {}))
            all_subjects_in_data.update(evaluations.keys())
        
        all_subjects = sorted(list(all_subjects_in_data))
        print(f"Excel明细表 - 实际数据中的学科: {all_subjects}")
        
        for grade in self.statistics['summary']['by_grade'].keys():
            ws = wb.create_sheet(f"{grade}明细")
            
            # 创建表头：年级 | 班级 | 提交时间 | 学科 | 10个维度
            headers = ['年级', '班级', '提交时间', '学科'] + self.dimensions
            
            # 设置表头样式
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
            
            # 数据行
            row = 2
            data_count = 0
            
            for data in self.raw_data:
                if data['grade'] == grade:
                    data_count += 1
                    # 格式化提交时间 - 支持多种时间戳格式
                    timestamp = data.get('timestamp') or data.get('received_at') or data.get('server_timestamp', '')
                    if timestamp:
                        try:
                            from datetime import datetime
                            # 处理不同的时间格式
                            if 'T' in timestamp:
                                # ISO格式: 2025-12-21T09:19:06.700445
                                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
                            elif '_' in timestamp:
                                # 服务器时间戳格式: 20251221_091906
                                dt = datetime.strptime(timestamp, '%Y%m%d_%H%M%S')
                                formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
                            else:
                                # 其他格式，尝试直接解析
                                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                                formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
                        except Exception as e:
                            # 如果解析失败，使用原始时间戳
                            formatted_time = str(timestamp)
                    else:
                        formatted_time = '未知'
                    
                    # 获取评价数据 - 兼容不同的数据格式
                    evaluations = data.get('evaluations', data.get('subjects', {}))
                    
                    # 为每个实际存在的学科创建一行
                    for subject in all_subjects:
                        if subject in evaluations:
                            # 基本信息
                            ws.cell(row=row, column=1, value=data['grade'])
                            ws.cell(row=row, column=2, value=data['class'])
                            ws.cell(row=row, column=3, value=formatted_time)
                            ws.cell(row=row, column=4, value=subject)
                            
                            # 填入该学科的10个维度分数
                            for col, dimension in enumerate(self.dimensions, 5):
                                if dimension in evaluations[subject]:
                                    score = evaluations[subject][dimension]
                                    if score is not None:
                                        ws.cell(row=row, column=col, value=score)
                                    else:
                                        ws.cell(row=row, column=col, value='未答')
                                else:
                                    ws.cell(row=row, column=col, value='未评价')
                            
                            # 设置数据行样式
                            for c in range(1, len(headers) + 1):
                                cell = ws.cell(row=row, column=c)
                                cell.border = Border(
                                    left=Side(style='thin'),
                                    right=Side(style='thin'),
                                    top=Side(style='thin'),
                                    bottom=Side(style='thin')
                                )
                                if row % 2 == 0:
                                    cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
                            
                            row += 1
            
            print(f"Excel明细表 - {grade}: 处理了{data_count}份数据，生成了{row-2}行记录")
            
            # 设置列宽
            ws.column_dimensions['A'].width = 12  # 年级
            ws.column_dimensions['B'].width = 12  # 班级
            ws.column_dimensions['C'].width = 20  # 提交时间
            ws.column_dimensions['D'].width = 12  # 学科
            # 为10个维度列设置宽度
            for i in range(5, len(headers) + 1):
                ws.column_dimensions[get_column_letter(i)].width = 10
            for i in range(5, len(headers) + 1):
                ws.column_dimensions[get_column_letter(i)].width = 10
    
    def _create_detailed_sheets(self, wb):
        """创建详细统计表"""
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        from openpyxl.utils import get_column_letter
        
        for grade in self.statistics['by_grade']:
            ws = wb.create_sheet(f"{grade}统计")
            
            # 表头
            headers = ['班级', '学科'] + self.dimensions + ['学科平均分', '评价人数']
            
            # 设置表头样式
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
            
            row = 2
            for class_name in self.statistics['by_grade'][grade]:
                for subject in self.statistics['by_grade'][grade][class_name]:
                    subject_stats = self.statistics['by_grade'][grade][class_name][subject]
                    
                    ws.cell(row=row, column=1, value=class_name)
                    ws.cell(row=row, column=2, value=subject)
                    
                    col = 3
                    for dimension in self.dimensions:
                        if dimension in subject_stats:
                            avg = subject_stats[dimension]['average']
                            ws.cell(row=row, column=col, value=avg)
                        col += 1
                    
                    # 学科平均分和评价人数
                    if 'overall' in subject_stats:
                        ws.cell(row=row, column=col, value=subject_stats['overall']['average'])
                        ws.cell(row=row, column=col+1, value=subject_stats['overall']['total_evaluations'])
                    
                    # 设置数据行样式
                    for c in range(1, col+2):
                        cell = ws.cell(row=row, column=c)
                        cell.border = Border(
                            left=Side(style='thin'),
                            right=Side(style='thin'),
                            top=Side(style='thin'),
                            bottom=Side(style='thin')
                        )
                        if row % 2 == 0:
                            cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
                    
                    row += 1
            
            # 设置列宽
            for i in range(1, len(headers) + 1):
                ws.column_dimensions[get_column_letter(i)].width = 12
    
    def _create_subject_comparison_sheet(self, wb):
        """创建学科对比表"""
        from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
        from openpyxl.utils import get_column_letter
        
        ws = wb.create_sheet("学科对比")
        
        # 表头
        headers = ['学科'] + self.dimensions + ['学科平均分', '评价人数']
        
        # 设置表头样式
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="E74C3C", end_color="E74C3C", fill_type="solid")
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
        
        row = 2
        for subject in sorted(self.statistics['by_subject'].keys()):
            subject_stats = self.statistics['by_subject'][subject]
            
            ws.cell(row=row, column=1, value=subject)
            
            col = 2
            for dimension in self.dimensions:
                if dimension in subject_stats:
                    avg = subject_stats[dimension]['average']
                    ws.cell(row=row, column=col, value=avg)
                col += 1
            
            # 学科平均分和评价人数
            if 'overall' in subject_stats:
                ws.cell(row=row, column=col, value=subject_stats['overall']['average'])
                ws.cell(row=row, column=col+1, value=subject_stats['overall']['total_evaluations'])
            
            # 设置数据行样式
            for c in range(1, col+2):
                cell = ws.cell(row=row, column=c)
                cell.border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                if row % 2 == 0:
                    cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
            
            row += 1
        
        # 设置列宽
        for i in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(i)].width = 12
    
    def export_to_json(self, output_path):
        """导出数据到JSON文件（备用方案）"""
        try:
            export_data = {
                'export_time': datetime.now().isoformat(),
                'summary': self.statistics.get('summary', {}),
                'by_grade': self.statistics.get('by_grade', {}),
                'by_subject': self.statistics.get('by_subject', {}),
                'overall': self.statistics.get('overall', {}),
                'raw_data': self.raw_data
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            return True, f"数据已导出为JSON格式: {output_path}"
            
        except Exception as e:
            return False, f"导出JSON失败: {str(e)}"
    
    def export_backup_data(self, output_dir):
        """导出备份数据"""
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # 创建汇总文件
            summary_file = os.path.join(output_dir, 'summary.json')
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(self.statistics, f, ensure_ascii=False, indent=2)
            
            # 复制原始数据文件
            if os.path.exists(self.data_dir):
                import shutil
                for filename in os.listdir(self.data_dir):
                    if filename.endswith('.json'):
                        src = os.path.join(self.data_dir, filename)
                        dst = os.path.join(output_dir, filename)
                        shutil.copy2(src, dst)
            
            return True, f"备份数据已导出到: {output_dir}"
            
        except Exception as e:
            return False, f"导出备份失败: {str(e)}"
    
    def get_statistics(self):
        """获取统计数据"""
        return self.statistics
    
    def get_raw_data(self):
        """获取原始数据"""
        return self.raw_data
    
    def export_to_html(self, output_path):
        """导出HTML统计报告（汇总统计，不包含明细）"""
        try:
            html_content = self._generate_html_report()
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            return True, f"HTML报告已导出: {output_path}"
            
        except Exception as e:
            return False, f"导出HTML失败: {str(e)}"
    
    def _generate_html_report(self):
        """生成HTML报告内容"""
        stats = self.statistics
        
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>学生评教系统 - 统计报告</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #4472C4, #70AD47);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            font-weight: 300;
        }}
        
        .header .subtitle {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 30px;
            margin-bottom: 40px;
        }}
        
        .stat-card {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 25px;
            border-left: 5px solid #4472C4;
            transition: transform 0.3s ease;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        }}
        
        .stat-card h3 {{
            color: #4472C4;
            margin-bottom: 15px;
            font-size: 1.3em;
        }}
        
        .stat-value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
        }}
        
        .stat-label {{
            color: #6c757d;
            font-size: 0.9em;
        }}
        
        .section {{
            margin-bottom: 40px;
        }}
        
        .section h2 {{
            color: #2c3e50;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e9ecef;
            font-size: 1.8em;
        }}
        
        .grade-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .grade-card {{
            background: white;
            border: 2px solid #e9ecef;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            transition: all 0.3s ease;
        }}
        
        .grade-card:hover {{
            border-color: #4472C4;
            transform: translateY(-3px);
        }}
        
        .grade-name {{
            font-size: 1.2em;
            font-weight: bold;
            color: #4472C4;
            margin-bottom: 10px;
        }}
        
        .grade-count {{
            font-size: 2em;
            font-weight: bold;
            color: #28a745;
        }}
        
        .subject-ranking {{
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        }}
        
        .ranking-header {{
            background: #4472C4;
            color: white;
            padding: 20px;
            font-size: 1.3em;
            font-weight: bold;
        }}
        
        .ranking-list {{
            padding: 0;
        }}
        
        .ranking-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 20px;
            border-bottom: 1px solid #e9ecef;
            transition: background-color 0.3s ease;
        }}
        
        .ranking-item:hover {{
            background-color: #f8f9fa;
        }}
        
        .ranking-item:last-child {{
            border-bottom: none;
        }}
        
        .rank-number {{
            background: #4472C4;
            color: white;
            width: 30px;
            height: 30px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            margin-right: 15px;
        }}
        
        .rank-number.top3 {{
            background: #FFD700;
            color: #333;
        }}
        
        .subject-info {{
            flex: 1;
            display: flex;
            align-items: center;
        }}
        
        .subject-name {{
            font-weight: bold;
            color: #2c3e50;
            margin-right: 10px;
        }}
        
        .subject-score {{
            font-size: 1.2em;
            font-weight: bold;
            color: #28a745;
            margin-right: 10px;
        }}
        
        .subject-count {{
            color: #6c757d;
            font-size: 0.9em;
        }}
        
        .class-summary {{
            margin-bottom: 30px;
        }}
        
        .class-list {{
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
            margin-bottom: 30px;
        }}
        
        .top-rankings {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 30px;
            margin-bottom: 40px;
        }}
        
        .teacher-rankings {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 30px;
            margin-bottom: 40px;
        }}
        
        .grade-top5, .class-teacher-top5 {{
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
        }}
        
        .grade-top5 h3, .class-teacher-top5 h3 {{
            background: #28a745;
            color: white;
            padding: 15px 20px;
            margin: 0;
            font-size: 1.1em;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #6c757d;
            border-top: 1px solid #e9ecef;
        }}
        
        .progress-bar {{
            width: 100%;
            height: 8px;
            background: #e9ecef;
            border-radius: 4px;
            overflow: hidden;
            margin: 10px 0;
        }}
        
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #4472C4, #28a745);
            border-radius: 4px;
        }}
        
        @media (max-width: 768px) {{
            .stats-grid {{
                grid-template-columns: 1fr;
            }}
            
            .grade-stats {{
                grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            }}
            
            .header h1 {{
                font-size: 2em;
            }}
            
            .content {{
                padding: 20px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 学生评教系统统计报告</h1>
            <div class="subtitle">生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}</div>
        </div>
        
        <div class="content">
            <!-- 基本统计 -->
            <div class="stats-grid">
                <div class="stat-card">
                    <h3>📝 总提交数</h3>
                    <div class="stat-value">{stats.get('summary', {}).get('total_submissions', 0)}</div>
                    <div class="stat-label">份评价表</div>
                </div>
                
                <div class="stat-card">
                    <h3>📝 总提交数</h3>
                    <div class="stat-value">{stats.get('summary', {}).get('total_submissions', 0)}</div>
                    <div class="stat-label">份评价表</div>
                </div>
                
                <div class="stat-card">
                    <h3>🎯 整体平均分</h3>
                    <div class="stat-value">{stats.get('overall', {}).get('all_scores', {}).get('average', 0)}</div>
                    <div class="stat-label">满分10分</div>
                </div>
            </div>
            
            <!-- 按年级统计 -->
            <div class="section">
                <h2>📚 年级评价汇总</h2>
                <div class="grade-stats">
                    {self._generate_grade_stats_html(stats)}
                </div>
            </div>
            
            <!-- 班级评价汇总 -->
            <div class="section">
                <h2>🏫 班级评价汇总</h2>
                <div class="class-summary">
                    {self._generate_class_summary_html(stats)}
                </div>
            </div>
            
            <!-- 年级中班级评价TOP5 -->
            <div class="section">
                <h2>🥇 年级班级评价TOP5</h2>
                <div class="top-rankings">
                    {self._generate_grade_class_top5_html(stats)}
                </div>
            </div>
            
            <!-- 班级中学科评价TOP5 -->
            <div class="section">
                <h2>📚 班级学科评价TOP5</h2>
                <div class="teacher-rankings">
                    {self._generate_class_subject_top5_html(stats)}
                </div>
            </div>
            
            <!-- 学科排名 -->
            <div class="section">
                <h2>🏆 学科平均分排名</h2>
                <div class="subject-ranking">
                    <div class="ranking-header">
                        学科评价排行榜 (按平均分排序)
                    </div>
                    <div class="ranking-list">
                        {self._generate_subject_ranking_html(stats)}
                    </div>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <p>📈 学生评教系统 v1.2.0 | 数据统计报告</p>
            <p>本报告基于 {stats.get('summary', {}).get('total_submissions', 0)} 份学生评价数据生成</p>
        </div>
    </div>
</body>
</html>
        """
        
        return html
    
    def _generate_grade_stats_html(self, stats):
        """生成年级统计HTML - 包含平均分"""
        html = ""
        by_grade_stats = stats.get('by_grade', {})
        
        # 计算每个年级的平均分
        grade_averages = []
        for grade, classes in by_grade_stats.items():
            all_scores = []
            submission_count = 0
            
            for class_name, subjects in classes.items():
                submission_count += 1
                for subject, subject_stats in subjects.items():
                    if 'overall' in subject_stats:
                        all_scores.append(subject_stats['overall']['average'])
            
            if all_scores:
                avg_score = round(sum(all_scores) / len(all_scores), 2)
                grade_averages.append((grade, submission_count, avg_score))
        
        # 按年级名称排序
        grade_averages.sort(key=lambda x: x[0])
        
        for grade, count, avg in grade_averages:
            html += f"""
                <div class="grade-card">
                    <div class="grade-name">{grade}</div>
                    <div class="grade-count">{avg}</div>
                    <div class="stat-label">平均分 ({count} 份评价)</div>
                </div>
            """
        
        return html
    
    def _generate_subject_ranking_html(self, stats):
        """生成学科排名HTML"""
        html = ""
        by_subject = stats.get('by_subject', {})
        
        # 按平均分排序
        subject_averages = []
        for subject, subject_stats in by_subject.items():
            if 'overall' in subject_stats:
                avg = subject_stats['overall']['average']
                count = subject_stats['overall']['total_evaluations']
                subject_averages.append((subject, avg, count))
        
        subject_averages.sort(key=lambda x: x[1], reverse=True)
        
        for i, (subject, avg, count) in enumerate(subject_averages, 1):
            rank_class = "top3" if i <= 3 else ""
            
            html += f"""
                <div class="ranking-item">
                    <div class="rank-number {rank_class}">{i}</div>
                    <div class="subject-info">
                        <div class="subject-name">{subject}</div>
                    </div>
                    <div>
                        <span class="subject-score">{avg} 分</span>
                        <span class="subject-count">({count} 人评价)</span>
                    </div>
                </div>
            """
        
        return html
    
    def _generate_class_summary_html(self, stats):
        """生成班级评价汇总HTML - 列表形式"""
        html = ""
        by_grade_stats = stats.get('by_grade', {})
        
        # 收集所有班级的统计数据
        class_stats = []
        for grade, classes in by_grade_stats.items():
            for class_name, subjects in classes.items():
                all_scores = []
                subject_count = len(subjects)
                
                for subject, subject_stats in subjects.items():
                    if 'overall' in subject_stats:
                        all_scores.append(subject_stats['overall']['average'])
                
                if all_scores:
                    avg_score = round(sum(all_scores) / len(all_scores), 2)
                    class_stats.append((grade, class_name, avg_score, subject_count))
        
        # 按平均分排序
        class_stats.sort(key=lambda x: x[2], reverse=True)
        
        html += """
            <div class="class-list">
                <div class="ranking-header">班级评价汇总 (按平均分排序)</div>
                <div class="ranking-list">
        """
        
        for i, (grade, class_name, avg, subject_count) in enumerate(class_stats, 1):
            rank_class = "top3" if i <= 3 else ""
            html += f"""
                <div class="ranking-item">
                    <div class="rank-number {rank_class}">{i}</div>
                    <div class="subject-info">
                        <div class="subject-name">{grade} {class_name}</div>
                    </div>
                    <div>
                        <span class="subject-score">{avg} 分</span>
                        <span class="subject-count">({subject_count} 个学科)</span>
                    </div>
                </div>
            """
        
        html += """
                </div>
            </div>
        """
        
        return html
    
    def _generate_grade_class_top5_html(self, stats):
        """生成年级中班级评价TOP5 HTML"""
        html = ""
        by_grade_stats = stats.get('by_grade', {})
        
        for grade, classes in by_grade_stats.items():
            class_averages = []
            
            for class_name, subjects in classes.items():
                all_scores = []
                for subject, subject_stats in subjects.items():
                    if 'overall' in subject_stats:
                        all_scores.append(subject_stats['overall']['average'])
                
                if all_scores:
                    avg_score = round(sum(all_scores) / len(all_scores), 2)
                    class_averages.append((class_name, avg_score, len(all_scores)))
            
            # 按平均分排序，取前5名
            class_averages.sort(key=lambda x: x[1], reverse=True)
            top5 = class_averages[:5]
            
            if top5:
                html += f"""
                    <div class="grade-top5">
                        <h3>{grade} - 班级TOP5</h3>
                        <div class="ranking-list">
                """
                
                for i, (class_name, avg, subject_count) in enumerate(top5, 1):
                    rank_class = "top3" if i <= 3 else ""
                    html += f"""
                        <div class="ranking-item">
                            <div class="rank-number {rank_class}">{i}</div>
                            <div class="subject-info">
                                <div class="subject-name">{class_name}</div>
                            </div>
                            <div>
                                <span class="subject-score">{avg} 分</span>
                                <span class="subject-count">({subject_count} 个学科)</span>
                            </div>
                        </div>
                    """
                
                html += """
                        </div>
                    </div>
                """
        
        return html
    
    def _generate_class_subject_top5_html(self, stats):
        """生成班级中学科评价TOP5 HTML"""
        html = ""
        by_grade_stats = stats.get('by_grade', {})
        
        for grade, classes in by_grade_stats.items():
            for class_name, subjects in classes.items():
                subject_scores = []
                
                for subject, subject_stats in subjects.items():
                    if 'overall' in subject_stats:
                        avg = subject_stats['overall']['average']
                        count = subject_stats['overall']['total_evaluations']
                        subject_scores.append((subject, avg, count))
                
                # 按平均分排序，取前5名
                subject_scores.sort(key=lambda x: x[1], reverse=True)
                top5 = subject_scores[:5]
                
                if top5:
                    html += f"""
                        <div class="class-teacher-top5">
                            <h3>{grade} {class_name} - 学科TOP5</h3>
                            <div class="ranking-list">
                    """
                    
                    for i, (subject, avg, count) in enumerate(top5, 1):
                        rank_class = "top3" if i <= 3 else ""
                        html += f"""
                            <div class="ranking-item">
                                <div class="rank-number {rank_class}">{i}</div>
                                <div class="subject-info">
                                    <div class="subject-name">{subject}</div>
                                </div>
                                <div>
                                    <span class="subject-score">{avg} 分</span>
                                    <span class="subject-count">({count} 人评价)</span>
                                </div>
                            </div>
                        """
                    
                    html += """
                            </div>
                        </div>
                    """
        
        return html


if __name__ == "__main__":
    # 命令行运行时的简单测试
    analyzer = DataAnalyzer()
    
    print("加载评价数据...")
    success, message = analyzer.load_all_data()
    print(message)
    
    if success and analyzer.raw_data:
        print("计算统计数据...")
        success, message = analyzer.calculate_statistics()
        print(message)
        
        if success:
            print("导出Excel文件...")
            output_file = f"evaluation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            success, message = analyzer.export_to_excel(output_file)
            print(message)
    else:
        print("没有数据可分析")