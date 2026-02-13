#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量处理模块

功能：
- 支持同时加密/解密多个文件
- 支持处理整个文件夹
- 提供批量操作的进度跟踪
- 支持自定义处理选项

技术特点：
- 使用多线程提高处理效率
- 提供详细的处理结果报告
- 支持错误处理和恢复
"""

import os
import concurrent.futures
from typing import List, Dict, Tuple


class BatchProcessor:
    """
    批量文件处理器
    提供多文件和文件夹的批量处理功能
    """
    
    def __init__(self, max_workers=4):
        """
        初始化批量处理器
        
        Args:
            max_workers: 最大线程数
        """
        self.max_workers = max_workers
        self._progress_callback = None
        self._cancel_flag = False
    
    def process_files(self, files: List[str], operation: str, password: str, **kwargs):
        """
        批量处理文件
        
        Args:
            files: 文件路径列表
            operation: 操作类型 ('encrypt' 或 'decrypt')
            password: 密码
            **kwargs: 额外参数
            
        Returns:
            dict: 处理结果
        """
        results = {
            'total': len(files),
            'success': 0,
            'failed': 0,
            'details': []
        }
        
        processed_count = 0
        total_files = len(files)
        
        # 使用线程池处理文件
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有任务
            future_to_file = {
                executor.submit(self._process_single_file, file_path, operation, password, **kwargs): file_path
                for file_path in files
            }
            
            # 处理完成的任务
            for future in concurrent.futures.as_completed(future_to_file):
                if self._cancel_flag:
                    executor.shutdown(wait=False)
                    break
                
                file_path = future_to_file[future]
                try:
                    result = future.result()
                    results['details'].append(result)
                    if result['success']:
                        results['success'] += 1
                    else:
                        results['failed'] += 1
                except Exception as e:
                    results['details'].append({
                        'file': file_path,
                        'success': False,
                        'error': str(e)
                    })
                    results['failed'] += 1
                
                # 更新进度
                processed_count += 1
                if self._progress_callback:
                    self._progress_callback(processed_count / total_files * 100)
        
        return results
    
    def process_folder(self, folder: str, operation: str, password: str, **kwargs):
        """
        批量处理文件夹
        
        Args:
            folder: 文件夹路径
            operation: 操作类型 ('encrypt' 或 'decrypt')
            password: 密码
            **kwargs: 额外参数
            
        Returns:
            dict: 处理结果
        """
        # 收集文件夹中的所有文件
        files = []
        for root, _, filenames in os.walk(folder):
            for filename in filenames:
                file_path = os.path.join(root, filename)
                files.append(file_path)
        
        # 处理收集到的文件
        return self.process_files(files, operation, password, **kwargs)
    
    def _process_single_file(self, file_path: str, operation: str, password: str, **kwargs):
        """
        处理单个文件
        
        Args:
            file_path: 文件路径
            operation: 操作类型
            password: 密码
            **kwargs: 额外参数
            
        Returns:
            dict: 处理结果
        """
        try:
            # 这里应该调用实际的加密/解密函数
            # 由于这是一个独立模块，我们使用占位符实现
            # 实际集成时需要替换为真实的加密/解密逻辑
            
            # 模拟处理
            import time
            time.sleep(0.1)  # 模拟处理时间
            
            if operation == 'encrypt':
                # 模拟加密操作
                result = {
                    'file': file_path,
                    'operation': 'encrypt',
                    'success': True,
                    'message': '加密成功'
                }
            elif operation == 'decrypt':
                # 模拟解密操作
                result = {
                    'file': file_path,
                    'operation': 'decrypt',
                    'success': True,
                    'message': '解密成功'
                }
            else:
                result = {
                    'file': file_path,
                    'operation': operation,
                    'success': False,
                    'error': '不支持的操作类型'
                }
            
            return result
            
        except Exception as e:
            return {
                'file': file_path,
                'operation': operation,
                'success': False,
                'error': str(e)
            }
    
    def set_progress_callback(self, callback):
        """
        设置进度回调函数
        
        Args:
            callback: 进度回调函数，接收进度百分比作为参数
        """
        self._progress_callback = callback
    
    def cancel(self):
        """
        取消批量处理
        """
        self._cancel_flag = True
    
    def reset(self):
        """
        重置处理器状态
        """
        self._cancel_flag = False
        self._progress_callback = None
    
    def get_supported_extensions(self):
        """
        获取支持的文件扩展名
        
        Returns:
            list: 支持的扩展名列表
        """
        return ['.txt', '.docx', '.xlsx', '.pdf', '.md']
    
    def filter_supported_files(self, files: List[str]):
        """
        过滤出支持的文件
        
        Args:
            files: 文件路径列表
            
        Returns:
            list: 支持的文件路径列表
        """
        supported_extensions = self.get_supported_extensions()
        return [
            file_path for file_path in files
            if any(file_path.lower().endswith(ext) for ext in supported_extensions)
        ]


# 导出默认实例
batch_processor = BatchProcessor()


if __name__ == '__main__':
    """
    模块测试
    """
    processor = BatchProcessor(max_workers=2)
    
    # 测试进度回调
    def progress_callback(progress):
        print(f"处理进度: {progress:.1f}%")
    
    processor.set_progress_callback(progress_callback)
    
    # 测试文件列表
    test_files = [
        __file__,  # 当前文件
        os.path.join(os.path.dirname(__file__), '__init__.py')  # 初始化文件
    ]
    
    print("测试批量加密...")
    encrypt_result = processor.process_files(test_files, 'encrypt', 'test_password')
    print(f"加密结果: {encrypt_result}")
    
    print("\n测试批量解密...")
    decrypt_result = processor.process_files(test_files, 'decrypt', 'test_password')
    print(f"解密结果: {decrypt_result}")
    
    print("\n测试文件夹处理...")
    test_folder = os.path.dirname(__file__)
    folder_result = processor.process_folder(test_folder, 'encrypt', 'test_password')
    print(f"文件夹处理结果: {folder_result}")
    
    print("\n测试完成")
