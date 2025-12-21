#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学科配置管理器
负责管理评价系统中的学科配置
"""

import json
import os
from typing import List, Dict, Any


class SubjectConfigManager:
    def __init__(self, config_file="subject_config.json"):
        self.config_file = os.path.join(os.path.dirname(__file__), config_file)
        self.default_subjects = {
            '主要学科': ['语文', '数学', '英语'],
            '理科': ['物理', '化学', '生物'],
            '文科': ['历史', '地理', '政治'],
            '艺体': ['音乐', '体育', '美术'],
            '其他': ['信息', '心理', '劳技', '通用', '其他']
        }
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """加载学科配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 验证配置格式
                    if self.validate_config(config):
                        return config
                    else:
                        print("配置文件格式无效，使用默认配置")
                        return self.create_default_config()
            else:
                return self.create_default_config()
        except Exception as e:
            print(f"加载配置文件失败: {e}，使用默认配置")
            return self.create_default_config()
    
    def create_default_config(self) -> Dict[str, Any]:
        """创建默认配置"""
        config = {
            "enabled_subjects": {},
            "custom_subjects": [],
            "subject_groups": self.default_subjects.copy(),
            "last_updated": None
        }
        
        # 默认启用所有学科
        for group_subjects in self.default_subjects.values():
            for subject in group_subjects:
                config["enabled_subjects"][subject] = True
        
        return config
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """验证配置格式"""
        required_keys = ["enabled_subjects", "custom_subjects", "subject_groups"]
        return all(key in config for key in required_keys)
    
    def save_config(self) -> bool:
        """保存配置到文件"""
        try:
            self.config["last_updated"] = self.get_current_timestamp()
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            
            # 强制重新加载全局实例
            self._reload_global_instance()
            
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
    
    def _reload_global_instance(self):
        """重新加载全局实例"""
        try:
            global subject_config
            if subject_config is not self:
                # 强制重新初始化全局实例
                subject_config.__init__()
        except Exception as e:
            print(f"重新加载全局实例失败: {e}")
    
    def get_enabled_subjects(self) -> List[str]:
        """获取启用的学科列表"""
        enabled = []
        for subject, is_enabled in self.config["enabled_subjects"].items():
            if is_enabled:
                enabled.append(subject)
        return enabled
    
    def get_all_subjects(self) -> List[str]:
        """获取所有可用学科列表"""
        all_subjects = []
        for group_subjects in self.config["subject_groups"].values():
            all_subjects.extend(group_subjects)
        return all_subjects
    
    def get_subject_groups(self) -> Dict[str, List[str]]:
        """获取学科分组"""
        return self.config["subject_groups"].copy()
    
    def get_enabled_subject_groups(self) -> Dict[str, List[str]]:
        """获取启用学科的分组"""
        enabled_subjects = set(self.get_enabled_subjects())
        enabled_groups = {}
        
        for group_name, subjects in self.config["subject_groups"].items():
            enabled_in_group = [s for s in subjects if s in enabled_subjects]
            if enabled_in_group:
                enabled_groups[group_name] = enabled_in_group
        
        return enabled_groups
    
    def set_subject_enabled(self, subject: str, enabled: bool) -> bool:
        """设置学科启用状态"""
        if subject in self.config["enabled_subjects"]:
            self.config["enabled_subjects"][subject] = enabled
            success = self.save_config()
            if success:
                # 重新加载配置以确保同步
                self.config = self.load_config()
            return success
        return False
    
    def add_custom_subject(self, subject_name: str, group_name: str = "其他") -> bool:
        """添加自定义学科"""
        if subject_name in self.get_all_subjects():
            return False  # 学科已存在
        
        # 添加到指定分组
        if group_name not in self.config["subject_groups"]:
            self.config["subject_groups"][group_name] = []
        
        self.config["subject_groups"][group_name].append(subject_name)
        self.config["enabled_subjects"][subject_name] = True
        self.config["custom_subjects"].append(subject_name)
        
        return self.save_config()
    
    def remove_custom_subject(self, subject_name: str) -> bool:
        """删除自定义学科"""
        if subject_name not in self.config["custom_subjects"]:
            return False  # 只能删除自定义学科
        
        # 从所有分组中移除
        for group_subjects in self.config["subject_groups"].values():
            if subject_name in group_subjects:
                group_subjects.remove(subject_name)
        
        # 从启用列表中移除
        if subject_name in self.config["enabled_subjects"]:
            del self.config["enabled_subjects"][subject_name]
        
        # 从自定义列表中移除
        self.config["custom_subjects"].remove(subject_name)
        
        return self.save_config()
    
    def reset_to_default(self) -> bool:
        """重置为默认配置"""
        self.config = self.create_default_config()
        return self.save_config()
    
    def get_config_summary(self) -> Dict[str, Any]:
        """获取配置摘要"""
        enabled_subjects = self.get_enabled_subjects()
        return {
            "total_subjects": len(self.get_all_subjects()),
            "enabled_subjects": len(enabled_subjects),
            "custom_subjects": len(self.config["custom_subjects"]),
            "enabled_subject_list": enabled_subjects,
            "last_updated": self.config.get("last_updated", "未知")
        }
    
    def export_config_for_web(self) -> Dict[str, Any]:
        """导出Web端使用的配置"""
        return {
            "subjects": self.get_enabled_subject_groups(),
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
    
    @staticmethod
    def get_current_timestamp():
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()


# 全局实例
subject_config = SubjectConfigManager()