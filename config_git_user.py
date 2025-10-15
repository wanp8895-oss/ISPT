#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置Git用户信息的脚本
"""

import subprocess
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
            print(f"输出: {result.stdout.strip()}")
        print(f"✓ {description} 执行成功")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} 执行失败")
        if e.stderr:
            print(f"错误信息: {e.stderr}")
        return False
    except Exception as e:
        print(f"✗ {description} 执行出错: {str(e)}")
        return False

def get_current_config():
    """
    获取当前git配置信息
    """
    print("当前Git配置信息:")
    print("-" * 30)
    
    # 获取用户名
    try:
        result = subprocess.run("git config --global user.name", shell=True, 
                              capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0 and result.stdout.strip():
            print(f"用户名: {result.stdout.strip()}")
        else:
            print("用户名: 未设置")
    except:
        print("用户名: 无法获取")
    
    # 获取邮箱
    try:
        result = subprocess.run("git config --global user.email", shell=True, 
                              capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0 and result.stdout.strip():
            print(f"邮箱: {result.stdout.strip()}")
        else:
            print("邮箱: 未设置")
    except:
        print("邮箱: 无法获取")
    
    print("-" * 30)

def config_git_user():
    """
    配置Git用户信息
    """
    print("Git用户信息配置")
    print("=" * 50)
    
    # 显示当前配置
    get_current_config()
    print()
    
    # 获取用户输入
    print("请输入Git配置信息:")
    username = input("用户名 (GitHub用户名): ").strip()
    email = input("邮箱地址 (GitHub邮箱): ").strip()
    
    if not username or not email:
        print("错误: 用户名和邮箱都不能为空！")
        return False
    
    print(f"\n将配置以下信息:")
    print(f"用户名: {username}")
    print(f"邮箱: {email}")
    
    confirm = input("\n确认配置吗？(y/n): ").strip().lower()
    if confirm != 'y':
        print("配置已取消")
        return False
    
    print("\n开始配置Git用户信息...")
    print("-" * 30)
    
    # 配置用户名
    username_cmd = f'git config --global user.name "{username}"'
    if not run_command(username_cmd, "配置用户名"):
        return False
    
    # 配置邮箱
    email_cmd = f'git config --global user.email "{email}"'
    if not run_command(email_cmd, "配置邮箱"):
        return False
    
    print("\n" + "=" * 50)
    print("✓ Git用户信息配置完成！")
    print("\n配置后的信息:")
    get_current_config()
    
    return True

def main():
    """
    主函数
    """
    try:
        success = config_git_user()
        if success:
            print("\n现在可以开始推送代码到GitHub了！")
            print("运行 python push_to_github.py 来推送代码")
        else:
            print("\n配置失败，请检查输入信息后重试")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n操作被用户取消")
        sys.exit(1)
    except Exception as e:
        print(f"\n发生错误: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
