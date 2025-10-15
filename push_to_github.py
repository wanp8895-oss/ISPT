#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
推送代码到GitHub仓库的脚本
"""

import subprocess
import os
import sys

def run_command(command, description):
    """
    执行命令并处理结果
    
    Args:
        command (str): 要执行的命令
        description (str): 命令描述
    
    Returns:
        bool: 命令是否执行成功
    """
    print(f"正在执行: {description}")
    print(f"命令: {command}")
    
    try:
        # 执行命令
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True, encoding='utf-8')
        
        if result.stdout:
            print(f"输出: {result.stdout}")
        print(f"✓ {description} 执行成功")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} 执行失败")
        print(f"错误信息: {e.stderr}")
        return False
    except Exception as e:
        print(f"✗ {description} 执行出错: {str(e)}")
        return False

def main():
    """
    主函数：执行git操作序列
    """
    print("开始推送代码到GitHub仓库...")
    print("仓库地址: https://github.com/wanp8895-oss/ISPT.git")
    print("-" * 50)
    
    # 检查当前目录是否已经是git仓库
    if os.path.exists('.git'):
        print("检测到当前目录已经是git仓库")
    else:
        print("当前目录不是git仓库，将初始化新的git仓库")
    
    # 定义要执行的命令序列
    commands = [
        ("git init", "初始化git仓库"),
        ("git add .", "添加所有文件到暂存区"),
        ("git commit -m \"Initial commit: ISPT project setup\"", "提交更改"),
        ("git branch -M main", "设置主分支为main"),
        ("git remote add origin https://github.com/wanp8895-oss/ISPT.git", "添加远程仓库"),
        ("git push -u origin main", "推送到远程仓库")
    ]
    
    # 执行命令序列
    for command, description in commands:
        success = run_command(command, description)
        if not success:
            print(f"\n命令执行失败: {command}")
            print("请检查错误信息并手动处理")
            sys.exit(1)
        print()
    
    print("=" * 50)
    print("✓ 所有操作完成！代码已成功推送到GitHub仓库")
    print("仓库地址: https://github.com/wanp8895-oss/ISPT.git")

if __name__ == "__main__":
    main()
