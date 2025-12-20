# 学生评教系统 - 部署指南

## 📦 文件分发说明

### 🖥️ 系统管理员（需要完整工程）

**答案：是的，需要把整个工程copy给系统管理员**

#### 管理员端文件清单

**必需文件（核心功能）：**
```
evaluation-system/
├── admin/                      # 管理员端程序
│   ├── admin_gui.py           # GUI界面
│   ├── admin_console.py       # 控制台界面
│   ├── data_receiver.py       # 数据接收服务
│   ├── data_analyzer.py       # 数据分析器
│   └── evaluation_data/       # 数据存储目录（空）
├── start_admin.bat            # Windows启动脚本
├── start_admin.sh             # macOS/Linux启动脚本
├── config.json                # 系统配置
├── requirements.txt           # Python依赖
└── evaluation_data/           # 数据存储目录（空）
```

**文档文件（推荐包含）：**
```
├── README.md                  # 完整使用手册
├── QUICK_START.md             # 快速启动指南
├── USAGE_GUIDE.md             # 详细使用指南
├── WINDOWS_GUIDE.md           # Windows专用指南
└── TIMESTAMP_QUEUE_FEATURE.md # 技术说明
```

**可选文件：**
```
├── tests/                     # 测试文件（可选）
├── student/                   # 学生端文件（管理员也可以有）
└── 学校教学常规反馈表.xlsx    # 参考文件
```

#### 管理员部署步骤

1. **复制完整工程**
   ```bash
   # 复制整个evaluation-system文件夹到管理员电脑
   cp -r evaluation-system/ /path/to/admin/computer/
   ```

2. **安装Python环境**
   - 下载Python 3.8+
   - 安装时勾选"Add Python to PATH"
   - 安装时勾选"tcl/tk and IDLE"

3. **启动系统**
   ```bash
   # Windows
   双击 start_admin.bat
   
   # macOS/Linux
   ./start_admin.sh
   ```

---

### 👨‍🎓 学生端（只需要student文件夹）

**答案：不是只要index.html，需要整个student文件夹**

#### 学生端文件清单

**必需文件（完整student目录）：**
```
student/
├── index.html                 # 主评价页面
├── test.html                  # 测试页面（可选）
├── styles/
│   └── main.css              # 样式文件
└── js/
    ├── app.js                # 主应用程序
    └── components/           # 组件目录
        ├── DataSubmitter.js  # 数据提交组件
        ├── GradeClassSelector.js # 年级班级选择组件
        ├── ProgressTracker.js    # 进度跟踪组件
        └── SubjectEvaluator.js   # 学科评价组件
```

#### 为什么不能只要index.html？

1. **依赖关系**：
   - `index.html` 引用了 `styles/main.css`
   - `index.html` 引用了 5个JavaScript文件
   - 缺少任何一个文件都会导致功能异常

2. **文件引用路径**：
   ```html
   <link rel="stylesheet" href="styles/main.css">
   <script src="js/components/GradeClassSelector.js"></script>
   <script src="js/components/SubjectEvaluator.js"></script>
   <script src="js/components/ProgressTracker.js"></script>
   <script src="js/components/DataSubmitter.js"></script>
   <script src="js/app.js"></script>
   ```

#### 学生端部署方式

**方式1：U盘分发（推荐）**
```bash
# 1. 复制student文件夹到U盘
cp -r student/ /path/to/usb/

# 2. 在每台学生电脑上复制到桌面
cp -r /path/to/usb/student/ ~/Desktop/学生评教/
```

**方式2：网络共享**
```bash
# 1. 在管理员电脑上设置共享
# 右键student文件夹 → 属性 → 共享

# 2. 学生电脑访问共享
# \\管理员IP\student\index.html
```

**方式3：批量复制脚本**
```batch
@echo off
REM Windows批量部署脚本
for /d %%i in (C:\Users\*) do (
    if exist "%%i\Desktop" (
        xcopy student "%%i\Desktop\学生评教\" /E /I /Y
        echo 已部署到 %%i\Desktop\学生评教\
    )
)
pause
```

---

## 🚀 快速部署方案

### 方案A：完整部署（推荐）

**给管理员：**
- 整个 `evaluation-system` 文件夹
- 包含所有文件和文档

