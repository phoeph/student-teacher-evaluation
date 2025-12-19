# 设计文档

## 概述

学生评教系统是一个分布式Web应用，包含学生端评价界面和管理员端数据收集系统。学生端采用纯前端技术实现，支持17个学科的多维度评价；管理员端使用Python脚本提供HTTP服务器和数据汇总功能。系统设计重点关注用户体验、数据完整性和部署简便性。

## 架构

### 系统架构图

```mermaid
graph TB
    subgraph "学生端 (40台电脑)"
        A[学生评价界面<br/>HTML + CSS + JavaScript]
    end
    
    subgraph "管理员端 (Mac电脑)"
        B[数据接收服务<br/>Python HTTP Server]
        C[数据汇总工具<br/>Python + GUI]
        D[数据存储<br/>JSON文件]
        E[Excel导出<br/>openpyxl库]
    end
    
    A -->|HTTP POST| B
    B --> D
    C --> D
    C --> E
    
    subgraph "备用方案"
        F[本地文件保存<br/>JSON下载]
    end
    
    A -.->|网络故障时| F
```

### 技术栈选择

**学生端:**
- HTML5: 页面结构
- CSS3: 样式和响应式布局
- Vanilla JavaScript: 交互逻辑，无需框架依赖
- LocalStorage: 本地数据缓存

**管理员端:**
- Python 3: 核心语言（Mac系统自带）
- http.server: 内置HTTP服务器模块
- tkinter: GUI界面（Python自带）
- openpyxl: Excel文件处理
- json: 数据序列化

## 组件和接口

### 学生端组件

#### 1. 年级班级选择器 (GradeClassSelector)
```javascript
class GradeClassSelector {
    constructor(container) {
        this.container = container;
        this.grades = ['七年级', '八年级', '九年级'];
        this.classes = {
            '七年级': ['1班', '2班', '3班', '4班', '5班', '6班'],
            '八年级': ['1班', '2班', '3班', '4班', '5班', '6班'],
            '九年级': ['1班', '2班', '3班', '4班', '5班', '6班']
        };
    }
    
    render() { /* 渲染选择器 */ }
    getSelection() { /* 获取选择结果 */ }
    onSelectionChange(callback) { /* 选择变化回调 */ }
}
```

#### 2. 学科评价组件 (SubjectEvaluator)
```javascript
class SubjectEvaluator {
    constructor() {
        this.subjects = {
            '主要学科': ['语文', '数学', '英语'],
            '理科': ['物理', '化学', '生物'],
            '文科': ['历史', '地理', '政治'],
            '艺体': ['音乐', '体育', '美术'],
            '其他': ['信息', '心理', '劳技', '通用', '其他']
        };
        this.dimensions = [
            '教学态度', '教学内容', '教学方法', '组织教学', '仪表语言',
            '学生参与', '作业情况', '辅导答疑', '准备出勤', '教学效果'
        ];
        this.evaluationData = {};
    }
    
    render() { /* 渲染评价界面 */ }
    updateProgress() { /* 更新进度显示 */ }
    getCompletionStatus() { /* 获取完成状态 */ }
    getEvaluationData() { /* 获取评价数据 */ }
}
```

#### 3. 进度跟踪器 (ProgressTracker)
```javascript
class ProgressTracker {
    constructor(totalItems = 170) {
        this.totalItems = totalItems;
        this.completedItems = 0;
        this.incompleteItems = [];
    }
    
    updateProgress(completedCount, incompleteList) { /* 更新进度 */ }
    showIncompleteDetails() { /* 显示未完成详情 */ }
    jumpToIncomplete(subjectId, dimensionId) { /* 跳转到未完成项 */ }
}
```

#### 4. 数据提交器 (DataSubmitter)
```javascript
class DataSubmitter {
    constructor(serverUrl) {
        this.serverUrl = serverUrl;
        this.retryCount = 3;
        this.retryDelay = 1000;
    }
    
    async submitData(evaluationData) { /* 提交数据 */ }
    async retrySubmission(data, attempt) { /* 重试提交 */ }
    saveToLocal(data) { /* 本地保存备份 */ }
    downloadBackup(data) { /* 下载备份文件 */ }
}
```

### 管理员端组件

