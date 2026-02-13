#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
进度管理模块

功能：
- 提供进度条显示功能
- 支持处理时间估计
- 支持取消操作
- 提供进度回调机制

技术特点：
- 使用QProgressDialog实现可视化进度
- 支持自定义进度条样式
- 提供详细的进度信息
"""

import time
from PyQt6.QtWidgets import QProgressDialog, QApplication
from PyQt6.QtCore import Qt
from typing import Optional, Callable


class ProgressManager:
    """
    进度管理器
    提供进度显示和管理功能
    """
    
    def __init__(self):
        """
        初始化进度管理器
        """
        self.progress_dialog = None
        self.start_time = 0
        self.current_progress = 0
        self.total_steps = 100
        self.canceled = False
        self._callback = None
    
    def show_progress(self, title: str = '处理中', label: str = '请稍候...', total: int = 100):
        """
        显示进度对话框
        
        Args:
            title: 对话框标题
            label: 对话框标签
            total: 总进度值
        """
        # 确保应用程序实例存在
        if not QApplication.instance():
            app = QApplication([])
        
        # 创建进度对话框
        self.progress_dialog = QProgressDialog(label, "取消", 0, total)
        self.progress_dialog.setWindowTitle(title)
        self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress_dialog.setMinimumDuration(500)  # 500ms后显示
        self.progress_dialog.setValue(0)
        
        # 连接取消信号
        self.progress_dialog.canceled.connect(self._on_cancel)
        
        # 记录开始时间
        self.start_time = time.time()
        self.current_progress = 0
        self.total_steps = total
        self.canceled = False
    
    def update_progress(self, value: int, label: Optional[str] = None):
        """
        更新进度
        
        Args:
            value: 当前进度值
            label: 可选的标签文本
        """
        if not self.progress_dialog:
            return
        
        # 更新进度值
        self.current_progress = min(value, self.total_steps)
        self.progress_dialog.setValue(self.current_progress)
        
        # 更新标签
        if label:
            self.progress_dialog.setLabelText(label)
        else:
            # 生成默认标签，包含进度和估计时间
            percent = int(self.current_progress / self.total_steps * 100)
            elapsed_time = time.time() - self.start_time
            
            if self.current_progress > 0:
                # 估计剩余时间
                estimated_total = (elapsed_time / self.current_progress) * self.total_steps
                remaining_time = estimated_total - elapsed_time
                time_label = self._format_time(remaining_time)
                self.progress_dialog.setLabelText(f'处理进度: {percent}% (剩余约 {time_label})')
            else:
                self.progress_dialog.setLabelText(f'处理进度: {percent}%')
        
        # 处理事件循环
        QApplication.processEvents()
        
        # 调用回调函数
        if self._callback:
            self._callback(self.current_progress)
    
    def set_callback(self, callback: Callable[[int], None]):
        """
        设置进度回调函数
        
        Args:
            callback: 回调函数，接收当前进度值
        """
        self._callback = callback
    
    def close_progress(self):
        """
        关闭进度对话框
        """
        if self.progress_dialog:
            self.progress_dialog.close()
            self.progress_dialog = None
        self.canceled = False
    
    def is_canceled(self) -> bool:
        """
        检查操作是否被取消
        
        Returns:
            bool: 是否已取消
        """
        return self.canceled
    
    def _on_cancel(self):
        """
        处理取消操作
        """
        self.canceled = True
        if self.progress_dialog:
            self.progress_dialog.close()
    
    def _format_time(self, seconds: float) -> str:
        """
        格式化时间
        
        Args:
            seconds: 秒数
            
        Returns:
            str: 格式化的时间字符串
        """
        if seconds < 60:
            return f'{int(seconds)}秒'
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f'{minutes}分{secs}秒'
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f'{hours}时{minutes}分'
    
    def wrap_function(self, func, *args, **kwargs):
        """
        包装函数，自动显示进度
        
        Args:
            func: 要执行的函数
            *args: 函数参数
            **kwargs: 函数关键字参数
            
        Returns:
            函数执行结果
        """
        # 显示进度
        self.show_progress()
        
        # 创建进度回调函数
        def progress_callback(progress):
            self.update_progress(progress)
            return not self.is_canceled()
        
        # 将回调函数传递给被包装函数
        if 'progress_callback' in kwargs:
            original_callback = kwargs['progress_callback']
            
            def wrapped_callback(progress):
                self.update_progress(progress)
                return original_callback(progress) and not self.is_canceled()
            
            kwargs['progress_callback'] = wrapped_callback
        else:
            kwargs['progress_callback'] = progress_callback
        
        # 执行函数
        try:
            result = func(*args, **kwargs)
        finally:
            self.close_progress()
        
        return result


# 导出默认实例
progress_manager = ProgressManager()


if __name__ == '__main__':
    """
    模块测试
    """
    import time
    
    manager = ProgressManager()
    
    # 测试基本功能
    print("测试进度管理器...")
    manager.show_progress("测试", "正在处理...", 100)
    
    # 模拟进度更新
    for i in range(101):
        time.sleep(0.05)
        manager.update_progress(i)
        if manager.is_canceled():
            print("操作被取消")
            break
    
    manager.close_progress()
    print("测试完成")
