#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
PyQt6测试脚本
"""

from PyQt6.QtWidgets import QApplication, QWidget
import sys

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = QWidget()
    window.setWindowTitle('PyQt6测试')
    window.resize(300, 200)
    window.show()
    sys.exit(app.exec())