#### 1. HTTP数据接收服务 (DataReceiver)
```python
class DataReceiver:
    def __init__(self, port=8080):
        self.port = port
        self.data_dir = "evaluation_data"
        self.received_count = 0
    
    def start_server(self):
        """启动HTTP服务器"""
        pass
    
    def handle_submission(self, request_data):
        """处理学生提交的数据"""
        pass
    
    def validate_data(self, data):
        """验证数据格式"""
        pass
    
    def save_data(self, data):
        """保存数据到文件"""
        pass
```

#### 2. 数据汇总分析器 (DataAnalyzer)
```python
class DataAnalyzer:
    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.statistics = {}
    
    def load_all_data(self):
        """加载所有评价数据"""
        pass
    
    def calculate_statistics(self):
        """计算统计数据"""
        pass
    
    def group_by_grade_class_subject(self):
        """按年级班级学科分组"""
        pass
    
    def export_to_excel(self, output_path):
        """导出到Excel"""
        pass
```

#### 3. GUI管理界面 (AdminGUI)
```python
class AdminGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.receiver = None
        self.analyzer = None
    
    def create_widgets(self):
        """创建界面组件"""
        pass
    
    def start_receiver(self):
        """启动数据接收服务"""
        pass
    
    def show_statistics(self):
        """显示统计信息"""
        pass
    
    def export_data(self):
        """导出数据"""
        pass
```

## 数据模型

### 评价数据结构
```json
{
    "timestamp": "2024-12-19T10:30:00Z",
    "grade": "七年级",
    "class": "1班",
    "subjects": {
        "语文": {
            "教学态度": 10,
            "教学内容": 9,
            "教学方法": 10,
            "组织教学": 9,
            "仪表语言": 10,
            "学生参与": 9,
            "作业情况": 7,
            "辅导答疑": 9,
            "准备出勤": 10,
            "教学效果": 9
        },
        "数学": {
            // 同样的10个维度评分
        }
        // ... 其他15个学科
    },
    "completion_status": {
        "total_items": 170,
        "completed_items": 170,
        "completion_rate": 1.0
    }
}
```

### 统计汇总数据结构
```json
{
    "summary": {
        "total_submissions": 120,
        "by_grade": {
            "七年级": 40,
            "八年级": 40,
            "九年级": 40
        }
    },
    "statistics": {
        "七年级": {
            "1班": {
                "语文": {
                    "教学态度": {
                        "average": 9.2,
                        "count": 8,
                        "distribution": {"A": 5, "B": 2, "C": 1, "D": 0}
                    }
                    // ... 其他维度
                }
                // ... 其他学科
            }
            // ... 其他班级
        }
        // ... 其他年级
    }
}
```

## 错误处理

### 学生端错误处理

1. **网络连接错误**
   - 自动重试机制（最多3次）
   - 降级到本地保存模式
   - 用户友好的错误提示

2. **数据验证错误**
   - 实时表单验证
   - 阻止无效数据提交
   - 清晰的错误信息显示

3. **浏览器兼容性**
   - 使用标准Web API
   - 提供降级方案
   - 检测浏览器支持情况

### 管理员端错误处理

1. **服务器启动错误**
   - 端口占用检测
   - 权限问题提示
   - 自动选择可用端口

2. **数据处理错误**
   - 文件格式验证
   - 损坏数据恢复
   - 异常数据标记

3. **导出错误**
   - 文件权限检查
   - 磁盘空间验证
   - 导出进度显示

## 测试策略

### 单元测试

**学生端测试:**
- 年级班级选择器功能测试
- 评价数据收集和验证测试
- 进度跟踪准确性测试
- 本地存储功能测试

**管理员端测试:**
- HTTP服务器启动和请求处理测试
- 数据验证和存储测试
- 统计计算准确性测试
- Excel导出功能测试

### 集成测试

- 端到端数据提交流程测试
- 网络故障恢复测试
- 多用户并发提交测试
- 数据完整性验证测试

### 用户验收测试

- 学生评价流程易用性测试
- 管理员操作简便性测试
- 系统部署和配置测试
- 异常情况处理测试

## 正确性属性

