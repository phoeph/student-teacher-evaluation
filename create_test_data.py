#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建测试数据
生成多份评价数据用于测试Excel导出功能
"""

import json
import os
from datetime import datetime, timedelta
import random

def create_test_data():
    """创建测试评价数据"""
    print("🧪 创建测试评价数据")
    print("=" * 50)
    
    # 确保数据目录存在
    data_dir = "evaluation_data"
    os.makedirs(data_dir, exist_ok=True)
    
    # 测试数据配置
    grades = ['七年级', '八年级', '九年级']
    classes = ['1班', '2班', '3班']
    subjects = ['语文', '数学', '英语', '物理', '化学']
    dimensions = [
        '教学态度', '教学内容', '教学方法', '组织教学', '仪表语言',
        '学生参与', '作业情况', '辅导答疑', '准备出勤', '教学效果'
    ]
    scores = [10, 9, 7, 5]  # A, B, C, D对应的分数
    
    # 生成3份测试数据
    base_time = datetime.now() - timedelta(hours=2)
    
    for i in range(3):
        # 随机选择年级班级
        grade = random.choice(grades)
        class_name = random.choice(classes)
        
        # 生成时间戳
        submit_time = base_time + timedelta(minutes=i*30)
        timestamp = submit_time.isoformat()
        server_timestamp = submit_time.strftime('%Y%m%d_%H%M%S')
        
        # 生成评价数据
        evaluations = {}
        for subject in subjects:
            evaluations[subject] = {}
            for dimension in dimensions:
                # 随机分配分数，偏向高分
                score = random.choices(scores, weights=[0.4, 0.3, 0.2, 0.1])[0]
                evaluations[subject][dimension] = score
        
        # 创建数据结构
        data = {
            'grade': grade,
            'class': class_name,
            'evaluations': evaluations,
            'timestamp': timestamp,
            'received_at': timestamp,
            'server_timestamp': server_timestamp
        }
        
        # 保存到文件
        filename = f"evaluation-{grade.replace('年级', '')}-{class_name.replace('班', '')}-{server_timestamp}.json"
        filepath = os.path.join(data_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 创建测试数据 {i+1}: {filename}")
        print(f"   年级班级: {grade} {class_name}")
        print(f"   学科数量: {len(evaluations)}")
        print(f"   提交时间: {timestamp}")
        print()
    
    print(f"🎯 成功创建 3 份测试数据到 {data_dir} 目录")
    print("现在可以运行 python3 test_excel_export.py 来测试导出功能")

if __name__ == "__main__":
    create_test_data()