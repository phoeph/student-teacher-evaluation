# 🎓 学生评教系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](https://github.com/phoeph/student-teacher-evaluation)

> 一个专为教室环境设计的现代化学生评教系统，支持多台电脑同时进行17个学科的多维度教学评价，具备完整的数据收集、分析和报告功能。

## ✨ 系统特色

### 🚀 核心功能
- **🎯 全面评价体系** - 17个学科 × 10个维度 = 170个评价项目
- **💻 多终端支持** - 支持40台电脑同时使用，实时数据同步
- **📊 智能数据分析** - 自动生成统计报告和Excel导出
- **🔧 智能服务器配置** - 永久显示配置按钮，内置连接测试功能
- **🔄 离线容错机制** - 网络故障时自动本地保存，恢复后自动同步
- **⏱️ 时间戳排队** - 防止同秒提交冲突，确保数据唯一性

### 🎨 用户体验
- **📱 现代化界面** - Tab导航设计，清晰显示当前评价学科
- **⚡ 快速测试** - 一键随机填充功能，快速验证系统
- **🔧 双模式界面** - GUI图形界面 + 控制台界面，适应不同环境
- **🌐 跨平台支持** - Windows、macOS、Linux全平台兼容

## 📋 系统架构

```
┌─────────────────┐    HTTP/JSON    ┌─────────────────┐
│   学生端 (Web)   │ ──────────────► │  管理员端 (Python) │
│                 │                 │                 │
│ • HTML5界面     │                 │ • 数据接收服务    │
│ • Tab导航       │                 │ • 统计分析       │
│ • 进度跟踪      │                 │ • Excel导出      │
│ • 离线备份      │                 │ • 时间戳排队     │
└─────────────────┘                 └─────────────────┘
```

### 技术栈
- **前端**: HTML5 + CSS3 + Vanilla JavaScript
- **后端**: Python 3.8+ + tkinter + http.server
- **数据**: JSON格式存储 + Excel报告导出
- **网络**: HTTP RESTful API + 端口18888

## 🚀 快速开始

### 📦 一键部署工具

使用自动化部署工具快速创建部署包：

```bash
# Windows
双击 create_deployment_packages.bat

# macOS/Linux  
./create_deployment_packages.sh
```

自动生成：
- `deployment/admin/` - 管理员端完整部署包
- `deployment/student/` - 学生端部署包

### 🖥️ 管理员端启动

**方式1：智能启动脚本（推荐）**
```bash
# Windows
双击 start_admin.bat

# macOS/Linux
./start_admin.sh
```

**方式2：手动启动**
```bash
# GUI界面
python admin/admin_gui.py

# 控制台界面  
python admin/admin_console.py
```

### 👨‍🎓 学生端使用

**测试模式**（推荐先测试）：
```bash
# 打开测试页面
open student/test.html        # macOS
start student/test.html       # Windows

# 点击"随机填充所有答案"快速测试
```

**正式使用**：
```bash
# 打开评价页面
open student/index.html       # macOS  
start student/index.html      # Windows
```

## 📊 评价体系

### 🎯 学科分类（17个学科）
| 分组 | 学科 |
|------|------|
| **主要学科** | 语文、数学、英语 |
| **理科** | 物理、化学、生物 |
| **文科** | 历史、地理、政治 |
| **艺体** | 音乐、体育、美术 |
| **其他** | 信息、心理、劳技、通用、其他 |

### 📏 评价维度（10个维度）
1. **教学态度** - 工作态度和责任心
2. **教学内容** - 内容充实性和完成度  
3. **教学方法** - 方法灵活性和有效性
4. **组织教学** - 课堂管理和纪律要求
5. **仪表语言** - 仪表和语言表达能力
6. **学生参与** - 调动学生参与能力
7. **作业情况** - 作业布置和批改
8. **辅导答疑** - 课外辅导积极性
9. **准备出勤** - 教学准备和出勤
10. **教学效果** - 学习兴趣和成绩提升

