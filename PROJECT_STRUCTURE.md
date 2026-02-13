# 项目结构说明文档

## 项目概述

这是一个基于 PyQt6 开发的文档加密应用程序，提供 AES-256 加密功能，支持文件拖放、批量处理、密码强度检测、主题切换等功能。

## 文件夹结构

### 1. `build/` 文件夹

**作用**：PyInstaller 打包过程中生成的临时文件目录

**包含内容**：
- `encryption_app/` - 应用程序打包的具体临时文件
  - `localpycs/` - 编译后的 Python 字节码文件
  - `Analysis-00.toc` - 分析结果表
  - `EXE-00.toc` - 可执行文件配置表
  - `PKG-00.toc` - 包配置表
  - `PYZ-00.pyz` - 压缩的 Python 库文件
  - `PYZ-00.toc` - PYZ 文件配置表
  - `base_library.zip` - 基础库压缩文件
  - `encryption_app.pkg` - 应用程序包文件
  - `warn-encryption_app.txt` - 打包警告信息
  - `xref-encryption_app.html` - 交叉引用文档

**备注**：此文件夹为打包过程的临时产物，可在打包完成后删除，不影响应用程序运行。

### 2. `dist/` 文件夹

**作用**：PyInstaller 打包生成的最终可执行文件和相关文件目录

**包含内容**：
- `encryption_app.exe` - 主可执行文件
- `.encryption_app_vault.dat` - 密码库文件（加密存储）
- `.encryption_app_password_history.dat` - 密码历史文件（加密存储）

**备注**：此文件夹包含最终的可执行文件，是用户实际使用的文件集合。

### 3. `modules/` 文件夹

**作用**：应用程序的模块化组件目录，包含各个功能模块的实现

**包含内容**：
- `__init__.py` - 模块初始化文件，使 modules 成为一个 Python 包
- `batch_processor.py` - 批处理模块，处理多文件加密/解密操作
- `config_manager.py` - 配置管理模块，处理应用程序配置的读写
- `file_history.py` - 文件历史模块，记录用户操作过的文件
- `password_strength.py` - 密码强度检测模块，评估密码安全性
- `progress_manager.py` - 进度管理模块，显示操作进度
- `theme_manager.py` - 主题管理模块，处理应用程序的主题切换

**备注**：此文件夹包含应用程序的核心功能实现，采用模块化设计便于维护和扩展。

### 4. `modules/__pycache__/` 文件夹

**作用**：Python 解释器生成的字节码缓存目录

**包含内容**：
- 各个模块的 `.pyc` 编译文件，如 `batch_processor.cpython-310.pyc` 等

**备注**：此文件夹为 Python 自动生成的缓存文件，可删除，不影响应用程序运行。

## 文件说明

### 1. `encryption_app.py`

**作用**：主应用程序文件，包含 GUI 界面和核心加密/解密逻辑

**主要功能**：
- 实现主窗口界面
- 处理文件拖放操作
- 实现文件加密/解密功能
- 集成各个功能模块
- 处理密码管理和验证

### 2. `pack_exe.py`

**作用**：打包脚本，用于将应用程序打包为可执行文件

**主要功能**：
- 检查并安装依赖项
- 配置 PyInstaller 打包参数
- 执行打包过程
- 处理打包过程中的错误

### 3. `requirements.txt`

**作用**：依赖项文件，列出应用程序所需的 Python 包

**主要依赖**：
- PyQt6 - GUI 框架
- cryptography - 加密库
- openpyxl - Excel 文件处理
- python-docx - Word 文件处理

### 4. `README.md`

**作用**：项目说明文档，提供项目介绍、安装说明和使用指南

**主要内容**：
- 项目概述
- 功能特性
- 安装步骤
- 使用方法
- 故障排除

### 5. `encryption_app.spec`

**作用**：PyInstaller 打包配置文件，定义打包参数

**主要配置**：
- 应用程序名称
- 图标文件
- 依赖项包含
- 打包选项

### 6. `.encryption_app_vault.dat`

**作用**：密码库文件，加密存储用户的密码

**备注**：此文件为加密文件，仅能通过应用程序的超级管理员密码访问。

### 7. `.encryption_app_password_history.dat`

**作用**：密码历史文件，加密存储用户的密码历史记录

**备注**：此文件为加密文件，仅能通过应用程序的超级管理员密码访问。

### 8. 测试文件

- `test_text.txt` - 测试文本文件
- `test_excel.xlsx` - 测试 Excel 文件
- `test_word.docx` - 测试 Word 文件
- `test_pyqt6.py` - PyQt6 测试文件

**作用**：用于测试应用程序对不同类型文件的处理能力

## 配置和数据存储

### 存储位置

- **开发环境**：配置和数据文件存储在应用程序所在目录
- **打包后**：配置和数据文件存储在可执行文件所在目录

### 主要配置文件

- 密码库文件：`.encryption_app_vault.dat`
- 密码历史文件：`.encryption_app_password_history.dat`
- 应用程序配置：存储在配置管理模块中

## 模块化设计

项目采用模块化设计，将不同功能分离到独立的模块中，提高代码的可维护性和可扩展性：

1. **批处理模块** (`batch_processor.py`)：处理多文件操作
2. **配置管理模块** (`config_manager.py`)：管理应用程序配置
3. **文件历史模块** (`file_history.py`)：记录文件操作历史
4. **密码强度模块** (`password_strength.py`)：评估密码安全性
5. **进度管理模块** (`progress_manager.py`)：显示操作进度
6. **主题管理模块** (`theme_manager.py`)：管理应用程序主题

## 技术栈

- **Python 3.10+**：编程语言
- **PyQt6**：GUI 框架
- **cryptography**：加密库
- **openpyxl**：Excel 文件处理
- **python-docx**：Word 文件处理
- **PyInstaller**：打包工具

## 打包和分发

应用程序通过 `pack_exe.py` 脚本打包为可执行文件，打包后的文件位于 `dist/` 目录中，包含：

- `encryption_app.exe` - 主可执行文件
- 相关数据文件（密码库和密码历史文件）

用户可以直接运行 `encryption_app.exe` 使用应用程序，无需安装 Python 环境。

## 安全注意事项

1. 密码库文件采用加密存储，但仍建议定期备份
2. 超级管理员密码（默认为 "ttttttttt"）应在首次使用后修改
3. 避免在公共计算机上使用应用程序存储敏感密码
4. 定期更新应用程序以获取安全补丁

## 维护和扩展

### 代码维护

- 遵循 PEP 8 代码风格规范
- 每个模块都有详细的注释说明
- 采用模块化设计，便于单独测试和修改

### 功能扩展

- 可通过修改相应模块添加新功能
- 主题管理模块支持添加自定义主题
- 批处理模块支持扩展新的文件类型处理

## 总结

本项目是一个功能完整的文档加密应用程序，采用模块化设计，提供了安全可靠的文件加密/解密功能，同时具有良好的用户界面和用户体验。项目结构清晰，代码组织合理，便于维护和扩展。