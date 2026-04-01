#!/usr/bin/env python3
# coding=utf-8
"""
数据库初始化脚本
运行此脚本将创建数据库和所有必要的表
"""
import sys
import os

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db_config import create_database_if_not_exists, init_db_pool
from db_models import init_db

def main():
    print("=" * 60)
    print("盲水印系统 - 数据库初始化")
    print("=" * 60)
    
    # 第一步：创建数据库
    print("\n步骤 1: 创建数据库...")
    if create_database_if_not_exists():
        print("✓ 数据库创建成功")
    else:
        print("✗ 数据库创建失败，请检查 MySQL 配置")
        return False
    
    # 第二步：初始化连接池
    print("\n步骤 2: 初始化数据库连接池...")
    try:
        init_db_pool()
        print("✓ 连接池初始化成功")
    except Exception as e:
        print(f"✗ 连接池初始化失败：{e}")
        return False
    
    # 第三步：创建表结构
    print("\n步骤 3: 创建数据表...")
    if init_db():
        print("✓ 数据表创建成功")
    else:
        print("✗ 数据表创建失败")
        return False
    
    print("\n" + "=" * 60)
    print("数据库初始化完成！")
    print("=" * 60)
    print("\n创建的表:")
    print("  - users (用户信息表)")
    print("  - watermark_records (水印嵌入记录表)")
    print("  - extract_records (水印提取记录表)")
    print("\n提示：请确保 .env 文件中的数据库配置正确")
    print("如果没有.env 文件，请复制.env.example 并修改配置")
    
    return True

if __name__ == '__main__':
    success = main()
    if not success:
        print("\n初始化失败，请检查错误信息")
        sys.exit(1)
    else:
        print("\n初始化成功！")
        sys.exit(0)
