#!/usr/bin/env python3
# 打包exe的脚本

import os
import subprocess
import sys

def main():
    print("=" * 60)
    print("文档加密软件 - 打包脚本")
    print("=" * 60)
    
    # 使用用户提供的Python路径
    python_path = "C:\\Users\\admin\\AppData\\Local\\Programs\\Python\\Python310\\python.exe"
    python_dir = os.path.dirname(python_path)
    
    # 检查Python是否存在
    if not os.path.exists(python_path):
        print(f"❌ 无法找到Python: {python_path}")
        return 1
    
    print(f"Python目录: {python_dir}")
    
    # 安装必要的依赖
    print("安装必要的依赖...")
    dependencies = [
        "PyQt6",
        "pycryptodome",
        "openpyxl",
        "python-docx",
        "pyinstaller"
    ]
    
    try:
        result = subprocess.run(
            [python_path, "-m", "pip", "install"] + dependencies,
            check=True,
            capture_output=True,
            text=True
        )
        print("✅ 依赖安装成功")
    except Exception as e:
        print(f"❌ 安装依赖失败: {e}")
        return 1
    
    # 检查pyinstaller可执行文件
    pyinstaller_exe = os.path.join(python_dir, "Scripts", "pyinstaller.exe")
    
    if not os.path.exists(pyinstaller_exe):
        print(f"❌ 无法找到pyinstaller: {pyinstaller_exe}")
        return 1
    
    print(f"找到pyinstaller: {pyinstaller_exe}")
    
    # 清理之前的打包文件
    print("清理之前的打包文件...")
    for dir_name in ["dist", "build"]:
        if os.path.exists(dir_name):
            import shutil
            shutil.rmtree(dir_name)
            print(f"✅ 清理 {dir_name}")
    
    spec_file = "encryption_app.spec"
    if os.path.exists(spec_file):
        os.remove(spec_file)
        print(f"✅ 清理 {spec_file}")
    
    # 执行打包命令
    print("\n开始打包应用程序...")
    
    cmd = [
        pyinstaller_exe,
        "-F", "-w",
        "encryption_app.py"
    ]
    
    print(f"命令: {' '.join(cmd)}")
    print()
    
    try:
        # 执行打包命令
        result = subprocess.run(cmd, check=True)
        print("\n✅ 打包成功！")
        print("\n可执行文件已生成:")
        print(f"dist\\encryption_app.exe")
        print()
        print("运行方式:")
        print("1. 双击 dist\\encryption_app.exe")
        print("2. 或从命令行运行: dist\\encryption_app.exe")
        print()
        print("注意事项:")
        print("- 首次运行时会创建密码库文件")
        print("- 密码历史文件会存储在同一目录")
        print("- 超级管理员密码: tttttttttt")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        return 1
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
