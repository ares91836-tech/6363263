#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
密码强度检测模块

功能：
- 实时评估用户输入密码的强度
- 提供密码强度等级和详细分析
- 生成密码强度改进建议
- 支持自定义密码强度规则

算法：
- 基于长度、复杂度、多样性等因素综合评估
- 使用加权评分系统计算密码强度
- 提供直观的强度等级划分
"""

import re


class PasswordStrengthChecker:
    """
    密码强度检测类
    提供密码强度评估和建议功能
    """
    
    def __init__(self):
        """
        初始化密码强度检测类
        设置评分规则和阈值
        """
        # 评分权重
        self.weights = {
            'length': 0.3,          # 长度权重
            'uppercase': 0.15,      # 大写字母权重
            'lowercase': 0.15,      # 小写字母权重
            'digits': 0.15,         # 数字权重
            'special': 0.25         # 特殊字符权重
        }
        
        # 强度等级阈值
        self.thresholds = {
            'weak': 0.4,            # 弱密码阈值
            'medium': 0.7,          # 中等密码阈值
            'strong': 1.0           # 强密码阈值
        }
        
        # 特殊字符集
        self.special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    def evaluate(self, password):
        """
        评估密码强度
        
        Args:
            password: 待评估的密码字符串
            
        Returns:
            dict: 包含强度评分、等级和详细分析的字典
        """
        if not password:
            return {
                'score': 0.0,
                'strength': 'weak',
                'strength_text': '弱',
                'analysis': {
                    'length': 0,
                    'has_uppercase': False,
                    'has_lowercase': False,
                    'has_digits': False,
                    'has_special': False
                },
                'suggestions': ['请输入密码']
            }
        
        # 计算各项评分
        length_score = self._calculate_length_score(password)
        uppercase_score = self._calculate_uppercase_score(password)
        lowercase_score = self._calculate_lowercase_score(password)
        digits_score = self._calculate_digits_score(password)
        special_score = self._calculate_special_score(password)
        
        # 计算加权总分
        total_score = (
            length_score * self.weights['length'] +
            uppercase_score * self.weights['uppercase'] +
            lowercase_score * self.weights['lowercase'] +
            digits_score * self.weights['digits'] +
            special_score * self.weights['special']
        )
        
        # 确定强度等级
        strength = self._determine_strength(total_score)
        
        # 生成建议
        suggestions = self._generate_suggestions(password)
        
        # 构建分析结果
        analysis = {
            'length': len(password),
            'has_uppercase': bool(re.search(r'[A-Z]', password)),
            'has_lowercase': bool(re.search(r'[a-z]', password)),
            'has_digits': bool(re.search(r'\d', password)),
            'has_special': bool(re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password))
        }
        
        return {
            'score': total_score,
            'strength': strength,
            'strength_text': self._get_strength_text(strength),
            'analysis': analysis,
            'suggestions': suggestions
        }
    
    def _calculate_length_score(self, password):
        """
        计算密码长度评分
        
        Args:
            password: 密码字符串
            
        Returns:
            float: 长度评分（0-1）
        """
        length = len(password)
        if length < 6:
            return 0.0
        elif length < 8:
            return 0.5
        elif length < 12:
            return 0.8
        else:
            return 1.0
    
    def _calculate_uppercase_score(self, password):
        """
        计算大写字母评分
        
        Args:
            password: 密码字符串
            
        Returns:
            float: 大写字母评分（0-1）
        """
        if re.search(r'[A-Z]', password):
            return 1.0
        return 0.0
    
    def _calculate_lowercase_score(self, password):
        """
        计算小写字母评分
        
        Args:
            password: 密码字符串
            
        Returns:
            float: 小写字母评分（0-1）
        """
        if re.search(r'[a-z]', password):
            return 1.0
        return 0.0
    
    def _calculate_digits_score(self, password):
        """
        计算数字评分
        
        Args:
            password: 密码字符串
            
        Returns:
            float: 数字评分（0-1）
        """
        if re.search(r'\d', password):
            return 1.0
        return 0.0
    
    def _calculate_special_score(self, password):
        """
        计算特殊字符评分
        
        Args:
            password: 密码字符串
            
        Returns:
            float: 特殊字符评分（0-1）
        """
        if re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
            return 1.0
        return 0.0
    
    def _determine_strength(self, score):
        """
        根据评分确定强度等级
        
        Args:
            score: 密码强度评分
            
        Returns:
            str: 强度等级（weak/medium/strong）
        """
        if score < self.thresholds['weak']:
            return 'weak'
        elif score < self.thresholds['medium']:
            return 'medium'
        else:
            return 'strong'
    
    def _get_strength_text(self, strength):
        """
        获取强度等级的中文文本
        
        Args:
            strength: 强度等级
            
        Returns:
            str: 中文强度等级
        """
        mapping = {
            'weak': '弱',
            'medium': '中',
            'strong': '强'
        }
        return mapping.get(strength, '弱')
    
    def _generate_suggestions(self, password):
        """
        生成密码改进建议
        
        Args:
            password: 密码字符串
            
        Returns:
            list: 建议列表
        """
        suggestions = []
        
        # 长度建议
        if len(password) < 8:
            suggestions.append('密码长度至少为8个字符')
        elif len(password) < 12:
            suggestions.append('密码长度建议为12个字符以上')
        
        # 大写字母建议
        if not re.search(r'[A-Z]', password):
            suggestions.append('建议包含至少一个大写字母')
        
        # 小写字母建议
        if not re.search(r'[a-z]', password):
            suggestions.append('建议包含至少一个小写字母')
        
        # 数字建议
        if not re.search(r'\d', password):
            suggestions.append('建议包含至少一个数字')
        
        # 特殊字符建议
        if not re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
            suggestions.append('建议包含至少一个特殊字符')
        
        # 强度足够的情况
        if not suggestions:
            suggestions.append('密码强度良好')
        
        return suggestions
    
    def get_strength_color(self, strength):
        """
        获取强度等级对应的颜色
        
        Args:
            strength: 强度等级
            
        Returns:
            str: 颜色代码
        """
        color_mapping = {
            'weak': '#ff4444',      # 红色
            'medium': '#ffaa00',     # 橙色
            'strong': '#44cc44'      # 绿色
        }
        return color_mapping.get(strength, '#ff4444')


# 导出默认实例
password_checker = PasswordStrengthChecker()


if __name__ == '__main__':
    """
    模块测试
    """
    checker = PasswordStrengthChecker()
    
    test_passwords = [
        '',
        '123456',
        'password',
        'Password123',
        'Password123!',
        'P@ssw0rd123!'
    ]
    
    for pwd in test_passwords:
        result = checker.evaluate(pwd)
        print(f"密码: '{pwd}'")
        print(f"评分: {result['score']:.2f}")
        print(f"强度: {result['strength_text']}")
        print(f"分析: {result['analysis']}")
        print(f"建议: {result['suggestions']}")
        print("-" * 50)