*属性是指在系统的所有有效执行中都应该保持为真的特征或行为——本质上是关于系统应该做什么的正式陈述。属性作为人类可读规范和机器可验证正确性保证之间的桥梁。*

基于需求分析，以下是系统必须满足的正确性属性：

### 属性1：年级选择触发班级显示
*对于任意*年级选择操作，系统应当显示对应的班级选择菜单
**验证需求：需求1.2**

### 属性2：未完成选择时禁用提交
*对于任意*未完成年级班级选择的状态，系统应当禁用评价表单的提交功能
**验证需求：需求1.3**

### 属性3：完成选择后启用表单
*对于任意*有效的年级班级组合选择，系统应当启用评价表单功能
**验证需求：需求1.4**

### 属性4：学科完整显示
*对于任意*年级班级选择完成后，系统应当按分组显示所有17个学科
**验证需求：需求2.1**

### 属性5：分组折叠展开功能
*对于任意*学科分组，系统应当支持折叠和展开操作
**验证需求：需求2.2**

### 属性6：学科维度完整性
*对于任意*学科，系统应当显示完整的10个评价维度
**验证需求：需求2.3**

### 属性7：评价选项完整性
*对于任意*评价维度，系统应当提供A、B、C、D四个评分选项
**验证需求：需求2.4**

### 属性8：评分映射正确性
*对于任意*评价选择，系统应当正确映射分数（A=10, B=9, C=7, D=5）
**验证需求：需求2.5-2.8**

### 属性9：学科完成标记
*对于任意*完成所有10个维度评价的学科，系统应当显示完成标记
**验证需求：需求2.9**

### 属性10：未完成时禁用提交
*对于任意*未完成全部170个评价选项的状态，系统应当禁用提交按钮
**验证需求：需求2.10**

### 属性11：进度计算准确性
*对于任意*评价状态，系统应当正确计算并显示完成进度（已完成数/170）
**验证需求：需求4.1**

### 属性12：未完成提示详细性
*对于任意*未完成状态下的提交尝试，系统应当显示详细的未完成项目列表
**验证需求：需求4.3**

### 属性13：跳转链接可用性
*对于任意*未完成提示中的项目，系统应当提供可用的跳转链接
**验证需求：需求4.4**

### 属性14：完成标记一致性
*对于任意*完成所有评价的学科，系统应当显示绿色勾选标记
**验证需求：需求4.5**

### 属性15：完整评价启用提交
*对于任意*完成所有170个评价选项的状态，系统应当启用提交按钮
**验证需求：需求5.1**

### 属性16：数据网络传输
*对于任意*完整的评价数据，系统应当能够通过网络成功发送到管理员端
**验证需求：需求5.2**

### 属性17：提交后状态重置
*对于任意*成功提交后的状态，系统应当清空所有表单数据
**验证需求：需求5.4**

### 属性18：网络故障降级
*对于任意*网络连接失败的情况，系统应当提供本地保存选项
**验证需求：需求5.5**

### 属性19：数据验证和保存
*对于任意*接收到的学生评价数据，管理员端应当验证格式并成功保存
**验证需求：需求6.2**

### 属性20：统计数据实时显示
*对于任意*已保存的评价数据集，管理员端应当实时显示正确的统计信息
**验证需求：需求6.3**

### 属性21：数据分组正确性
*对于任意*评价数据集，系统应当按年级、班级、学科正确分组统计
**验证需求：需求6.4**

### 属性22：Excel导出完整性
*对于任意*统计数据，系统应当能够导出包含所有信息的Excel文件
**验证需求：需求6.5**

### 属性23：离线模式可用性
*对于任意*网络连接不可用的情况，系统应当提供可用的离线评价模式
**验证需求：需求8.1**

### 属性24：自动重试机制
*对于任意*网络传输失败的情况，系统应当自动重试数据发送
**验证需求：需求8.2**

### 属性25：失败数据本地备份
*对于任意*数据传输失败的情况，系统应当将数据保存为本地备份文件
**验证需求：需求8.3**

### 属性26：备份文件导入
*对于任意*有效的备份文件，管理员端应当能够成功导入数据
**验证需求：需求8.4**

### 属性27：网络恢复自动发送
*对于任意*网络恢复后的状态，系统应当自动重新发送未成功提交的数据
**验证需求：需求8.5**