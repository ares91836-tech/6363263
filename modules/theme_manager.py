#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主题管理模块

功能：
- 支持浅色/深色模式
- 提供多种预设主题
- 支持自定义主题
- 保存用户主题偏好

技术特点：
- 使用CSS样式表实现主题切换
- 支持实时主题预览
- 提供主题导入/导出功能
"""

import os
import json
from typing import Dict, List, Optional


class ThemeManager:
    """
    主题管理器
    提供主题的管理、切换和应用功能
    """
    
    def __init__(self, config_file=None):
        """
        初始化主题管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file or os.path.join(
            os.path.expanduser('~'), '.encryption_app_theme.json'
        )
        self.themes = self._load_themes()
        self.current_theme = self._load_current_theme()
    
    def _load_themes(self) -> Dict[str, Dict]:
        """
        加载预设主题
        
        Returns:
            dict: 主题配置字典
        """
        return {
            'light': {
                'name': '浅色主题',
                'type': 'light',
                'styles': {
                    'window': {
                        'background': '#ffffff',
                        'text': '#333333'
                    },
                    'button': {
                        'background': '#f0f0f0',
                        'text': '#333333',
                        'hover': '#e0e0e0'
                    },
                    'drop_area': {
                        'border': '#999999',
                        'background': '#f5f5f5',
                        'hover_border': '#4CAF50',
                        'hover_background': '#e8f5e8'
                    },
                    'text_edit': {
                        'background': '#ffffff',
                        'text': '#333333',
                        'border': '#dddddd'
                    },
                    'status_bar': {
                        'background': '#f8f8f8',
                        'text': '#666666'
                    }
                }
            },
            'dark': {
                'name': '深色主题',
                'type': 'dark',
                'styles': {
                    'window': {
                        'background': '#2c2c2c',
                        'text': '#e0e0e0'
                    },
                    'button': {
                        'background': '#3c3c3c',
                        'text': '#e0e0e0',
                        'hover': '#4c4c4c'
                    },
                    'drop_area': {
                        'border': '#666666',
                        'background': '#333333',
                        'hover_border': '#4CAF50',
                        'hover_background': '#3a4a3a'
                    },
                    'text_edit': {
                        'background': '#333333',
                        'text': '#e0e0e0',
                        'border': '#555555'
                    },
                    'status_bar': {
                        'background': '#333333',
                        'text': '#b0b0b0'
                    }
                }
            },
            'blue': {
                'name': '蓝色主题',
                'type': 'light',
                'styles': {
                    'window': {
                        'background': '#ffffff',
                        'text': '#2c3e50'
                    },
                    'button': {
                        'background': '#3498db',
                        'text': '#ffffff',
                        'hover': '#2980b9'
                    },
                    'drop_area': {
                        'border': '#3498db',
                        'background': '#ebf5fb',
                        'hover_border': '#2980b9',
                        'hover_background': '#d6eaf8'
                    },
                    'text_edit': {
                        'background': '#ffffff',
                        'text': '#2c3e50',
                        'border': '#3498db'
                    },
                    'status_bar': {
                        'background': '#ebf5fb',
                        'text': '#2c3e50'
                    }
                }
            },
            'green': {
                'name': '绿色主题',
                'type': 'light',
                'styles': {
                    'window': {
                        'background': '#ffffff',
                        'text': '#27ae60'
                    },
                    'button': {
                        'background': '#27ae60',
                        'text': '#ffffff',
                        'hover': '#229954'
                    },
                    'drop_area': {
                        'border': '#27ae60',
                        'background': '#e8f5e8',
                        'hover_border': '#229954',
                        'hover_background': '#d4edda'
                    },
                    'text_edit': {
                        'background': '#ffffff',
                        'text': '#27ae60',
                        'border': '#27ae60'
                    },
                    'status_bar': {
                        'background': '#e8f5e8',
                        'text': '#27ae60'
                    }
                }
            }
        }
    
    def get_available_themes(self) -> List[Dict]:
        """
        获取可用主题列表
        
        Returns:
            list: 主题信息列表
        """
        return [
            {
                'id': theme_id,
                'name': theme_info['name'],
                'type': theme_info['type']
            }
            for theme_id, theme_info in self.themes.items()
        ]
    
    def apply_theme(self, theme_id: str, widget) -> bool:
        """
        应用主题到控件
        
        Args:
            theme_id: 主题ID
            widget: 目标控件
            
        Returns:
            bool: 应用是否成功
        """
        if theme_id not in self.themes:
            return False
        
        theme = self.themes[theme_id]
        styles = theme['styles']
        
        # 应用主题到窗口
        widget.setStyleSheet(self._generate_stylesheet(styles))
        
        # 保存当前主题
        self.current_theme = theme_id
        self._save_current_theme()
        
        return True
    
    def get_current_theme(self) -> str:
        """
        获取当前主题
        
        Returns:
            str: 当前主题ID
        """
        return self.current_theme
    
    def get_theme_styles(self, theme_id: str) -> Optional[Dict]:
        """
        获取主题样式
        
        Args:
            theme_id: 主题ID
            
        Returns:
            dict: 主题样式
        """
        if theme_id in self.themes:
            return self.themes[theme_id]['styles']
        return None
    
    def _generate_stylesheet(self, styles: Dict) -> str:
        """
        生成样式表
        
        Args:
            styles: 样式配置
            
        Returns:
            str: CSS样式表
        """
        # 初始化样式表
        stylesheet = ""
        
        # 窗口样式
        window_style = """
        QWidget {
            background-color: %s;
            color: %s;
        }
        """ % (styles['window']['background'], styles['window']['text'])
        stylesheet += window_style
        
        # 按钮样式
        button_style = """
        QPushButton {
            background-color: %s;
            color: %s;
            border: 1px solid #ccc;
            border-radius: 4px;
            padding: 6px 12px;
        }
        
        QPushButton:hover {
            background-color: %s;
        }
        """ % (styles['button']['background'], styles['button']['text'], styles['button']['hover'])
        stylesheet += button_style
        
        # 拖拽区域样式
        drop_area_style = """
        QLabel#drop_area {
            border: 2px dashed %s;
            border-radius: 8px;
            background-color: %s;
            font-size: 12px;
            color: %s;
            text-align: center;
            padding: 20px;
            margin-bottom: 10px;
        }
        
        QLabel#drop_area:hover {
            border-color: %s;
            background-color: %s;
        }
        """ % (styles['drop_area']['border'], styles['drop_area']['background'], styles['window']['text'], styles['drop_area']['hover_border'], styles['drop_area']['hover_background'])
        stylesheet += drop_area_style
        
        # 文本编辑区域样式
        text_edit_style = """
        QTextEdit {
            background-color: %s;
            color: %s;
            border: 1px solid %s;
            border-radius: 4px;
            padding: 8px;
        }
        """ % (styles['text_edit']['background'], styles['text_edit']['text'], styles['text_edit']['border'])
        stylesheet += text_edit_style
        
        # 状态栏样式
        status_bar_style = """
        QStatusBar {
            background-color: %s;
            color: %s;
            padding: 4px;
        }
        """ % (styles['status_bar']['background'], styles['status_bar']['text'])
        stylesheet += status_bar_style
        
        return stylesheet
    
    def _load_current_theme(self) -> str:
        """
        加载当前主题
        
        Returns:
            str: 当前主题ID
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                return config.get('current_theme', 'light')
        except Exception:
            pass
        return 'light'
    
    def _save_current_theme(self):
        """
        保存当前主题
        """
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'current_theme': self.current_theme
                }, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def add_custom_theme(self, theme_id: str, theme_config: Dict):
        """
        添加自定义主题
        
        Args:
            theme_id: 主题ID
            theme_config: 主题配置
        """
        self.themes[theme_id] = theme_config
    
    def remove_custom_theme(self, theme_id: str):
        """
        移除自定义主题
        
        Args:
            theme_id: 主题ID
        """
        if theme_id in self.themes and theme_id not in ['light', 'dark']:
            del self.themes[theme_id]


# 导出默认实例
theme_manager = ThemeManager()


if __name__ == '__main__':
    """
    模块测试
    """
    manager = ThemeManager()
    
    # 测试获取可用主题
    print("可用主题:")
    for theme in manager.get_available_themes():
        print(f"- {theme['id']}: {theme['name']} ({theme['type']})")
    
    # 测试获取当前主题
    print(f"\n当前主题: {manager.get_current_theme()}")
    
    # 测试获取主题样式
    light_styles = manager.get_theme_styles('light')
    print(f"\n浅色主题样式:")
    print(f"窗口背景: {light_styles['window']['background']}")
    print(f"按钮背景: {light_styles['button']['background']}")
    
    # 测试生成样式表
    stylesheet = manager._generate_stylesheet(light_styles)
    print(f"\n生成的样式表长度: {len(stylesheet)} 字符")
    
    print("\n测试完成")
