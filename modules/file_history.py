#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件历史记录模块

功能：
- 记录最近处理的文件列表
- 支持快速重新访问和处理
- 提供文件历史管理功能
- 支持历史记录的导入/导出

技术特点：
- 使用JSON格式存储历史记录
- 支持自定义历史记录数量
- 提供文件状态跟踪
"""

import os
import json
import time
from typing import List, Dict, Optional


class FileHistoryManager:
    """
    文件历史记录管理器
    提供文件历史的记录、管理和访问功能
    """
    
    def __init__(self, max_history=20, history_file=None):
        """
        初始化文件历史记录管理器
        
        Args:
            max_history: 最大历史记录数量
            history_file: 历史记录文件路径
        """
        self.max_history = max_history
        self.history_file = history_file or os.path.join(
            os.path.expanduser('~'), '.encryption_app_history.json'
        )
        self.history = self._load_history()
    
    def add_file(self, file_path: str, operation: str, success: bool = True):
        """
        添加文件到历史记录
        
        Args:
            file_path: 文件路径
            operation: 操作类型 ('encrypt' 或 'decrypt')
            success: 操作是否成功
        """
        # 移除已存在的相同文件记录
        self.history = [
            record for record in self.history
            if record['file_path'] != file_path
        ]
        
        # 创建新的历史记录
        new_record = {
            'file_path': file_path,
            'operation': operation,
            'success': success,
            'timestamp': time.time(),
            'file_name': os.path.basename(file_path),
            'file_size': self._get_file_size(file_path)
        }
        
        # 添加到历史记录开头
        self.history.insert(0, new_record)
        
        # 限制历史记录数量
        self.history = self.history[:self.max_history]
        
        # 保存历史记录
        self._save_history()
    
    def get_history(self, limit: Optional[int] = None) -> List[Dict]:
        """
        获取历史记录
        
        Args:
            limit: 限制返回的记录数量
            
        Returns:
            list: 历史记录列表
        """
        if limit:
            return self.history[:limit]
        return self.history.copy()
    
    def get_recent_files(self, days: int = 7) -> List[Dict]:
        """
        获取最近几天的文件
        
        Args:
            days: 天数
            
        Returns:
            list: 最近文件列表
        """
        cutoff_time = time.time() - (days * 24 * 3600)
        return [
            record for record in self.history
            if record['timestamp'] > cutoff_time
        ]
    
    def clear_history(self):
        """
        清空历史记录
        """
        self.history = []
        self._save_history()
    
    def remove_file(self, file_path: str):
        """
        从历史记录中移除指定文件
        
        Args:
            file_path: 文件路径
        """
        self.history = [
            record for record in self.history
            if record['file_path'] != file_path
        ]
        self._save_history()
    
    def export_history(self, export_file: str):
        """
        导出历史记录
        
        Args:
            export_file: 导出文件路径
        """
        try:
            with open(export_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False
    
    def import_history(self, import_file: str):
        """
        导入历史记录
        
        Args:
            import_file: 导入文件路径
        """
        try:
            with open(import_file, 'r', encoding='utf-8') as f:
                imported_history = json.load(f)
            
            # 合并历史记录
            for record in imported_history:
                if record not in self.history:
                    self.history.append(record)
            
            # 按时间排序并限制数量
            self.history.sort(key=lambda x: x['timestamp'], reverse=True)
            self.history = self.history[:self.max_history]
            
            self._save_history()
            return True
        except Exception:
            return False
    
    def _load_history(self) -> List[Dict]:
        """
        从文件加载历史记录
        
        Returns:
            list: 历史记录列表
        """
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
                # 验证历史记录格式
                return [
                    record for record in history
                    if isinstance(record, dict) and 'file_path' in record
                ]
        except Exception:
            pass
        return []
    
    def _save_history(self):
        """
        保存历史记录到文件
        """
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def _get_file_size(self, file_path: str) -> int:
        """
        获取文件大小
        
        Args:
            file_path: 文件路径
            
        Returns:
            int: 文件大小（字节）
        """
        try:
            return os.path.getsize(file_path)
        except Exception:
            return 0
    
    def get_file_size_display(self, size_bytes: int) -> str:
        """
        获取文件大小的可读显示
        
        Args:
            size_bytes: 文件大小（字节）
            
        Returns:
            str: 可读的文件大小
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def get_timestamp_display(self, timestamp: float) -> str:
        """
        获取时间戳的可读显示
        
        Args:
            timestamp: 时间戳
            
        Returns:
            str: 可读的时间
        """
        return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(timestamp))
    
    def get_operation_display(self, operation: str) -> str:
        """
        获取操作类型的可读显示
        
        Args:
            operation: 操作类型
            
        Returns:
            str: 可读的操作类型
        """
        mapping = {
            'encrypt': '加密',
            'decrypt': '解密'
        }
        return mapping.get(operation, operation)


# 导出默认实例
file_history_manager = FileHistoryManager()


if __name__ == '__main__':
    """
    模块测试
    """
    manager = FileHistoryManager(max_history=5)
    
    # 添加测试记录
    test_file = __file__
    manager.add_file(test_file, 'encrypt', True)
    manager.add_file(test_file, 'decrypt', True)
    
    # 测试获取历史记录
    print("所有历史记录:")
    for i, record in enumerate(manager.get_history()):
        print(f"{i+1}. {record['file_name']} - {manager.get_operation_display(record['operation'])}")
        print(f"   时间: {manager.get_timestamp_display(record['timestamp'])}")
        print(f"   大小: {manager.get_file_size_display(record['file_size'])}")
        print(f"   成功: {record['success']}")
    
    # 测试获取最近文件
    print("\n最近文件:")
    recent_files = manager.get_recent_files(days=1)
    for record in recent_files:
        print(f"- {record['file_name']}")
    
    # 测试清除历史记录
    # manager.clear_history()
    # print("\n清除后历史记录数量:", len(manager.get_history()))
    
    print("\n测试完成")
