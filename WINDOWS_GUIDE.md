# Windows系统使用指南

## 🪟 Windows系统快速开始

### 系统要求
- Windows 7 或更高版本
- Python 3.7 或更高版本
- 现代浏览器（Chrome、Edge、Firefox等）

## 📥 Python安装

### 1. 下载Python

访问官网下载：https://www.python.org/downloads/

**重要提示**：
- 选择Python 3.7或更高版本
- 下载Windows安装程序（.exe文件）

### 2. 安装Python

运行安装程序时，**务必勾选以下选项**：

✅ **Add Python to PATH** （最重要！）
✅ **Install tcl/tk and IDLE** （用于图形界面）
✅ **Install pip** （用于安装依赖）

### 3. 验证安装

打开命令提示符（cmd），输入：
```cmd
python --version
```

应该显示类似：`Python 3.x.x`

## 🚀 启动系统

### 方式1：双击启动（推荐）

1. 找到项目根目录
2. 双击 `start_admin.bat` 文件
3. 系统会自动启动

### 方式2：命令行启动

1. 打开命令提示符（cmd）
2. 切换到项目目录：
   ```cmd
   cd C:\path\to\evaluation-system
   ```
3. 运行启动脚本：
   ```cmd
   start_admin.bat
   ```

## 📋 使用流程

### 第一步：启动管理员端

双击 `start_admin.bat`，系统会：
1. 检查Python环境
2. 自动安装依赖（openpyxl）
3. 检测图形界面支持
4. 启动合适的界面

### 第二步：启动数据接收服务

**控制台界面**：
```
输入 1 然后按回车
```

**图形界面**：
```
点击"启动服务"按钮
```

记录显示的服务器地址，例如：
```
http://192.168.1.100:18888
```

### 第三步：打开学生端

**方式1：双击HTML文件**
- 找到 `student` 文件夹
- 双击 `index.html` 文件
- 浏览器会自动打开

**方式2：命令行打开**
```cmd
start student\index.html
```

### 第四步：配置服务器地址

**学生操作（新增配置按钮）**：

**方法1：使用配置按钮（推荐）**
1. 打开评价页面：双击 `student/index.html`
2. 点击页面顶部的 **"⚙️ 配置服务器地址"** 按钮
3. 在弹出对话框中输入管理员提供的地址
4. 点击 **"测试连接"** 验证地址
5. 看到 "✅ 连接成功！" 后点击 **"确认保存"**

**方法2：首次提交时配置**
1. 完成所有评价后点击 "提交评价"
2. 系统自动弹出配置对话框
3. 按照提示完成配置

**配置成功标志**：
- 按钮旁显示：✅ **已连接**: `http://192.168.1.50:18888`

### 第五步：开始评价

学生可以正常进行评价操作。

## 🔧 常见问题

### Q1: 双击bat文件后闪退

**原因**：Python未安装或未添加到PATH

**解决方案**：
1. 重新安装Python
2. 确保勾选"Add Python to PATH"
3. 或手动添加Python到系统PATH

### Q2: 提示"ModuleNotFoundError: No module named 'openpyxl'"

**原因**：依赖库未安装

**解决方案**：
```cmd
python -m pip install openpyxl
```

### Q3: 提示"ModuleNotFoundError: No module named '_tkinter'"

**原因**：Python安装时未包含tkinter

**解决方案1**：重新安装Python，勾选tcl/tk组件

**解决方案2**：使用控制台版本
```cmd
python admin\admin_console.py
```

### Q4: 学生端无法连接服务器

**检查清单**：
1. ✅ 管理员端服务已启动
2. ✅ 防火墙允许Python程序
3. ✅ 学生电脑和管理员电脑在同一网络
4. ✅ 服务器地址配置正确

**测试连接**：
```cmd
# 在学生电脑上测试
ping 192.168.1.100
```

### Q5: Excel导出失败

**错误信息**：
```
导出Excel失败: bad option "-initialname": must be -confirmoverwrite, 
-defaultextension, -filetypes, -initialdir, -initialfile, -parent, -title, or 
-typevariable
```

**原因**：Windows系统文件对话框参数兼容性问题

**解决方案**：
1. **确认使用最新版本**的系统文件
2. **重新启动管理员程序**：
   ```cmd
   双击 start_admin.bat
   ```
3. **运行兼容性测试**：
   ```cmd
   python test_windows_compatibility.py
   ```
4. **如果问题持续**，使用控制台版本：
   ```cmd
   python admin\admin_console.py
   ```

### Q6: 防火墙阻止连接

