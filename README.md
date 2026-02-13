# 文档加密软件 - 项目说明

## 项目简介

这是一个功能强大的文档加密软件，使用AES-256位加密算法保护您的敏感文档。

### 核心功能

- ✅ AES-256加密/解密
- ✅ 拖拽文件加载
- ✅ Excel/Word文件预览
- ✅ 批量处理多个文件
- ✅ 密码强度检测
- ✅ 密码库管理
- ✅ 超级管理员密码绕过
- ✅ 密码历史记录
- ✅ 主题切换（明暗模式）
- ✅ 进度显示

## 项目文件结构

```
D:\6363263\
├── encryption_app.py       # 主应用程序文件
├── build.bat               # 打包脚本
├── test_password_history.py # 测试密码历史功能
├── requirements.txt        # 项目依赖
├── .venv/                  # 虚拟环境
├── modules/                # 模块目录
│   ├── password_strength.py   # 密码强度检测
│   ├── batch_processor.py     # 批量处理
│   ├── file_history.py        # 文件历史
│   ├── theme_manager.py       # 主题管理
│   ├── progress_manager.py    # 进度管理
│   └── config_manager.py      # 配置管理
├── test_files/             # 测试文件
│   ├── test_text.txt
│   ├── test_excel.xlsx
│   └── test_word.docx
└── dist/                   # 打包输出目录
    └── encryption_app.exe
```

## 文件功能说明

### 1. encryption_app.py

**核心功能**：主应用程序文件，包含所有UI和核心功能

**主要模块**：
- `EncryptionApp` 类：主窗口类，包含所有UI和功能
- `open_password_vault()`：密码库管理，支持超级管理员和历史密码
- `save_password_history()`：保存密码到历史文件
- `read_password_history()`：读取密码历史
- 加密/解密核心函数
- 文件加载和预览功能

**可修改参数**：
- `SUPER_ADMIN_PASSWORD`：超级管理员密码，默认值 `'ttttttttt'`
- `max_history`：密码历史记录最大数量，默认值 `20`
- 文件路径配置：密码库和历史文件存储位置

### 2. build.bat

**功能**：自动化打包脚本，用于生成可执行文件

**参数**：无需参数，直接运行

### 3. test_password_history.py

**功能**：测试密码历史功能的脚本

**用途**：验证密码历史文件的创建、读取和更新功能

### 4. requirements.txt

**功能**：项目依赖文件

**包含依赖**：
- PyQt6：GUI界面
- pycryptodome：加密库
- openpyxl：Excel文件支持
- python-docx：Word文件支持
- pyinstaller：打包工具

### 5. 模块目录 (modules/)

#### password_strength.py
- **功能**：密码强度检测和评估
- **参数**：密码字符串
- **返回**：强度评估结果（弱/中/强）和改进建议

#### batch_processor.py
- **功能**：批量处理多个文件的加密/解密
- **参数**：文件列表、操作类型、密码
- **返回**：处理结果统计

#### file_history.py
- **功能**：文件操作历史记录管理
- **参数**：文件路径、操作类型、结果
- **返回**：无

#### theme_manager.py
- **功能**：主题管理，支持明暗模式切换
- **参数**：主题ID、窗口对象
- **返回**：操作结果

#### progress_manager.py
- **功能**：显示和管理操作进度
- **参数**：标题、标签、总进度
- **返回**：无

#### config_manager.py
- **功能**：配置管理，保存和加载应用设置
- **参数**：配置键、默认值
- **返回**：配置值

## 安装和运行

### 方法1：使用打包好的可执行文件

1. 直接运行 `dist/encryption_app.exe`
2. 无需安装Python或任何依赖

### 方法2：从源代码运行

1. **安装依赖**：
   ```bash
   pip install -r requirements.txt
   ```

2. **运行应用**：
   ```bash
   python encryption_app.py
   ```

## 打包指南

### 自动打包

1. 双击运行 `build.bat` 脚本
2. 等待打包完成
3. 在 `dist/` 目录中找到 `encryption_app.exe`

### 手动打包

```bash
pyinstaller -F -w --add-binary "C:\Users\admin\Downloads\index-tts-V25\wzf311\Library\bin\libexpat.dll;." encryption_app.py
```

## 密码库使用

### 基本使用
1. 点击「密码库」按钮
2. 首次使用时设置密码
3. 后续使用时输入密码
4. 在编辑器中添加/修改密码信息
5. 点击「保存」按钮

### 超级管理员模式

**超级管理员密码**：`ttttttttt`

**功能**：
- 无需知道当前密码即可访问
- 尝试使用历史密码解密
- 确保始终能够访问密码库

### 密码历史功能

**作用**：
- 自动记录密码修改历史
- 最多保存20个历史密码
- 超级管理员模式下会尝试使用历史密码解密

## 常见问题

### Q: 运行时提示缺少DLL文件
**A**：使用 `build.bat` 脚本重新打包，脚本会自动包含必要的DLL文件

### Q: 密码库无法打开
**A**：使用超级管理员密码 `ttttttttt` 尝试访问

### Q: 加密文件无法解密
**A**：确保输入正确的密码，或使用超级管理员密码尝试

### Q: Excel/Word文件无法预览
**A**：确保已安装 `openpyxl` 和 `python-docx` 依赖

## 安全注意事项

1. **密码安全**：选择强密码，定期更换
2. **超级管理员密码**：妥善保管，不要泄露
3. **备份**：定期备份重要加密文件
4. **更新**：保持软件最新版本

## 技术参数

- **加密算法**：AES-256 (EAX模式)
- **密钥派生**：PBKDF2
- **文件格式**：Base64编码
- **历史记录**：最多20个密码
- **支持文件类型**：
  - 文本文件 (.txt, .md, etc.)
  - Excel文件 (.xlsx)
  - Word文件 (.docx)

## 联系方式

如有问题或建议，请联系开发者。

---

**版本**：v1.0.0
**最后更新**：2026-02-12
