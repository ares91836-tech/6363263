#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块

功能：
- 管理软件的全局配置
- 支持配置的保存和加载
- 提供默认配置值
- 支持配置的验证和迁移

技术特点：
- 使用JSON格式存储配置
- 支持配置的版本控制
- 提供配置的备份和恢复
"""

import os
import json
import shutil
from typing import Dict, Optional, Any


class ConfigManager:
    """
    配置管理器
    提供配置的管理、保存和加载功能
    """
    
    def __init__(self, config_file=None):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.version = "1.0.0"
        self.config_file = config_file or os.path.join(
            os.path.expanduser('~'), '.encryption_app_config.json'
        )
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """
        加载配置文件
        
        Returns:
            dict: 配置字典
        """
        # 默认配置
        default_config = {
            'version': self.version,
            'general': {
                'max_history': 20,
                'max_workers': 4,
                'default_theme': 'light'
            },
            'encryption': {
                'algorithm': 'AES-256',
                'key_derivation': 'PBKDF2',
                'salt_length': 16,
                'iterations': 100000
            },
            'ui': {
                'window': {
                    'width': 800,
                    'height': 600
                },
                'language': 'zh_CN'
            }
        }
        
        # 尝试加载配置文件
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                
                # 合并配置，保留用户设置，同时更新默认值
                return self._merge_configs(default_config, loaded_config)
            except Exception:
                # 配置文件损坏，使用默认配置
                return default_config
        
        return default_config
    
    def _merge_configs(self, default: Dict, user: Dict) -> Dict:
        """
        合并配置
        
        Args:
            default: 默认配置
            user: 用户配置
            
        Returns:
            dict: 合并后的配置
        """
        merged = default.copy()
        
        for key, value in user.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_configs(merged[key], value)
            else:
                merged[key] = value
        
        return merged
    
    def get(self, key: str, default: Optional[Any] = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键，支持点号分隔的路径
            default: 默认值
            
        Returns:
            Any: 配置值
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """
        设置配置值
        
        Args:
            key: 配置键，支持点号分隔的路径
            value: 配置值
        """
        keys = key.split('.')
        config = self.config
        
        # 导航到配置路径
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # 设置值
        config[keys[-1]] = value
        
        # 保存配置
        self.save()
    
    def save(self):
        """
        保存配置到文件
        """
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception:
            # 保存失败，忽略
            pass
    
    def reset(self):
        """
        重置配置到默认值
        """
        self.config = self._load_config()
        self.save()
    
    def backup(self, backup_file: Optional[str] = None) -> bool:
        """
        备份配置
        
        Args:
            backup_file: 备份文件路径
            
        Returns:
            bool: 备份是否成功
        """
        if not backup_file:
            backup_file = f"{self.config_file}.bak"
        
        try:
            shutil.copy2(self.config_file, backup_file)
            return True
        except Exception:
            return False
    
    def restore(self, backup_file: Optional[str] = None) -> bool:
        """
        恢复配置
        
        Args:
            backup_file: 备份文件路径
            
        Returns:
            bool: 恢复是否成功
        """
        if not backup_file:
            backup_file = f"{self.config_file}.bak"
        
        if not os.path.exists(backup_file):
            return False
        
        try:
            shutil.copy2(backup_file, self.config_file)
            self.config = self._load_config()
            return True
        except Exception:
            return False
    
    def validate(self) -> bool:
        """
        验证配置的有效性
        
        Returns:
            bool: 配置是否有效
        """
        try:
            # 检查必要的配置项
            required_keys = [
                'version',
                'general.max_history',
                'general.max_workers',
                'encryption.algorithm',
                'ui.window.width',
                'ui.window.height'
            ]
            
            for key in required_keys:
                if self.get(key) is None:
                    return False
            
            return True
        except Exception:
            return False
    
    def get_all(self) -> Dict:
        """
        获取所有配置
        
        Returns:
            dict: 完整的配置字典
        """
        return self.config.copy()
    
    def set_all(self, config: Dict):
        """
        设置所有配置
        
        Args:
            config: 完整的配置字典
        """
        self.config = config
        self.save()


# 导出默认实例
config_manager = ConfigManager()


if __name__ == '__main__':
    """
    模块测试
    """
    manager = ConfigManager()
    
    # 测试获取配置
    print("测试获取配置...")
    max_history = manager.get('general.max_history')
    print(f"最大历史记录数: {max_history}")
    
    # 测试设置配置
    print("\n测试设置配置...")
    manager.set('general.max_history', 30)
    print(f"更新后最大历史记录数: {manager.get('general.max_history')}")
    
    # 测试获取不存在的配置
    print("\n测试获取不存在的配置...")
    non_existent = manager.get('non_existent_key', '默认值')
    print(f"不存在的配置: {non_existent}")
    
    # 测试备份和恢复
    print("\n测试备份配置...")
    backup_result = manager.backup()
    print(f"备份成功: {backup_result}")
    
    # 测试验证
    print("\n测试验证配置...")
    validation_result = manager.validate()
    print(f"配置有效: {validation_result}")
    
    print("\n测试完成")