**给学生：**
- 只需要 `student` 文件夹
- 复制到每台学生电脑

### 方案B：最小化部署

**给管理员：**
```
evaluation-system-admin/
├── admin/
├── start_admin.bat
├── config.json
├── requirements.txt
├── README.md
└── QUICK_START.md
```

**给学生：**
```
student/
├── index.html
├── styles/main.css
└── js/ (完整目录)
```

---

## 📋 部署检查清单

### 管理员端检查

- [ ] 复制了完整的evaluation-system文件夹
- [ ] Python环境已安装（3.8+）
- [ ] 可以双击start_admin.bat启动
- [ ] 数据接收服务可以正常启动
- [ ] 记录了服务器IP地址

### 学生端检查

- [ ] 复制了完整的student文件夹
- [ ] 可以双击index.html打开页面
- [ ] 页面显示正常（无404错误）
- [ ] 可以选择年级班级
- [ ] 可以进行评价操作

### 网络连接检查

- [ ] 管理员和学生电脑在同一网络
- [ ] 学生可以ping通管理员IP
- [ ] 防火墙允许端口18888
- [ ] 测试提交功能正常

---

## 💡 部署建议

### 1. 提前准备

**管理员准备：**
- 提前安装Python环境
- 测试启动脚本是否正常
- 准备好IP地址记录

**学生端准备：**
- 准备U盘或网络共享
- 测试一台电脑确保正常
- 准备批量部署脚本

### 2. 部署顺序

1. **先部署管理员端**
   - 安装Python环境
   - 复制完整工程
   - 启动并测试

2. **再部署学生端**
   - 复制student文件夹
   - 测试一台电脑
   - 批量部署其他电脑

3. **最后测试连接**
   - 学生端配置服务器地址
   - 测试数据提交
   - 确认管理员端收到数据

#### 学生端配置方法（新增）

**方法1：使用配置按钮（推荐）**
1. 学生打开 `student/index.html`
2. 点击页面顶部的 **"⚙️ 配置服务器地址"** 按钮
3. 输入管理员提供的地址（如：`http://192.168.1.50:18888`）
4. 点击 **"测试连接"** 验证
5. 点击 **"确认保存"** 完成配置

**方法2：首次提交时配置**
1. 学生完成评价后点击提交
2. 系统自动弹出配置对话框
3. 按照对话框提示完成配置

### 3. 故障排除

**常见问题：**

1. **学生端页面空白**
   - 检查是否复制了完整student文件夹
   - 检查浏览器控制台是否有404错误

2. **无法连接服务器**
   - 检查管理员端服务是否启动
   - 检查IP地址是否正确
   - 检查防火墙设置

3. **Python环境问题**
   - 重新安装Python，勾选"Add to PATH"
   - 使用控制台版本：`python admin/admin_console.py`

4. **Windows Excel导出失败** 🆕
   - 错误信息：`bad option "-initialname"`
   - **快速修复**：双击 `fix_windows_excel.bat`
   - **手动修复**：运行 `python fix_windows_excel.py`
   - **详细说明**：查看 `WINDOWS_EXCEL_FIX.md`

---

## 📁 文件大小参考

**管理员端（完整工程）：**
- 总大小：约2-3MB
- 主要文件：Python代码、文档、配置

**学生端（student文件夹）：**
- 总大小：约500KB
- 主要文件：HTML、CSS、JavaScript

**网络传输：**
- 学生端可以轻松通过U盘分发
- 管理员端可以通过网络传输

---

## 🎯 总结

### 系统管理员
✅ **需要完整工程** - 包含管理端程序、配置文件、文档
✅ **一次性部署** - 在管理员电脑上安装完整系统
✅ **包含文档** - 便于查看使用说明和故障排除

### 学生
✅ **只需要student文件夹** - 包含完整的前端应用
❌ **不能只要index.html** - 缺少依赖文件会导致功能异常
✅ **批量部署** - 可以通过U盘或网络共享快速分发

### 部署策略
1. **管理员先行** - 先部署和测试管理员端
2. **学生跟进** - 再批量部署学生端
3. **逐步测试** - 先测试一台，再批量部署
4. **保留备份** - 保留原始文件以备重新部署

这样的部署方式既保证了功能完整性，又便于管理和维护！🎉