**解决方案**：
1. 打开"Windows Defender 防火墙"
2. 点击"允许应用通过防火墙"
3. 找到Python，勾选"专用"和"公用"
4. 或临时关闭防火墙进行测试

## 📊 数据管理

### 查看数据文件

**方式1：通过管理员界面**
- 控制台：输入 `7`
- GUI：点击"打开数据目录"

**方式2：手动打开**
```cmd
explorer evaluation_data
```

### 导出报告

**控制台版本**：
```
输入 4 → 刷新统计
输入 5 → 导出报告
```

**GUI版本**：
```
点击"刷新统计"
点击"导出Excel"
```

报告会保存在 `admin` 目录下。

### 备份数据

**手动备份**：
```cmd
# 复制整个数据目录
xcopy evaluation_data evaluation_data_backup\ /E /I
```

**使用管理员界面**：
- 控制台：输入 `5` 导出报告
- GUI：点击"导出Excel"

## 🌐 网络配置

### 查看本机IP地址

```cmd
ipconfig
```

找到"IPv4 地址"，例如：`192.168.1.100`

### 配置局域网访问

1. **确保所有电脑在同一网络**
   - 连接到同一个WiFi
   - 或连接到同一个交换机

2. **配置防火墙**
   - 允许Python程序通过防火墙
   - 或允许端口18888

3. **测试连接**
   ```cmd
   # 在学生电脑上测试
   ping 管理员电脑IP
   ```

## 📝 快速测试

### 使用测试页面

1. **启动管理员端**
   ```cmd
   start_admin.bat
   ```

2. **启动数据接收**（输入1）

3. **打开测试页面**
   ```cmd
   start student\test.html
   ```

4. **配置服务器地址**
   - 点击"⚙️ 配置服务器地址"
   - 输入管理员端显示的地址

5. **快速测试**
   - 点击"随机填充所有答案"
   - 点击"提交评价"
   - 检查管理员端是否收到数据

## 🆘 故障排除

### 问题：命令提示符显示乱码

**解决方案**：
```cmd
chcp 65001
```

### 问题：Python命令不识别

**检查PATH**：
```cmd
echo %PATH%
```

应该包含Python安装路径，例如：
```
C:\Users\用户名\AppData\Local\Programs\Python\Python39\
```

**手动添加PATH**：
1. 右键"此电脑" → "属性"
2. "高级系统设置" → "环境变量"
3. 在"系统变量"中找到"Path"
4. 添加Python安装路径

### 问题：端口被占用

**查看端口占用**：
```cmd
netstat -ano | findstr :18888
```

**结束占用进程**：
```cmd
taskkill /PID 进程ID /F
```

## 💡 使用技巧

### 1. 创建桌面快捷方式

1. 右键 `start_admin.bat`
2. 选择"发送到" → "桌面快捷方式"
3. 双击桌面图标即可启动

### 2. 批量分发学生端

**方式1：U盘复制**
```cmd
# 复制student文件夹到U盘
xcopy student E:\student\ /E /I
```

**方式2：网络共享**
1. 右键 `student` 文件夹
2. 选择"属性" → "共享"
3. 设置共享权限
4. 学生通过网络访问

### 3. 自动启动

将 `start_admin.bat` 快捷方式放到：
```
C:\Users\用户名\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup
```

系统启动时会自动运行。

## 📞 技术支持

### 查看系统信息

```cmd
# Python版本
python --version

# 已安装的包
python -m pip list

# 系统信息
systeminfo
```

### 运行测试

```cmd
# 测试Python环境
python -c "print('Python环境正常')"

# 测试tkinter
python -c "import tkinter; print('tkinter可用')"

# 测试openpyxl
python -c "import openpyxl; print('openpyxl可用')"
```

## ✅ 部署检查清单

### 管理员电脑

- [ ] Python 3.7+ 已安装
- [ ] Python已添加到PATH
- [ ] openpyxl库已安装
- [ ] 防火墙已配置
- [ ] 启动脚本可以运行
- [ ] 数据接收服务正常

### 学生电脑

- [ ] 浏览器已安装
- [ ] 可以访问student文件夹
- [ ] 可以ping通管理员电脑
- [ ] 服务器地址已配置
- [ ] 测试提交成功

### 网络环境

- [ ] 所有电脑在同一网络
- [ ] 网络连接稳定
- [ ] 防火墙允许通信
- [ ] 端口18888可用

---

**祝使用顺利！** 🎉

如有问题，请查看其他文档：
- `README.md` - 完整使用手册
- `QUICK_START.md` - 快速启动指南
- `USAGE_GUIDE.md` - 详细使用指南
