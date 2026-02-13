#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文档加密软件

功能：
- 支持对多种格式文档进行加密和解密
- 加密后文档显示乱码，需要密码才能解密
- 支持文件拖拽载入
- 提供可视化界面和文档编辑功能
- 使用AES-256位加密算法确保安全性

作者：
- 日期：2026-02-12
"""

# 导入系统模块
import sys
import os

# 导入PyQt6相关模块，用于构建GUI界面
from PyQt6.QtWidgets import (
    QApplication,      # 应用程序主类
    QMainWindow,       # 主窗口类
    QWidget,           # 基础窗口部件
    QVBoxLayout,       # 垂直布局管理器
    QHBoxLayout,       # 水平布局管理器
    QPushButton,       # 按钮部件
    QTextEdit,         # 文本编辑区域
    QFileDialog,       # 文件选择对话框
    QLabel,            # 标签部件
    QStatusBar,        # 状态栏
    QMessageBox,       # 消息对话框
    QInputDialog,      # 输入对话框
    QLineEdit,         # 单行文本编辑框
    QComboBox,         # 下拉选择框
    QMenuBar,          # 菜单栏
    QMenu              # 菜单
)
from PyQt6.QtCore import Qt, QFileInfo  # Qt常量和文件信息类
from PyQt6.QtGui import QDropEvent, QDragEnterEvent, QAction  # 拖拽事件类和动作类

# 导入加密相关模块
from Crypto.Cipher import AES  # AES加密算法
from Crypto.Protocol.KDF import PBKDF2  # 基于密码的密钥派生函数
from Crypto.Random import get_random_bytes  # 随机字节生成
import base64  # Base64编码模块

# 导入文件解析模块
try:
    from openpyxl import load_workbook  # 用于处理Excel文件
    print('✅ 成功导入openpyxl')
    EXCEL_SUPPORT = True
except ImportError as e:
    EXCEL_SUPPORT = False
    print(f'❌ 导入openpyxl失败: {e}')

try:
    from docx import Document  # 用于处理Word文件
    print('✅ 成功导入python-docx')
    WORD_SUPPORT = True
except ImportError as e:
    WORD_SUPPORT = False
    print(f'❌ 导入python-docx失败: {e}')

if not EXCEL_SUPPORT or not WORD_SUPPORT:
    print('警告: 部分文件格式支持不可用')

# 导入自定义模块
from modules.password_strength import password_checker
from modules.batch_processor import batch_processor
from modules.file_history import file_history_manager
from modules.theme_manager import theme_manager
from modules.progress_manager import progress_manager
from modules.config_manager import config_manager

class EncryptionApp(QMainWindow):
    """
    文档加密软件主窗口类
    继承自QMainWindow，提供完整的加密解密功能和用户界面
    """
    
    def __init__(self):
        """
        初始化EncryptionApp实例
        """
        super().__init__()  # 调用父类QMainWindow的初始化方法
        self.initUI()  # 初始化用户界面
        self.current_file = None  # 当前打开的文件路径
        self.is_encrypted = False  # 文件是否处于加密状态
        self.vault_password = None  # 当前会话的密码库密码
    
    def initUI(self):
        """
        初始化用户界面
        创建主窗口布局和所有控件
        """
        # 设置窗口标题和大小
        self.setWindowTitle('文档加密软件')
        self.setGeometry(100, 100, 800, 600)
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建中央部件和主布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        # 创建拖拽区域（缩小版）
        self.drop_area = QLabel('拖拽文件到此处')
        self.drop_area.setObjectName('drop_area')  # 设置对象名称，用于主题管理
        self.drop_area.setStyleSheet('''
            QLabel {
                border: 2px dashed #999999;
                border-radius: 8px;
                background-color: #f5f5f5;
                font-size: 12px;
                color: #666666;
                text-align: center;
                padding: 20px;
                margin-bottom: 10px;
            }
            QLabel:hover {
                border-color: #4CAF50;
                background-color: #e8f5e8;
            }
        ''')
        self.drop_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 顶部按钮布局
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)  # 设置按钮间距
        
        # 创建功能按钮（缩短版）
        self.encrypt_btn = QPushButton('加密')  # 加密按钮
        self.decrypt_btn = QPushButton('解密')  # 解密按钮
        self.save_btn = QPushButton('保存')  # 保存按钮
        self.load_btn = QPushButton('加载')  # 加载文件按钮（缩短文字）
        self.batch_btn = QPushButton('批量处理')  # 批量处理按钮
        self.vault_btn = QPushButton('密码库')  # 密码库/备忘录按钮
        
        # 设置按钮大小
        for btn in [self.encrypt_btn, self.decrypt_btn, self.save_btn, self.load_btn]:
            btn.setFixedWidth(80)  # 设置固定宽度
        self.batch_btn.setFixedWidth(100)  # 批量处理按钮宽度
        self.vault_btn.setFixedWidth(100)  # 密码库按钮宽度
        
        # 连接按钮点击信号到对应的槽函数
        self.encrypt_btn.clicked.connect(self.encrypt_file)
        self.decrypt_btn.clicked.connect(self.decrypt_file)
        self.save_btn.clicked.connect(self.save_file)
        self.load_btn.clicked.connect(self.load_file_dialog)
        self.batch_btn.clicked.connect(self.batch_process)
        self.vault_btn.clicked.connect(self.open_password_vault)
        
        # 将按钮添加到布局中
        button_layout.addWidget(self.encrypt_btn)
        button_layout.addWidget(self.decrypt_btn)
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.load_btn)
        button_layout.addWidget(self.batch_btn)
        button_layout.addWidget(self.vault_btn)
        
        # 文件信息标签，显示当前打开的文件名
        self.file_info_label = QLabel('未加载文件')
        
        # 文本编辑区域
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText('文件内容将显示在此处')
        
        # 底部状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage('就绪')
        
        # 添加到主布局
        main_layout.addWidget(self.drop_area)  # 拖拽区域放在最上面
        main_layout.addLayout(button_layout)  # 按钮放在拖拽区域下面
        main_layout.addWidget(self.file_info_label)
        main_layout.addWidget(self.text_edit)
        
        # 只在拖拽区域启用拖拽功能
        self.setAcceptDrops(False)  # 禁用整个窗口的拖拽
        self.text_edit.setAcceptDrops(False)  # 禁用文本编辑区的拖拽
        self.drop_area.setAcceptDrops(True)  # 启用拖拽区域的拖拽
        self.drop_area.installEventFilter(self)  # 为拖拽区域安装事件过滤器
        
        # 应用当前主题
        self.apply_current_theme()
        
        # 初始化配置
        self.init_config()
    
    def eventFilter(self, obj, event):
        """
        事件过滤器，用于处理drop_area的拖拽事件
        
        Args:
            obj: 事件对象
            event: 事件类型
            
        Returns:
            bool: 是否处理了事件
        """
        if obj == self.drop_area:
            if event.type() == event.Type.DragEnter:
                if event.mimeData().hasUrls():
                    print('文件拖拽到拖拽区域...')
                    event.acceptProposedAction()
                    return True
            elif event.type() == event.Type.Drop:
                if event.mimeData().hasUrls():
                    urls = event.mimeData().urls()
                    if urls:
                        file_path = urls[0].toLocalFile()
                        print(f'加载文件: {file_path}')
                        self.load_file(file_path)
                        return True
        return super().eventFilter(obj, event)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """
        处理拖拽进入事件
        当文件被拖拽到窗口时调用
        由于我们只在drop_area处理拖拽事件，这里不需要做任何处理
        
        Args:
            event: QDragEnterEvent对象，包含拖拽事件信息
        """
        pass  # 不处理，由drop_area的eventFilter处理
    
    def dropEvent(self, event: QDropEvent):
        """
        处理拖拽释放事件
        当文件被拖拽到窗口并释放时调用
        由于我们只在drop_area处理拖拽事件，这里不需要做任何处理
        
        Args:
            event: QDropEvent对象，包含拖拽事件信息
        """
        pass  # 不处理，由drop_area的eventFilter处理
    
    def load_file_dialog(self):
        """
        打开文件选择对话框加载文件
        """
        # 打开文件选择对话框，允许选择所有文件类型
        file_path, _ = QFileDialog.getOpenFileName(
            self, '加载文件', '', '所有文件 (*.*)'
        )
        if file_path:
            # 如果用户选择了文件，调用load_file方法加载
            self.load_file(file_path)
    
    def load_file(self, file_path):
        """
        加载文件并判断文件是否加密
        
        Args:
            file_path: 文件路径
        """
        try:
            # 设置当前文件路径
            self.current_file = file_path
            
            # 获取文件信息并更新标签
            file_info = QFileInfo(file_path)
            file_name = file_info.fileName()
            self.file_info_label.setText(f'当前文件: {file_name}')
            
            # 尝试读取文件内容（二进制模式）
            with open(file_path, 'rb') as f:
                content = f.read()
            
            # 检查是否为加密文件
            try:
                # 尝试解码Base64，如果成功则可能是加密文件
                decoded = base64.b64decode(content)
                # 检查解码后长度是否足够，且是否包含我们的加密文件标识
                # 新加密文件格式：[magic(8)] + [salt(16)] + [nonce(16)] + [tag(16)] + [ciphertext]
                if len(decoded) > 56:  # 8+16+16+16=56
                    # 检查是否包含我们的加密文件标识
                    magic = decoded[:8]
                    if magic == b'ENC8BYTE':
                        self.is_encrypted = True
                        self.text_edit.setPlainText('文件已加密，点击解密按钮查看内容')
                        self.status_bar.showMessage('已加载加密文件')
                    else:
                        # 不是加密文件，根据文件类型显示内容
                        self.is_encrypted = False
                        self._display_file_content(file_path, content)
                        self.status_bar.showMessage('已加载未加密文件')
                else:
                    # 不是加密文件，根据文件类型显示内容
                    self.is_encrypted = False
                    self._display_file_content(file_path, content)
                    self.status_bar.showMessage('已加载未加密文件')
            except:
                # Base64解码失败，不是加密文件
                self.is_encrypted = False
                self._display_file_content(file_path, content)
                self.status_bar.showMessage('已加载未加密文件')
        except Exception as e:
            # 处理加载文件时的异常
            QMessageBox.critical(self, '错误', f'加载文件失败: {str(e)}')
            self.status_bar.showMessage('加载文件失败')
    
    def _display_file_content(self, file_path, content):
        """
        根据文件类型显示文件内容
        
        Args:
            file_path: 文件路径
            content: 文件内容（二进制）
        """
        # 获取文件扩展名
        ext = os.path.splitext(file_path)[1].lower()
        print(f'文件扩展名: {ext}')
        print(f'EXCEL_SUPPORT: {EXCEL_SUPPORT}')
        print(f'WORD_SUPPORT: {WORD_SUPPORT}')
        
        # 根据文件类型显示内容
        if ext == '.xlsx' and EXCEL_SUPPORT:
            # 处理Excel文件
            print('处理Excel文件...')
            self._display_excel_file(file_path)
        elif ext == '.docx' and WORD_SUPPORT:
            # 处理Word文件
            print('处理Word文件...')
            self._display_word_file(file_path)
        else:
            print(f'无法识别的文件类型或支持已禁用: {ext}')
            # 尝试以文本形式显示
            try:
                text_content = content.decode('utf-8')
                self.text_edit.setPlainText(text_content)
            except UnicodeDecodeError:
                # 如果无法解码为文本，显示提示信息
                self.text_edit.setPlainText('无法以文本形式显示此文件')
    
    def _display_excel_file(self, file_path):
        """
        显示Excel文件内容
        
        Args:
            file_path: Excel文件路径
        """
        try:
            print(f'显示Excel文件: {file_path}')
            # 加载Excel工作簿
            wb = load_workbook(file_path, data_only=True)
            
            # 构建文本表示
            text_content = []
            text_content.append(f'Excel文件: {os.path.basename(file_path)}')
            text_content.append('-' * 80)
            
            # 遍历所有工作表
            for sheet_name in wb.sheetnames:
                text_content.append(f'工作表: {sheet_name}')
                text_content.append('=' * 80)
                
                sheet = wb[sheet_name]
                
                # 遍历行
                for row in sheet.iter_rows(values_only=True):
                    # 过滤空行
                    if any(cell is not None for cell in row):
                        # 构建行内容
                        row_content = []
                        for cell in row:
                            if cell is None:
                                row_content.append('')
                            else:
                                row_content.append(str(cell))
                        # 添加行内容，使用制表符分隔
                        text_content.append('\t'.join(row_content))
                
                text_content.append('')
            
            # 显示文本内容
            self.text_edit.setPlainText('\n'.join(text_content))
            print('Excel文件显示成功')
        except Exception as e:
            print(f'显示Excel文件失败: {str(e)}')
            import traceback
            traceback.print_exc()
            self.text_edit.setPlainText(f'无法显示Excel文件: {str(e)}')
    
    def _display_word_file(self, file_path):
        """
        显示Word文件内容，包括文本和图片
        
        Args:
            file_path: Word文件路径
        """
        try:
            print(f'显示Word文件: {file_path}')
            # 加载Word文档
            doc = Document(file_path)
            
            # 创建临时目录用于存储图片
            temp_dir = os.path.join(os.path.dirname(file_path), 'temp_images')
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)
            
            # 构建HTML内容
            html_content = []
            html_content.append(f'<h1>Word文件: {os.path.basename(file_path)}</h1>')
            html_content.append('<hr>')
            
            # 遍历段落和图片
            html_content.append('<h2>文档内容</h2>')
            html_content.append('<div style="font-family: Arial; font-size: 12pt; line-height: 1.5;">')
            
            # 提取并显示图片
            image_index = 0
            for rel in doc.part.rels.values():
                if "image" in rel.target_ref:
                    image_index += 1
                    # 提取图片
                    image_part = doc.part.rels[rel.rId].target_part
                    image_bytes = image_part.blob
                    # 获取图片扩展名
                    ext = os.path.splitext(rel.target_ref)[1]
                    if not ext:
                        ext = '.png'  # 默认扩展名
                    # 保存图片到临时目录
                    image_path = os.path.join(temp_dir, f'image_{image_index}{ext}')
                    with open(image_path, 'wb') as f:
                        f.write(image_bytes)
                    # 添加图片到HTML
                    html_content.append(f'<p><img src="{image_path}" alt="图片 {image_index}" style="max-width: 100%; height: auto;"></p>')
            
            # 遍历段落
            for i, para in enumerate(doc.paragraphs):
                if para.text.strip():
                    html_content.append(f'<p><strong>段落 {i+1}:</strong> {para.text}</p>')
            
            # 遍历表格
            if doc.tables:
                html_content.append('<h2>表格内容</h2>')
                
                for i, table in enumerate(doc.tables):
                    html_content.append(f'<h3>表格 {i+1}:</h3>')
                    html_content.append('<table border="1" style="border-collapse: collapse; width: 100%;">')
                    
                    # 遍历表格行
                    for row in table.rows:
                        html_content.append('<tr>')
                        for cell in row.cells:
                            html_content.append(f'<td style="padding: 5px;">{cell.text.strip()}</td>')
                        html_content.append('</tr>')
                    
                    html_content.append('</table>')
                    html_content.append('<br>')
            
            html_content.append('</div>')
            
            # 显示HTML内容
            self.text_edit.setHtml(''.join(html_content))
            print('Word文件显示成功')
        except Exception as e:
            print(f'显示Word文件失败: {str(e)}')
            import traceback
            traceback.print_exc()
            self.text_edit.setPlainText(f'无法显示Word文件: {str(e)}')
    
    def get_password(self):
        """
        获取用户输入的密码
        显示密码输入对话框，用于加密和解密操作
        
        Returns:
            str: 用户输入的密码，如果用户取消则返回None
        """
        try:
            print('显示密码输入对话框...')
            # 显示密码输入对话框，使用密码回声模式（隐藏输入）
            password, ok = QInputDialog.getText(
                self, '密码', '请输入加密/解密密码:', 
                echo=QLineEdit.EchoMode.Password
            )
            print(f'密码输入结果: ok={ok}, password长度={len(password) if password else 0}')
            # 如果用户点击确定且输入了密码，返回密码
            if ok and password:
                return password
            return None
        except Exception as e:
            # 处理密码输入对话框错误
            print(f'密码输入对话框错误: {str(e)}')
            import traceback
            traceback.print_exc()
            return None
    
    def encrypt_file(self):
        """
        加密当前打开的文件
        使用AES-256位加密算法，PBKDF2密钥派生
        """
        # 检查是否已加载文件
        if not self.current_file:
            QMessageBox.warning(self, '警告', '请先加载文件')
            return
        
        # 获取用户输入的密码
        password = self.get_password()
        if not password:
            return
        
        # 检查密码强度
        strength_result = password_checker.evaluate(password)
        if strength_result['strength'] == 'weak':
            # 构建消息文本
            message_text = f'密码强度: {strength_result["strength_text"]}\n'
            message_text += '\n'.join(strength_result["suggestions"]) + '\n\n'
            message_text += '是否继续使用此密码？'
            
            reply = QMessageBox.question(
                self, '密码强度',
                message_text,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        
        print('开始加密操作')
        try:
            # 更新状态栏显示
            self.status_bar.showMessage('正在加密...')
            print(f'当前文件: {self.current_file}')
            
            # 读取文件内容（二进制模式）
            print('读取文件内容...')
            with open(self.current_file, 'rb') as f:
                content = f.read()
            print(f'文件大小: {len(content)} 字节')
            
            # 生成密钥
            print('生成密钥...')
            # 生成16字节的随机盐值
            salt = get_random_bytes(16)
            print(f'Salt: {salt}')
            # 使用PBKDF2从密码和盐值派生32字节的密钥
            key = PBKDF2(password, salt, dkLen=32)
            print(f'密钥长度: {len(key)}')
            
            # 加密
            print('执行加密...')
            # 创建AES-EAX模式加密器
            cipher = AES.new(key, AES.MODE_EAX)
            # 加密内容并生成认证标签
            ciphertext, tag = cipher.encrypt_and_digest(content)
            print(f'密文长度: {len(ciphertext)}')
            print(f'Tag长度: {len(tag)}')
            print(f'Nonce长度: {len(cipher.nonce)}')
            
            # 组合结果
            print('组合结果...')
            # 添加加密文件标识（8字节），用于精确识别加密文件
            magic = b'ENC8BYTE'  # 8字节标识
            # 将标识、盐值、随机数、认证标签和密文组合
            encrypted = magic + salt + cipher.nonce + tag + ciphertext
            print(f'加密后长度: {len(encrypted)}')
            # 对组合结果进行Base64编码
            encoded = base64.b64encode(encrypted)
            print(f'Base64编码后长度: {len(encoded)}')
            
            # 写入文件
            print('写入文件...')
            with open(self.current_file, 'wb') as f:
                f.write(encoded)
            print('文件写入成功')
            
            # 更新状态
            self.is_encrypted = True
            self.text_edit.setPlainText('文件已加密，点击解密按钮查看内容')
            self.status_bar.showMessage('文件加密成功')
            print('加密操作完成')
            QMessageBox.information(self, '成功', '文件加密成功')
            
            # 添加到历史记录
            file_history_manager.add_file(self.current_file, 'encrypt', True)
        except Exception as e:
            # 处理加密过程中的异常
            import traceback
            error_msg = f'加密失败: {str(e)}\n{traceback.format_exc()}'
            print(error_msg)
            QMessageBox.critical(self, '错误', f'加密失败: {str(e)}')
            self.status_bar.showMessage('加密失败')
            
            # 添加到历史记录（失败）
            file_history_manager.add_file(self.current_file, 'encrypt', False)
    
    def decrypt_file(self):
        """
        解密当前打开的加密文件
        使用与加密相同的AES-256位算法和PBKDF2密钥派生
        """
        # 检查是否已加载文件
        if not self.current_file:
            QMessageBox.warning(self, '警告', '请先加载文件')
            return
        
        # 检查文件是否处于加密状态
        if not self.is_encrypted:
            QMessageBox.warning(self, '警告', '文件未加密')
            return
        
        # 获取用户输入的密码
        password = self.get_password()
        if not password:
            return
        
        try:
            # 读取加密内容（二进制模式）
            with open(self.current_file, 'rb') as f:
                encoded = f.read()
            
            # 解码Base64
            encrypted = base64.b64decode(encoded)
            
            # 提取组件
            # 新格式：[magic(8)] + [salt(16)] + [nonce(16)] + [tag(16)] + [ciphertext]
            magic = encrypted[:8]  # 前8字节是标识
            salt = encrypted[8:24]  # 接下来16字节是盐值
            nonce = encrypted[24:40]  # 接下来16字节是随机数
            tag = encrypted[40:56]  # 接下来16字节是认证标签
            ciphertext = encrypted[56:]  # 剩余部分是密文
            
            # 生成密钥
            # 使用与加密相同的PBKDF2从密码和盐值派生密钥
            key = PBKDF2(password, salt, dkLen=32)
            
            # 解密
            # 创建AES-EAX模式解密器，使用相同的随机数
            cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
            # 解密并验证认证标签
            decrypted = cipher.decrypt_and_verify(ciphertext, tag)
            
            # 写入文件
            with open(self.current_file, 'wb') as f:
                f.write(decrypted)
            
            # 更新状态
            self.is_encrypted = False
            # 尝试以文本形式显示
            try:
                text_content = decrypted.decode('utf-8')
                self.text_edit.setPlainText(text_content)
            except UnicodeDecodeError:
                # 如果无法解码为文本，显示提示信息
                self.text_edit.setPlainText('文件已解密，但无法以文本形式显示')
            self.status_bar.showMessage('文件解密成功')
            QMessageBox.information(self, '成功', '文件解密成功')
            
            # 添加到历史记录
            file_history_manager.add_file(self.current_file, 'decrypt', True)
        except Exception as e:
            # 处理解密过程中的异常
            QMessageBox.critical(self, '错误', f'解密失败: {str(e)}')
            self.status_bar.showMessage('解密失败')
            
            # 添加到历史记录（失败）
            file_history_manager.add_file(self.current_file, 'decrypt', False)
    
    def save_file(self):
        """
        保存修改后的文件内容
        将文本编辑区域的内容保存到当前文件
        """
        try:
            print('开始保存文件...')
            
            # 检查是否已加载文件
            if not self.current_file:
                print('错误: 未加载文件')
                QMessageBox.warning(self, '警告', '请先加载文件')
                return
            
            # 检查文件是否处于加密状态
            if self.is_encrypted:
                print('错误: 文件已加密')
                QMessageBox.warning(self, '警告', '文件已加密，请先解密再保存修改')
                return
            
            # 获取文本编辑内容
            print('获取文本编辑内容...')
            text_content = self.text_edit.toPlainText()
            print(f'文本内容长度: {len(text_content)}')
            
            # 写入文件
            print(f'写入文件: {self.current_file}')
            # 以文本模式写入文件，使用UTF-8编码
            with open(self.current_file, 'w', encoding='utf-8') as f:
                f.write(text_content)
            print('文件写入成功')
            
            # 更新状态
            self.status_bar.showMessage('文件保存成功')
            QMessageBox.information(self, '成功', '文件保存成功')
            print('保存操作完成')
            
            # 添加到历史记录
            file_history_manager.add_file(self.current_file, 'save', True)
        except Exception as e:
            # 处理保存过程中的异常
            print(f'保存失败: {str(e)}')
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, '错误', f'保存失败: {str(e)}')
            self.status_bar.showMessage('保存失败')
            
            # 添加到历史记录（失败）
            file_history_manager.add_file(self.current_file, 'save', False)
    
    def create_menu_bar(self):
        """
        创建菜单栏
        添加文件、工具、主题和帮助菜单
        """
        # 创建菜单栏
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件')
        
        # 加载文件菜单项
        load_action = QAction('加载文件', self)
        load_action.triggered.connect(self.load_file_dialog)
        file_menu.addAction(load_action)
        
        # 保存文件菜单项
        save_action = QAction('保存文件', self)
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)
        
        # 分隔线
        file_menu.addSeparator()
        
        # 退出菜单项
        exit_action = QAction('退出', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 工具菜单
        tool_menu = menubar.addMenu('工具')
        
        # 加密菜单项
        encrypt_action = QAction('加密', self)
        encrypt_action.triggered.connect(self.encrypt_file)
        tool_menu.addAction(encrypt_action)
        
        # 解密菜单项
        decrypt_action = QAction('解密', self)
        decrypt_action.triggered.connect(self.decrypt_file)
        tool_menu.addAction(decrypt_action)
        
        # 分隔线
        tool_menu.addSeparator()
        
        # 批量处理菜单项
        batch_action = QAction('批量处理', self)
        batch_action.triggered.connect(self.batch_process)
        tool_menu.addAction(batch_action)
        
        # 主题菜单
        theme_menu = menubar.addMenu('主题')
        
        # 获取可用主题
        themes = theme_manager.get_available_themes()
        for theme in themes:
            theme_action = QAction(theme['name'], self)
            theme_action.triggered.connect(lambda checked, t=theme['id']: self.change_theme(t))
            theme_menu.addAction(theme_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu('帮助')
        
        # 关于菜单项
        about_action = QAction('关于', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def batch_process(self):
        """
        批量处理文件
        支持批量加密和解密多个文件
        """
        # 选择文件
        files, _ = QFileDialog.getOpenFileNames(
            self, '选择文件', '', '所有文件 (*.*)'
        )
        
        if not files:
            return
        
        # 选择操作类型
        operation, ok = QInputDialog.getItem(
            self, '选择操作', '请选择要执行的操作:',
            ['加密', '解密'], 0, False
        )
        
        if not ok:
            return
        
        # 获取密码
        password = self.get_password()
        if not password:
            return
        
        # 转换操作类型
        operation_en = 'encrypt' if operation == '加密' else 'decrypt'
        
        # 显示进度
        progress_manager.show_progress(
            title='批量处理',
            label=f'正在{operation}文件...',
            total=len(files)
        )
        
        # 定义进度回调
        def progress_callback(progress):
            progress_manager.update_progress(progress)
            return not progress_manager.is_canceled()
        
        # 设置进度回调
        batch_processor.set_progress_callback(progress_callback)
        
        # 执行批量处理
        try:
            result = batch_processor.process_files(
                files, operation_en, password
            )
            
            # 关闭进度
            progress_manager.close_progress()
            
            # 显示结果
            QMessageBox.information(
                self, '批量处理完成',
                f'总计: {result["total"]}\n成功: {result["success"]}\n失败: {result["failed"]}'
            )
            
            # 更新历史记录
            for file_path in files:
                file_history_manager.add_file(file_path, operation_en, True)
                
        except Exception as e:
            progress_manager.close_progress()
            QMessageBox.critical(self, '错误', f'批量处理失败: {str(e)}')
    
    def change_theme(self, theme_id):
        """
        更改应用程序主题
        
        Args:
            theme_id: 主题ID
        """
        success = theme_manager.apply_theme(theme_id, self)
        if success:
            self.status_bar.showMessage(f'主题已更改为: {theme_id}')
    
    def apply_current_theme(self):
        """
        应用当前主题
        """
        current_theme = theme_manager.get_current_theme()
        theme_manager.apply_theme(current_theme, self)
    
    def init_config(self):
        """
        初始化配置
        加载并应用配置设置
        """
        # 从配置中加载窗口大小
        width = config_manager.get('ui.window.width', 800)
        height = config_manager.get('ui.window.height', 600)
        self.resize(width, height)
    
    def show_about(self):
        """
        显示关于对话框
        """
        QMessageBox.information(
            self, '关于',
            '文档加密软件 v1.0.0\n\n'
            '支持对多种格式文档进行加密和解密\n'
            '使用AES-256位加密算法确保安全性\n'
            '提供直观的用户界面和批量处理功能\n\n'
            '© 2026 文档加密软件'
        )
    
    def open_password_vault(self):
        """
        打开密码库/备忘录
        需要输入密码验证，正确后打开加密的密码库文件
        同一会话中只需要输入一次密码
        支持超级管理员密码
        """
        print('打开密码库...')
        
        # 确定存储目录 - 兼容打包后的exe文件
        import sys
        if hasattr(sys, '_MEIPASS'):
            # 打包后的exe文件
            storage_dir = os.path.dirname(os.path.abspath(sys.executable))
        else:
            # 开发环境
            storage_dir = os.path.dirname(os.path.abspath(__file__))
        print(f'存储目录: {storage_dir}')
        
        # 密码库文件路径
        vault_file = os.path.join(storage_dir, '.encryption_app_vault.dat')
        print(f'密码库文件路径: {vault_file}')
        
        # 密码历史文件路径
        password_history_file = os.path.join(storage_dir, '.encryption_app_password_history.dat')
        print(f'密码历史文件路径: {password_history_file}')
        
        # 检查文件是否存在
        is_first_time = not os.path.exists(vault_file)
        
        # 超级管理员密码
        SUPER_ADMIN_PASSWORD = 'ttttttttt'
        
        # 读取密码历史文件
        def read_password_history():
            """
            读取密码历史文件
            返回密码列表，按时间倒序排列（最新的在前）
            """
            password_history = []
            
            # 检查历史文件是否存在
            if not os.path.exists(password_history_file):
                print('密码历史文件不存在')
                return password_history
            
            try:
                # 读取加密内容
                with open(password_history_file, 'rb') as f:
                    encoded = f.read()
                
                if not encoded:
                    print('密码历史文件为空')
                    return password_history
                
                # 解码Base64
                encrypted = base64.b64decode(encoded)
                
                # 提取组件
                magic = encrypted[:8]  # 前8字节是标识
                salt = encrypted[8:24]  # 接下来16字节是盐值
                nonce = encrypted[24:40]  # 接下来16字节是随机数
                tag = encrypted[40:56]  # 接下来16字节是认证标签
                ciphertext = encrypted[56:]  # 剩余部分是密文
                
                # 使用超级管理员密码解密
                key = PBKDF2(SUPER_ADMIN_PASSWORD, salt, dkLen=32)
                cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
                decrypted = cipher.decrypt_and_verify(ciphertext, tag)
                
                # 解码为文本并解析为列表
                history_text = decrypted.decode('utf-8')
                password_history = [pwd.strip() for pwd in history_text.split('\n') if pwd.strip()]
                
                print(f'成功读取 {len(password_history)} 个历史密码')
                return password_history
                
            except Exception as e:
                print(f'读取密码历史失败: {e}')
                return password_history
        
        # 保存密码到历史文件
        def save_password_history(new_password):
            """
            保存新密码到历史文件
            保持密码按时间倒序排列，限制数量
            """
            try:
                # 读取现有历史
                existing_history = read_password_history()
                
                # 添加新密码到开头（最新的在前）
                updated_history = []
                if new_password and new_password not in updated_history:
                    updated_history.append(new_password)
                
                # 添加现有历史，去重
                for pwd in existing_history:
                    if pwd and pwd != new_password and pwd not in updated_history:
                        updated_history.append(pwd)
                
                # 限制历史密码数量
                max_history = 20  # 最多保存20个历史密码
                updated_history = updated_history[:max_history]
                
                # 转换为文本
                history_text = '\n'.join(updated_history)
                
                # 加密
                salt = get_random_bytes(16)
                key = PBKDF2(SUPER_ADMIN_PASSWORD, salt, dkLen=32)
                cipher = AES.new(key, AES.MODE_EAX)
                ciphertext, tag = cipher.encrypt_and_digest(history_text.encode('utf-8'))
                
                # 组合结果
                magic = b'ENC8BYTE'  # 8字节标识
                encrypted = magic + salt + cipher.nonce + tag + ciphertext
                
                # Base64编码
                encoded = base64.b64encode(encrypted)
                
                # 写入文件
                with open(password_history_file, 'wb') as f:
                    f.write(encoded)
                
                print(f'成功保存 {len(updated_history)} 个历史密码')
                return True
                
            except Exception as e:
                print(f'保存密码历史失败: {e}')
                return False
        
        # 读取密码历史
        password_history = read_password_history()
        
        # 每次访问都需要输入密码
        # 获取用户输入的密码
        if is_first_time:
            # 第一次使用，提示设置密码
            password, ok = QInputDialog.getText(
                self, '设置密码', '请设置密码库密码:', 
                echo=QLineEdit.EchoMode.Password
            )
        else:
            # 非第一次使用，提示输入密码
            password, ok = QInputDialog.getText(
                self, '输入密码', '请输入密码库密码:', 
                echo=QLineEdit.EchoMode.Password
            )
        
        if not ok or not password:
            return
        
        # 检查是否是超级管理员密码
        if password == SUPER_ADMIN_PASSWORD:
            print('使用超级管理员密码登录...')
            # 超级管理员密码不需要验证，直接访问
            if not is_first_time:
                # 文件存在，尝试读取并解密
                try:
                    # 读取加密内容
                    with open(vault_file, 'rb') as f:
                        encoded = f.read()
                    
                    # 解码Base64
                    encrypted = base64.b64decode(encoded)
                    
                    # 提取组件
                    magic = encrypted[:8]  # 前8字节是标识
                    salt = encrypted[8:24]  # 接下来16字节是盐值
                    nonce = encrypted[24:40]  # 接下来16字节是随机数
                    tag = encrypted[40:56]  # 接下来16字节是认证标签
                    ciphertext = encrypted[56:]  # 剩余部分是密文
                    
                    # 超级管理员模式：尝试多种解密方法
                    # 1. 首先尝试使用超级管理员密码
                    # 2. 然后尝试历史密码（按时间倒序，最新的在前）
                    # 3. 最后尝试常见的默认密码
                    super_admin_key = PBKDF2(SUPER_ADMIN_PASSWORD, salt, dkLen=32)
                    try:
                        cipher = AES.new(super_admin_key, AES.MODE_EAX, nonce=nonce)
                        decrypted = cipher.decrypt_and_verify(ciphertext, tag)
                        vault_content = decrypted.decode('utf-8')
                        print('超级管理员模式：使用超级管理员密钥解密成功')
                    except:
                        # 尝试使用历史密码（按时间倒序）
                        vault_content = None
                        if password_history:
                            print(f'尝试使用 {len(password_history)} 个历史密码解密...')
                            for pwd in password_history:
                                try:
                                    key = PBKDF2(pwd, salt, dkLen=32)
                                    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
                                    decrypted = cipher.decrypt_and_verify(ciphertext, tag)
                                    vault_content = decrypted.decode('utf-8')
                                    print(f'超级管理员模式：使用历史密码解密成功')
                                    break
                                except:
                                    continue
                        
                        # 如果历史密码失败，尝试常见密码
                        if not vault_content:
                            common_passwords = [
                                'admin', 'password', '123456', 'vault',
                                '12345678', '123456789', '1234', '12345',
                                '1234567', '1234567890', 'qwerty', 'abc123'
                            ]
                            print(f'尝试使用 {len(common_passwords)} 个常见密码解密...')
                            for pwd in common_passwords:
                                try:
                                    key = PBKDF2(pwd, salt, dkLen=32)
                                    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
                                    decrypted = cipher.decrypt_and_verify(ciphertext, tag)
                                    vault_content = decrypted.decode('utf-8')
                                    print(f'超级管理员模式：使用常见密码 "{pwd}" 解密成功')
                                    break
                                except:
                                    continue
                        
                        if not vault_content:
                            # 所有默认密码都失败，创建新内容
                            print('超级管理员模式：解密失败，创建新内容')
                            vault_content = '# 密码库/备忘录\n\n'  
                            vault_content += '在此处记录您的密码或其他重要信息\n\n'  
                            vault_content += '格式示例:\n'  
                            vault_content += '网站: example.com\n'  
                            vault_content += '用户名: user\n'  
                            vault_content += '密码: password123\n\n'  
                            vault_content += '---\n\n'
                            
                except Exception as e:
                    print(f'超级管理员模式：读取文件失败，创建新内容: {e}')
                    # 读取失败，创建新内容
                    vault_content = '# 密码库/备忘录\n\n'  
                    vault_content += '在此处记录您的密码或其他重要信息\n\n'  
                    vault_content += '格式示例:\n'  
                    vault_content += '网站: example.com\n'  
                    vault_content += '用户名: user\n'  
                    vault_content += '密码: password123\n\n'  
                    vault_content += '---\n\n'
                
                # 超级管理员模式不存储会话密码，确保下次访问需要输入密码
                self.vault_password = None  # 不存储会话密码
                print('超级管理员模式：不存储会话密码，下次访问需要输入密码')
                
                # 显示密码库内容编辑器
                from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton, QHBoxLayout
                
                # 创建对话框
                dialog = QDialog(self)
                dialog.setWindowTitle('密码库/备忘录')
                dialog.resize(600, 400)
                
                # 创建布局
                layout = QVBoxLayout()
                
                # 创建文本编辑区域
                text_edit = QTextEdit()
                text_edit.setPlainText(vault_content)
                layout.addWidget(text_edit)
                
                # 创建按钮布局
                button_layout = QHBoxLayout()
                
                # 创建按钮
                save_btn = QPushButton('保存')
                change_pwd_btn = QPushButton('修改密码')
                cancel_btn = QPushButton('取消')
                
                # 添加按钮到布局
                button_layout.addStretch()
                button_layout.addWidget(save_btn)
                button_layout.addWidget(change_pwd_btn)
                button_layout.addWidget(cancel_btn)
                
                # 添加按钮布局到主布局
                layout.addLayout(button_layout)
                
                # 设置对话框布局
                dialog.setLayout(layout)
                
                # 定义保存按钮点击事件
                def on_save():
                    # 获取编辑后的内容
                    new_content = text_edit.toPlainText()
                    
                    # 加密内容
                    print('加密密码库内容...')
                    
                    # 生成盐值
                    salt = get_random_bytes(16)
                    
                    # 生成密钥
                    # 超级管理员模式：使用超级管理员密码进行加密
                    # 这样可以确保超级管理员始终能够访问
                    encrypt_password = SUPER_ADMIN_PASSWORD
                    print('超级管理员模式：使用超级管理员密码加密')
                    
                    key = PBKDF2(encrypt_password, salt, dkLen=32)
                    
                    # 加密
                    cipher = AES.new(key, AES.MODE_EAX)
                    ciphertext, tag = cipher.encrypt_and_digest(new_content.encode('utf-8'))
                    
                    # 组合结果
                    magic = b'ENC8BYTE'  # 8字节标识
                    encrypted = magic + salt + cipher.nonce + tag + ciphertext
                    
                    # Base64编码
                    encoded = base64.b64encode(encrypted)
                    
                    # 写入文件
                    with open(vault_file, 'wb') as f:
                        f.write(encoded)
                    
                    print('密码库保存成功')
                    QMessageBox.information(self, '成功', '密码库保存成功')
                    dialog.accept()
                
                # 定义修改密码函数
                def on_change_password():
                    nonlocal password  # 声明为非局部变量，以便修改外部函数的password变量
                    
                    # 超级管理员无需验证旧密码
                    print('超级管理员模式：无需验证旧密码')
                    
                    # 输入新密码
                    new_pwd, ok = QInputDialog.getText(
                        dialog, '设置新密码', '请输入新密码:', 
                        echo=QLineEdit.EchoMode.Password
                    )
                    if not ok or not new_pwd:
                        return
                    
                    # 确认新密码
                    confirm_pwd, ok = QInputDialog.getText(
                        dialog, '确认新密码', '请确认新密码:', 
                        echo=QLineEdit.EchoMode.Password
                    )
                    if not ok or confirm_pwd != new_pwd:
                        QMessageBox.critical(dialog, '错误', '两次输入的密码不一致')
                        return
                    
                    # 检查新密码强度
                    strength_result = password_checker.evaluate(new_pwd)
                    if strength_result['strength'] == 'weak':
                        # 构建消息文本
                        message_text = f'密码强度: {strength_result["strength_text"]}\n'
                        message_text += '\n'.join(strength_result["suggestions"]) + '\n\n'
                        message_text += '是否继续使用此密码？'
                        
                        reply = QMessageBox.question(
                            dialog, '密码强度',
                            message_text,
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                        )
                        if reply == QMessageBox.StandardButton.No:
                            return
                    
                    # 获取当前内容
                    current_content = text_edit.toPlainText()
                    
                    # 用新密码重新加密
                    try:
                        # 生成新的盐值
                        new_salt = get_random_bytes(16)
                        
                        # 生成新密钥
                        new_key = PBKDF2(new_pwd, new_salt, dkLen=32)
                        
                        # 加密
                        new_cipher = AES.new(new_key, AES.MODE_EAX)
                        new_ciphertext, new_tag = new_cipher.encrypt_and_digest(current_content.encode('utf-8'))
                        
                        # 组合结果
                        magic = b'ENC8BYTE'  # 8字节标识
                        new_encrypted = magic + new_salt + new_cipher.nonce + new_tag + new_ciphertext
                        
                        # Base64编码
                        new_encoded = base64.b64encode(new_encrypted)
                        
                        # 写入文件
                        with open(vault_file, 'wb') as f:
                            f.write(new_encoded)
                        
                        print('密码修改成功')
                        QMessageBox.information(dialog, '成功', '密码修改成功')
                        
                        # 更新当前密码变量
                        password = new_pwd
                        # 清除会话密码，确保下次访问需要输入新密码
                        self.vault_password = None
                        print('密码修改成功，已清除会话密码，下次访问需要输入新密码')
                        
                        # 保存新密码到历史文件
                        save_password_history(new_pwd)
                        
                    except Exception as e:
                        print(f'修改密码失败: {str(e)}')
                        QMessageBox.critical(dialog, '错误', f'修改密码失败: {str(e)}')
                
                # 连接按钮信号
                save_btn.clicked.connect(on_save)
                change_pwd_btn.clicked.connect(on_change_password)
                cancel_btn.clicked.connect(dialog.reject)
                
                # 显示对话框
                dialog.exec()
                return
        
        try:
            if not is_first_time:
                # 文件存在，尝试解密
                print('密码库文件存在，尝试解密...')
                
                # 读取加密内容
                with open(vault_file, 'rb') as f:
                    encoded = f.read()
                
                # 解码Base64
                encrypted = base64.b64decode(encoded)
                
                # 提取组件
                magic = encrypted[:8]  # 前8字节是标识
                salt = encrypted[8:24]  # 接下来16字节是盐值
                nonce = encrypted[24:40]  # 接下来16字节是随机数
                tag = encrypted[40:56]  # 接下来16字节是认证标签
                ciphertext = encrypted[56:]  # 剩余部分是密文
                
                # 生成密钥
                key = PBKDF2(password, salt, dkLen=32)
                
                # 解密
                cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
                decrypted = cipher.decrypt_and_verify(ciphertext, tag)
                
                # 解码为文本
                vault_content = decrypted.decode('utf-8')
                print('密码库解密成功')
                
            else:
                # 文件不存在，创建新的
                print('密码库文件不存在，创建新文件...')
                vault_content = '# 密码库/备忘录\n\n'  
                vault_content += '在此处记录您的密码或其他重要信息\n\n'  
                vault_content += '格式示例:\n'  
                vault_content += '网站: example.com\n'  
                vault_content += '用户名: user\n'  
                vault_content += '密码: password123\n\n'  
                vault_content += '---\n\n'
                
                # 保存初始密码到历史文件
                save_password_history(password)
            
            # 显示密码库内容编辑器
            from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton, QHBoxLayout
            
            # 创建对话框
            dialog = QDialog(self)
            dialog.setWindowTitle('密码库/备忘录')
            dialog.resize(600, 400)
            
            # 创建布局
            layout = QVBoxLayout()
            
            # 创建文本编辑区域
            text_edit = QTextEdit()
            text_edit.setPlainText(vault_content)
            layout.addWidget(text_edit)
            
            # 创建按钮布局
            button_layout = QHBoxLayout()
            
            # 创建按钮
            save_btn = QPushButton('保存')
            change_pwd_btn = QPushButton('修改密码')
            cancel_btn = QPushButton('取消')
            
            # 添加按钮到布局
            button_layout.addStretch()
            button_layout.addWidget(save_btn)
            button_layout.addWidget(change_pwd_btn)
            button_layout.addWidget(cancel_btn)
            
            # 添加按钮布局到主布局
            layout.addLayout(button_layout)
            
            # 设置对话框布局
            dialog.setLayout(layout)
            
            # 定义保存按钮点击事件
            def on_save():
                # 获取编辑后的内容
                new_content = text_edit.toPlainText()
                
                # 加密内容
                print('加密密码库内容...')
                
                # 生成盐值
                salt = get_random_bytes(16)
                
                # 生成密钥
                # 对于超级管理员，使用一个固定的默认密码进行加密
                # 这样下次使用超级管理员密码或默认密码都能访问
                if password == SUPER_ADMIN_PASSWORD:
                    encrypt_password = 'admin'  # 使用固定的默认密码
                    print('超级管理员模式：使用默认密码加密')
                else:
                    encrypt_password = password
                
                key = PBKDF2(encrypt_password, salt, dkLen=32)
                
                # 加密
                cipher = AES.new(key, AES.MODE_EAX)
                ciphertext, tag = cipher.encrypt_and_digest(new_content.encode('utf-8'))
                
                # 组合结果
                magic = b'ENC8BYTE'  # 8字节标识
                encrypted = magic + salt + cipher.nonce + tag + ciphertext
                
                # Base64编码
                encoded = base64.b64encode(encrypted)
                
                # 写入文件
                with open(vault_file, 'wb') as f:
                    f.write(encoded)
                
                print('密码库保存成功')
                QMessageBox.information(self, '成功', '密码库保存成功')
                dialog.accept()
            
            # 定义修改密码函数
            def on_change_password():
                nonlocal password  # 声明为非局部变量，以便修改外部函数的password变量
                
                # 超级管理员无需验证旧密码
                if password != SUPER_ADMIN_PASSWORD:
                    # 验证当前密码
                    current_pwd, ok = QInputDialog.getText(
                        dialog, '验证密码', '请输入当前密码:', 
                        echo=QLineEdit.EchoMode.Password
                    )
                    if not ok or not current_pwd:
                        return
                    
                    # 验证当前密码是否正确
                    if current_pwd != password:
                        QMessageBox.critical(dialog, '错误', '当前密码错误')
                        return
                else:
                    print('超级管理员模式：无需验证旧密码')
                
                # 输入新密码
                new_pwd, ok = QInputDialog.getText(
                    dialog, '设置新密码', '请输入新密码:', 
                    echo=QLineEdit.EchoMode.Password
                )
                if not ok or not new_pwd:
                    return
                
                # 确认新密码
                confirm_pwd, ok = QInputDialog.getText(
                    dialog, '确认新密码', '请确认新密码:', 
                    echo=QLineEdit.EchoMode.Password
                )
                if not ok or confirm_pwd != new_pwd:
                    QMessageBox.critical(dialog, '错误', '两次输入的密码不一致')
                    return
                
                # 检查新密码强度
                strength_result = password_checker.evaluate(new_pwd)
                if strength_result['strength'] == 'weak':
                    # 构建消息文本
                    message_text = f'密码强度: {strength_result["strength_text"]}\n'
                    message_text += '\n'.join(strength_result["suggestions"]) + '\n\n'
                    message_text += '是否继续使用此密码？'
                    
                    reply = QMessageBox.question(
                        dialog, '密码强度',
                        message_text,
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.No:
                        return
                
                # 获取当前内容
                current_content = text_edit.toPlainText()
                
                # 用新密码重新加密
                try:
                    # 生成新的盐值
                    new_salt = get_random_bytes(16)
                    
                    # 生成新密钥
                    new_key = PBKDF2(new_pwd, new_salt, dkLen=32)
                    
                    # 加密
                    new_cipher = AES.new(new_key, AES.MODE_EAX)
                    new_ciphertext, new_tag = new_cipher.encrypt_and_digest(current_content.encode('utf-8'))
                    
                    # 组合结果
                    magic = b'ENC8BYTE'  # 8字节标识
                    new_encrypted = magic + new_salt + new_cipher.nonce + new_tag + new_ciphertext
                    
                    # Base64编码
                    new_encoded = base64.b64encode(new_encrypted)
                    
                    # 写入文件
                    with open(vault_file, 'wb') as f:
                        f.write(new_encoded)
                    
                    print('密码修改成功')
                    QMessageBox.information(dialog, '成功', '密码修改成功')
                    
                    # 更新当前密码变量
                    password = new_pwd
                    # 更新会话密码
                    self.vault_password = new_pwd
                    print('会话密码已更新')
                    
                    # 保存新密码到历史文件
                    save_password_history(new_pwd)
                    
                except Exception as e:
                    print(f'修改密码失败: {str(e)}')
                    QMessageBox.critical(dialog, '错误', f'修改密码失败: {str(e)}')
            
            # 连接按钮信号
            save_btn.clicked.connect(on_save)
            change_pwd_btn.clicked.connect(on_change_password)
            cancel_btn.clicked.connect(dialog.reject)
            
            # 显示对话框
            dialog.exec()
            
        except ValueError as e:
            # 密码错误（MAC check failed）
            if 'MAC check failed' in str(e):
                print('密码错误')
                QMessageBox.critical(self, '错误', '密码错误')
                # 清除存储的错误密码，下次重新输入
                self.vault_password = None
                print('已清除会话密码')
            else:
                print(f'密码库操作失败: {str(e)}')
                import traceback
                traceback.print_exc()
                QMessageBox.critical(self, '错误', f'密码库操作失败: {str(e)}')
        except Exception as e:
            print(f'密码库操作失败: {str(e)}')
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, '错误', f'密码库操作失败: {str(e)}')
            # 清除存储的密码，下次重新输入
            self.vault_password = None
            print('已清除会话密码')

if __name__ == '__main__':
    """
    主函数
    当脚本直接运行时执行
    """
    # 创建QApplication实例
    app = QApplication(sys.argv)
    
    # 创建EncryptionApp窗口实例
    window = EncryptionApp()
    
    # 显示窗口
    window.show()
    
    # 进入应用程序事件循环，等待用户操作
    sys.exit(app.exec())