### 🏆 评价等级
- **A级（优秀）** - 10分
- **B级（良好）** - 9分  
- **C级（一般）** - 7分
- **D级（较差）** - 5分

## 💡 核心特性

### ⚡ 时间戳排队机制
```python
# 防止同秒提交冲突的创新解决方案
def _get_unique_timestamp(self):
    with self.timestamp_lock:
        current_time = datetime.now()
        if self.last_timestamp == current_timestamp:
            # 自动等待到下一秒
            time.sleep(wait_time)
        return unique_timestamp
```

### 🎨 Tab导航界面
- 17个学科Tab清晰展示
- 已完成学科显示绿色✓标记
- 支持键盘快捷键（Ctrl+左右箭头）
- 实时进度显示

### 🔄 智能容错机制
- 网络故障自动本地保存
- 自动生成备份文件下载
- 网络恢复后自动重新提交
- 支持批量导入备份文件

## 📈 数据分析

### 📊 统计报告
- **年级评价汇总** - 各年级平均分对比
- **班级评价排名** - 班级评价TOP5排行
- **学科评价分析** - 17个学科详细统计
- **维度分析** - 10个维度分布情况

### 📋 Excel导出格式
| 工作表 | 内容 |
|--------|------|
| **汇总统计** | 整体数据概览 |
| **年级明细** | 每个学科的详细评价数据 |
| **年级统计** | 按年级班级的统计分析 |
| **学科对比** | 跨年级学科对比分析 |

### 📄 HTML报告
- 现代化可视化界面
- 响应式设计支持移动端
- 交互式图表和排行榜
- 一键分享和打印

## 🔧 系统配置

### 📁 项目结构
```
student-teacher-evaluation/
├── 📁 student/                    # 学生端应用
│   ├── 📄 index.html             # 主评价页面
│   ├── 📄 test.html              # 测试页面
│   ├── 📁 styles/                # CSS样式
│   └── 📁 js/                    # JavaScript组件
├── 📁 admin/                     # 管理员端应用
│   ├── 🐍 admin_gui.py           # GUI界面
│   ├── 🐍 admin_console.py       # 控制台界面
│   ├── 🐍 data_receiver.py       # 数据接收服务
│   └── 🐍 data_analyzer.py       # 数据分析器
├── 📁 tests/                     # 测试文件
├── 📁 evaluation_data/           # 数据存储目录
├── ⚙️ config.json               # 系统配置
├── 🚀 start_admin.bat           # Windows启动脚本
├── 🚀 start_admin.sh            # macOS/Linux启动脚本
├── 📦 create_deployment_packages.bat # 部署工具
└── 📚 docs/                     # 文档目录
```

### ⚙️ 配置文件
```json
{
  "default_port": 18888,
  "data_directory": "evaluation_data",
  "export_formats": ["excel", "json", "html"],
  "max_concurrent_users": 40,
  "backup_enabled": true
}
```

## 🧪 测试验证

### 🔍 属性测试（Property-Based Testing）
系统包含5个核心正确性属性验证：

```python
# 运行属性测试
python tests/property_tests.py

# 测试结果示例
✅ Property 1: 数据完整性验证 (100 iterations)
✅ Property 2: 时间戳唯一性验证 (100 iterations)  
✅ Property 3: 网络容错机制验证 (100 iterations)
✅ Property 4: 统计计算正确性验证 (100 iterations)
✅ Property 5: 数据导出一致性验证 (100 iterations)
```

### 🚀 系统验证
```bash
# 完整系统测试
python verify_system.py

# 时间戳排队机制测试
python test_timestamp_queue.py

# 控制台界面测试
python test_console.py
```

## 📋 部署指南

### 🏫 教室环境部署

