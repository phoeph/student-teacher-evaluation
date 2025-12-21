#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学科配置GUI界面
允许管理员选择和管理评价学科
"""

import tkinter as tk
from tkinter import ttk, messagebox
from subject_config import SubjectConfigManager


class SubjectConfigGUI:
    # 类变量，用于跟踪是否已有实例打开
    _instance = None
    
    def __init__(self, parent=None):
        # 防止打开多个配置窗口
        if SubjectConfigGUI._instance is not None:
            try:
                SubjectConfigGUI._instance.window.lift()
                SubjectConfigGUI._instance.window.focus_force()
                return
            except:
                SubjectConfigGUI._instance = None
        
        self.config_manager = SubjectConfigManager()
        
        # 创建窗口
        if parent:
            self.window = tk.Toplevel(parent)
        else:
            self.window = tk.Tk()
        
        self.window.title("学科配置管理")
        self.window.geometry("800x600")
        self.window.resizable(True, True)
        
        # 设置窗口关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 设置实例引用
        SubjectConfigGUI._instance = self
        
        # 变量
        self.subject_vars = {}
        self.custom_subject_var = tk.StringVar()
        self.custom_group_var = tk.StringVar(value="其他")
        
        self.create_widgets()
        self.load_current_config()
    
    def on_closing(self):
        """窗口关闭时的处理"""
        SubjectConfigGUI._instance = None
        self.window.destroy()
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text="学科配置管理", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # 创建笔记本控件
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # 学科选择标签页
        self.create_subject_selection_tab(notebook)
        
        # 自定义学科标签页
        self.create_custom_subject_tab(notebook)
        
        # 配置摘要标签页
        self.create_summary_tab(notebook)
        
        # 底部按钮
        self.create_bottom_buttons(main_frame)
    
    def create_subject_selection_tab(self, notebook):
        """创建学科选择标签页"""
        self.subject_selection_frame = ttk.Frame(notebook, padding="10")
        notebook.add(self.subject_selection_frame, text="学科选择")
        
        # 存储主要组件的引用，便于动态更新
        self.rebuild_subject_selection_content()
    
    def rebuild_subject_selection_content(self):
        """重建学科选择内容（用于动态更新）"""
        # 清空现有内容
        for widget in self.subject_selection_frame.winfo_children():
            widget.destroy()
        
        # 说明文字
        instruction = ttk.Label(self.subject_selection_frame, 
            text="请选择需要评价的学科。学生端将只显示选中的学科进行评价。",
            font=('Arial', 10), foreground='blue')
        instruction.pack(pady=(0, 15))
        
        # 创建主容器
        main_container = ttk.Frame(self.subject_selection_frame)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # 创建滚动区域
        canvas = tk.Canvas(main_container, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        def configure_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        scrollable_frame.bind("<Configure>", configure_scroll_region)
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # 按分组显示学科
        subject_groups = self.config_manager.get_subject_groups()
        
        for group_name, subjects in subject_groups.items():
            # 分组标题
            group_frame = ttk.LabelFrame(scrollable_frame, text=group_name, padding="10")
            group_frame.pack(fill=tk.X, pady=(0, 10))
            
            # 分组内的学科
            for i, subject in enumerate(subjects):
                # 如果是新添加的学科，创建新的变量
                if subject not in self.subject_vars:
                    var = tk.BooleanVar()
                    self.subject_vars[subject] = var
                else:
                    var = self.subject_vars[subject]
                
                cb = ttk.Checkbutton(group_frame, text=subject, variable=var,
                                   command=self.on_subject_change)
                cb.grid(row=i//3, column=i%3, sticky=tk.W, padx=(0, 20), pady=2)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # 全选/全不选按钮
        button_frame = ttk.Frame(self.subject_selection_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="全选", 
                  command=self.select_all_subjects).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="全不选", 
                  command=self.deselect_all_subjects).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="恢复默认", 
                  command=self.restore_default_selection).pack(side=tk.LEFT)
    
    def create_custom_subject_tab(self, notebook):
        """创建自定义学科标签页"""
        frame = ttk.Frame(notebook, padding="10")
        notebook.add(frame, text="自定义学科")
        
        # 说明文字
        instruction = ttk.Label(frame, 
            text="您可以添加自定义学科（如道法、科学等）或删除不需要的自定义学科。",
            font=('Arial', 10), foreground='blue')
        instruction.pack(pady=(0, 15))
        
        # 添加自定义学科
        add_frame = ttk.LabelFrame(frame, text="添加自定义学科", padding="10")
        add_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 学科名称输入
        ttk.Label(add_frame, text="学科名称:").grid(row=0, column=0, sticky=tk.W)
        subject_entry = ttk.Entry(add_frame, textvariable=self.custom_subject_var, width=20)
        subject_entry.grid(row=0, column=1, padx=(10, 0), sticky=tk.W)
        
        # 分组选择
        ttk.Label(add_frame, text="所属分组:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        group_combo = ttk.Combobox(add_frame, textvariable=self.custom_group_var, 
                                  values=list(self.config_manager.get_subject_groups().keys()),
                                  width=17)
        group_combo.grid(row=1, column=1, padx=(10, 0), pady=(10, 0), sticky=tk.W)
        
        # 添加按钮
        ttk.Button(add_frame, text="添加学科", 
                  command=self.add_custom_subject).grid(row=0, column=2, padx=(20, 0))
        
        # 自定义学科列表
        list_frame = ttk.LabelFrame(frame, text="已添加的自定义学科", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建列表框
        self.custom_list = tk.Listbox(list_frame, height=10)
        list_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.custom_list.yview)
        self.custom_list.configure(yscrollcommand=list_scrollbar.set)
        
        self.custom_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        list_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 删除按钮
        delete_frame = ttk.Frame(list_frame)
        delete_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(delete_frame, text="删除选中学科", 
                  command=self.delete_custom_subject).pack(side=tk.LEFT)
    
    def create_summary_tab(self, notebook):
        """创建配置摘要标签页"""
        frame = ttk.Frame(notebook, padding="10")
        notebook.add(frame, text="配置摘要")
        
        # 摘要信息显示
        self.summary_text = tk.Text(frame, height=20, width=70, wrap=tk.WORD)
        summary_scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.summary_text.yview)
        self.summary_text.configure(yscrollcommand=summary_scrollbar.set)
        
        self.summary_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        summary_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 刷新按钮
        refresh_frame = ttk.Frame(frame)
        refresh_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(refresh_frame, text="刷新摘要", 
                  command=self.refresh_summary).pack(side=tk.LEFT)
    
    def create_bottom_buttons(self, parent):
        """创建底部按钮"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(button_frame, text="保存配置", 
                  command=self.save_config).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="重置为默认", 
                  command=self.reset_to_default).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="关闭", 
                  command=self.on_closing).pack(side=tk.RIGHT)
    
    def load_current_config(self):
        """加载当前配置"""
        # 加载学科选择状态
        enabled_subjects = set(self.config_manager.get_enabled_subjects())
        
        for subject, var in self.subject_vars.items():
            var.set(subject in enabled_subjects)
        
        # 加载自定义学科列表
        self.refresh_custom_subject_list()
        
        # 刷新摘要
        self.refresh_summary()
    
    def refresh_custom_subject_list(self):
        """刷新自定义学科列表"""
        self.custom_list.delete(0, tk.END)
        
        custom_subjects = self.config_manager.config.get("custom_subjects", [])
        for subject in custom_subjects:
            self.custom_list.insert(tk.END, subject)
    
    def on_subject_change(self):
        """学科选择变化时的回调"""
        # 实时更新配置（可选）
        pass
    
    def select_all_subjects(self):
        """全选所有学科"""
        for var in self.subject_vars.values():
            var.set(True)
    
    def deselect_all_subjects(self):
        """取消选择所有学科"""
        for var in self.subject_vars.values():
            var.set(False)
    
    def restore_default_selection(self):
        """恢复默认选择"""
        # 默认选择所有学科
        self.select_all_subjects()
    
    def add_custom_subject(self):
        """添加自定义学科"""
        subject_name = self.custom_subject_var.get().strip()
        group_name = self.custom_group_var.get().strip()
        
        if not subject_name:
            messagebox.showwarning("警告", "请输入学科名称")
            return
        
        if not group_name:
            messagebox.showwarning("警告", "请选择所属分组")
            return
        
        success = self.config_manager.add_custom_subject(subject_name, group_name)
        
        if success:
            messagebox.showinfo("成功", f"已添加自定义学科: {subject_name}")
            self.custom_subject_var.set("")
            
            # 动态添加到学科选择界面
            self.add_subject_to_selection_tab(subject_name, group_name)
            
            # 刷新界面
            self.refresh_custom_subject_list()
            self.refresh_summary()
            
        else:
            messagebox.showerror("错误", f"添加学科失败，可能学科已存在")
    
    def add_subject_to_selection_tab(self, subject_name, group_name):
        """动态添加学科到选择界面"""
        try:
            # 为新学科创建变量
            var = tk.BooleanVar()
            var.set(True)  # 新添加的学科默认启用
            self.subject_vars[subject_name] = var
            
            # 重建整个学科选择界面
            self.rebuild_subject_selection_content()
            
            # 重新加载当前配置状态
            enabled_subjects = set(self.config_manager.get_enabled_subjects())
            for subject, var in self.subject_vars.items():
                var.set(subject in enabled_subjects)
            
            print(f"动态添加学科成功: {subject_name} -> {group_name}")
            
        except Exception as e:
            print(f"动态添加学科到界面失败: {e}")
    
    def delete_custom_subject(self):
        """删除自定义学科"""
        selection = self.custom_list.curselection()
        
        if not selection:
            messagebox.showwarning("警告", "请选择要删除的学科")
            return
        
        subject_name = self.custom_list.get(selection[0])
        
        if messagebox.askyesno("确认", f"确定要删除自定义学科 '{subject_name}' 吗？"):
            success = self.config_manager.remove_custom_subject(subject_name)
            
            if success:
                messagebox.showinfo("成功", f"已删除自定义学科: {subject_name}")
                
                # 从界面变量中移除
                if subject_name in self.subject_vars:
                    del self.subject_vars[subject_name]
                
                # 重建学科选择界面
                self.rebuild_subject_selection_content()
                
                # 重新加载当前配置状态
                enabled_subjects = set(self.config_manager.get_enabled_subjects())
                for subject, var in self.subject_vars.items():
                    var.set(subject in enabled_subjects)
                
                self.refresh_custom_subject_list()
                self.refresh_summary()
            else:
                messagebox.showerror("错误", "删除学科失败")
    
    def save_config(self):
        """保存配置"""
        try:
            # 更新启用状态
            for subject, var in self.subject_vars.items():
                self.config_manager.set_subject_enabled(subject, var.get())
            
            # 强制重新加载全局配置实例
            from subject_config import subject_config
            # 重新创建全局实例以确保配置同步
            subject_config.__init__()
            
            messagebox.showinfo("成功", "配置已保存并同步到服务器")
            self.refresh_summary()
            
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")
    
    def reset_to_default(self):
        """重置为默认配置"""
        if messagebox.askyesno("确认", "确定要重置为默认配置吗？这将清除所有自定义设置。"):
            success = self.config_manager.reset_to_default()
            
            if success:
                messagebox.showinfo("成功", "已重置为默认配置")
                # 重新加载配置
                self.load_current_config()
            else:
                messagebox.showerror("错误", "重置配置失败")
    
    def refresh_summary(self):
        """刷新配置摘要"""
        try:
            summary = self.config_manager.get_config_summary()
            
            self.summary_text.delete(1.0, tk.END)
            
            content = f"""=== 学科配置摘要 ===

总学科数量: {summary['total_subjects']}
启用学科数量: {summary['enabled_subjects']}
自定义学科数量: {summary['custom_subjects']}
最后更新时间: {summary['last_updated']}

=== 启用的学科列表 ===
"""
            
            enabled_groups = self.config_manager.get_enabled_subject_groups()
            for group_name, subjects in enabled_groups.items():
                content += f"\n{group_name}:\n"
                for subject in subjects:
                    content += f"  • {subject}\n"
            
            content += f"\n=== 学生端评价项目统计 ===\n"
            content += f"启用学科: {summary['enabled_subjects']} 个\n"
            content += f"评价维度: 10 个\n"
            content += f"总评价项目: {summary['enabled_subjects'] * 10} 个\n"
            
            self.summary_text.insert(1.0, content)
            
        except Exception as e:
            self.summary_text.delete(1.0, tk.END)
            self.summary_text.insert(1.0, f"刷新摘要失败: {str(e)}")
    
    def run(self):
        """运行配置界面"""
        self.window.mainloop()


if __name__ == "__main__":
    app = SubjectConfigGUI()
    app.run()