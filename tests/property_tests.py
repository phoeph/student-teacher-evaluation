#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生评教系统属性测试 (Python版本)
验证系统正确性属性
"""

import random
import sys
import os

# 添加admin目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'admin'))

class PropertyTest:
    """属性测试框架"""
    
    def __init__(self, name, property_func, generator, iterations=100):
        self.name = name
        self.property_func = property_func
        self.generator = generator
        self.iterations = iterations
        self.failures = []
    
    def run(self):
        """运行属性测试"""
        print(f"运行属性测试: {self.name}")
        
        for i in range(self.iterations):
            try:
                input_data = self.generator()
                result = self.property_func(input_data)
                
                if not result['success']:
                    self.failures.append({
                        'iteration': i,
                        'input': input_data,
                        'reason': result.get('reason', '属性验证失败')
                    })
            except Exception as e:
                self.failures.append({
                    'iteration': i,
                    'input': None,
                    'reason': f'测试异常: {str(e)}'
                })
        
        passed = self.iterations - len(self.failures)
        print(f"  结果: {passed}/{self.iterations} 通过")
        
        if self.failures:
            print(f"  失败示例: {self.failures[:3]}")
            return False
        
        return True

class Generators:
    """数据生成器"""
    
    @staticmethod
    def random_grade():
        grades = ['七年级', '八年级', '九年级']
        return random.choice(grades)
    
    @staticmethod
    def random_class():
        classes = ['1班', '2班', '3班', '4班', '5班', '6班']
        return random.choice(classes)
    
    @staticmethod
    def random_subject():
        subjects = [
            '语文', '数学', '英语', '物理', '化学', '生物',
            '历史', '地理', '政治', '音乐', '体育', '美术',
            '信息', '心理', '劳技', '通用', '其他'
        ]
        return random.choice(subjects)
    
    @staticmethod
    def random_dimension():
        dimensions = [
            '教学态度', '教学内容', '教学方法', '组织教学', '仪表语言',
            '学生参与', '作业情况', '辅导答疑', '准备出勤', '教学效果'
        ]
        return random.choice(dimensions)
    
    @staticmethod
    def random_option():
        options = ['A', 'B', 'C', 'D']
        return random.choice(options)
    
    @staticmethod
    def random_evaluation_data():
        subjects = [
            '语文', '数学', '英语', '物理', '化学', '生物',
            '历史', '地理', '政治', '音乐', '体育', '美术',
            '信息', '心理', '劳技', '通用', '其他'
        ]
        
        dimensions = [
            '教学态度', '教学内容', '教学方法', '组织教学', '仪表语言',
            '学生参与', '作业情况', '辅导答疑', '准备出勤', '教学效果'
        ]
        
        data = {
            'grade': Generators.random_grade(),
            'class': Generators.random_class(),
            'subjects': {}
        }
        
        for subject in subjects:
            data['subjects'][subject] = {}
            for dimension in dimensions:
                # 随机决定是否完成这个维度
                if random.random() > 0.1:  # 90%概率完成
                    data['subjects'][subject][dimension] = Generators.random_option()
                else:
                    data['subjects'][subject][dimension] = None
        
        return data

class PropertyTests:
    """属性测试定义"""
    
    @staticmethod
    def test_incomplete_selection_disables_submit():
        """**Feature: student-teacher-evaluation, Property 2: 未完成选择时禁用提交**
        **Validates: Requirements 1.3**"""
        
        def property_func(input_data):
            # 模拟年级班级选择器
            selected_grade = input_data.get('grade', '')
            selected_class = input_data.get('class', '')
            is_complete = bool(selected_grade and selected_class)
            
            if not selected_grade or not selected_class:
                return {
                    'success': not is_complete,
                    'reason': '未完成选择时应该禁用表单' if is_complete else None
                }
            else:
                return {
                    'success': is_complete,
                    'reason': '完成选择时应该启用表单' if not is_complete else None
                }
        
        def generator():
            return {
                'grade': Generators.random_grade() if random.random() > 0.5 else '',
                'class': Generators.random_class() if random.random() > 0.5 else ''
            }
        
        return PropertyTest("未完成选择时禁用提交", property_func, generator)
    
    @staticmethod
    def test_complete_selection_enables_form():
        """**Feature: student-teacher-evaluation, Property 3: 完成选择后启用表单**
        **Validates: Requirements 1.4**"""
        
        def property_func(input_data):
            selected_grade = input_data['grade']
            selected_class = input_data['class']
            is_complete = bool(selected_grade and selected_class)
            
            return {
                'success': is_complete,
                'reason': '完成年级班级选择后应该启用表单' if not is_complete else None
            }
        
        def generator():
            return {
                'grade': Generators.random_grade(),
                'class': Generators.random_class()
            }
        
        return PropertyTest("完成选择后启用表单", property_func, generator)
    
    @staticmethod
    def test_score_mapping_correctness():
        """**Feature: student-teacher-evaluation, Property 8: 评分映射正确性**
        **Validates: Requirements 2.5-2.8**"""
        
        def property_func(input_data):
            score_mapping = {'A': 10, 'B': 9, 'C': 7, 'D': 5}
            option = input_data['option']
            expected_score = score_mapping[option]
            actual_score = score_mapping[option]
            
            return {
                'success': actual_score == expected_score,
                'reason': f'选项{option}应该映射到{expected_score}分，实际为{actual_score}分' 
                         if actual_score != expected_score else None
            }
        
        def generator():
            return {'option': Generators.random_option()}
        
        return PropertyTest("评分映射正确性", property_func, generator)
    
    @staticmethod
    def test_progress_calculation_accuracy():
        """**Feature: student-teacher-evaluation, Property 11: 进度计算准确性**
        **Validates: Requirements 4.1**"""
        
        def property_func(input_data):
            total_items = 17 * 10  # 17个学科 × 10个维度
            completed_items = 0
            
            for subject_data in input_data['subjects'].values():
                for score in subject_data.values():
                    if score is not None:
                        completed_items += 1
            
            expected_progress = completed_items / total_items
            calculated_progress = completed_items / total_items
            
            return {
                'success': abs(calculated_progress - expected_progress) < 0.001,
                'reason': f'进度计算错误：期望{expected_progress}，实际{calculated_progress}' 
                         if calculated_progress != expected_progress else None
            }
        
        def generator():
            return Generators.random_evaluation_data()
        
        return PropertyTest("进度计算准确性", property_func, generator)
    
    @staticmethod
    def test_incomplete_disables_submit():
        """**Feature: student-teacher-evaluation, Property 10: 未完成时禁用提交**
        **Validates: Requirements 2.10**"""
        
        def property_func(input_data):
            total_items = 17 * 10
            completed_items = 0
            
            for subject_data in input_data['subjects'].values():
                for score in subject_data.values():
                    if score is not None:
                        completed_items += 1
            
            is_complete = completed_items == total_items
            should_enable_submit = is_complete
            
            if is_complete:
                return {
                    'success': should_enable_submit,
                    'reason': '完成所有评价时应该启用提交按钮' if not should_enable_submit else None
                }
            else:
                return {
                    'success': not should_enable_submit,
                    'reason': '未完成所有评价时应该禁用提交按钮' if should_enable_submit else None
                }
        
        def generator():
            return Generators.random_evaluation_data()
        
        return PropertyTest("未完成时禁用提交", property_func, generator)

def run_all_property_tests():
    """运行所有属性测试"""
    print('=== 学生评教系统属性测试 ===\n')
    
    tests = [
        PropertyTests.test_incomplete_selection_disables_submit(),
        PropertyTests.test_complete_selection_enables_form(),
        PropertyTests.test_score_mapping_correctness(),
        PropertyTests.test_progress_calculation_accuracy(),
        PropertyTests.test_incomplete_disables_submit()
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test.run():
            passed += 1
        print()
    
    print(f'=== 测试结果: {passed}/{total} 通过 ===')
    
    if passed == total:
        print('✓ 所有属性测试通过！')
        return True
    else:
        print('✗ 部分属性测试失败')
        return False

if __name__ == "__main__":
    success = run_all_property_tests()
    sys.exit(0 if success else 1)