**系统管理员端**：
1. 复制完整项目到管理员电脑
2. 安装Python 3.8+（勾选"Add to PATH"）
3. 双击`start_admin.bat`启动系统
4. 记录显示的服务器地址

**学生端**：
1. 复制`student/`文件夹到各台电脑
2. 双击`index.html`开始评价
3. 首次使用时配置服务器地址

### 🔧 环境要求

**管理员端**：
- Python 3.8+
- openpyxl库（自动安装）
- tkinter支持（可选，无则使用控制台）
- 8GB内存推荐

**学生端**：
- 现代浏览器（Chrome、Firefox、Safari、Edge）
- JavaScript支持
- LocalStorage支持
- 无需额外安装

### 🌐 网络要求
- 局域网环境
- 端口18888开放
- 管理员和学生电脑在同一网段
- 建议千兆网络（支持40台电脑同时使用）

## 🛠️ 故障排除

### ❓ 常见问题

**Q: Windows系统Excel导出失败？**
- 错误信息包含 "bad option -initialname"
- 解决方案：系统已修复此问题，重新启动管理员程序即可
- 详细说明：查看 `WINDOWS_EXCEL_FIX.md`
- 测试修复：运行 `python test_windows_compatibility.py`

**Q: tkinter模块找不到？**
```bash
# macOS解决方案
brew install python-tk

# Windows解决方案
# 重新安装Python，勾选tcl/tk组件

# 或直接使用控制台版本
python admin/admin_console.py
```

**Q: 学生端无法连接服务器？**
```bash
# 检查清单
1. ✅ 管理员端服务已启动
2. ✅ IP地址配置正确
3. ✅ 防火墙允许18888端口
4. ✅ 网络连通性正常
```

**Q: 端口被占用？**
```bash
# 检查端口占用
netstat -an | grep 18888

# 修改配置文件
vim config.json
# 修改 "default_port": 18889
```

### 🔍 诊断工具
```bash
# 系统诊断
python diagnose_system.py

# 网络连接测试
python test_network.py

# 数据完整性检查
python verify_data.py
```

## 📊 性能指标

| 指标 | 数值 | 说明 |
|------|------|------|
| **并发用户** | 40台电脑 | 同时使用无压力 |
| **响应时间** | <3秒 | 数据提交响应 |
| **启动时间** | <2秒 | 服务器启动时间 |
| **数据处理** | 170项/学生 | 单份评价项目数 |
| **报告生成** | <10秒 | Excel报告导出 |
| **内存占用** | <100MB | 管理员端内存使用 |

## 🤝 贡献指南

### 🔧 开发环境
```bash
# 克隆项目
git clone https://github.com/phoeph/student-teacher-evaluation.git
cd student-teacher-evaluation

# 安装依赖
pip install -r requirements.txt

# 运行测试
python -m pytest tests/

# 启动开发服务器
python admin/admin_console.py
```

### 📝 代码规范
- Python代码遵循PEP 8规范
- JavaScript使用ES6+语法
- 提交信息使用约定式提交格式
- 所有新功能需要包含测试

### 🐛 问题反馈
- 使用GitHub Issues报告问题
- 提供详细的错误信息和复现步骤
- 包含系统环境信息

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源协议。

## 🙏 致谢

感谢所有为这个项目做出贡献的开发者和用户。

## 📞 联系方式

- **项目主页**: https://github.com/phoeph/student-teacher-evaluation
- **问题反馈**: https://github.com/phoeph/student-teacher-evaluation/issues
- **文档**: 查看项目内的Markdown文档

---

<div align="center">

**🎓 让教学评价更简单、更高效、更准确**

[![Star this repo](https://img.shields.io/github/stars/phoeph/student-teacher-evaluation?style=social)](https://github.com/phoeph/student-teacher-evaluation)
[![Fork this repo](https://img.shields.io/github/forks/phoeph/student-teacher-evaluation?style=social)](https://github.com/phoeph/student-teacher-evaluation/fork)

</div>