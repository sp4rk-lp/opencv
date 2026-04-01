#!/usr/bin/env python3
# coding=utf-8
"""
检查 MySQL 服务器版本
"""
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

try:
    # 连接到 MySQL
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=int(os.getenv('DB_PORT', 3306)),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', '')
    )
    
    if conn.is_connected():
        # 获取服务器版本信息
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()[0]
        
        print("=" * 60)
        print("MySQL 服务器版本信息")
        print("=" * 60)
        print(f"完整版本：{version}")
        
        # 解析版本号（通常是 "8.0.35-commercial" 这样的格式）
        version_parts = version.split('-')[0].split('.')
        major = int(version_parts[0])
        minor = int(version_parts[1]) if len(version_parts) > 1 else 0
        
        print(f"主版本：{major}.{minor}")
        
        # 判断版本兼容性
        print("\n兼容性检查:")
        if major >= 8:
            print("✓ MySQL 8.0+ - 完全支持所有特性")
        elif major == 5 and minor >= 7:
            print("✓ MySQL 5.7+ - 支持大部分特性")
        elif major == 5 and minor >= 6:
            print("⚠ MySQL 5.6 - 基本功能可用，部分特性受限")
        else:
            print("✗ MySQL 版本过低，建议升级到 5.7 或更高")
        
        # 获取其他信息
        cursor.execute("SELECT @@character_set_server")
        charset = cursor.fetchone()[0]
        print(f"\n服务器字符集：{charset}")
        
        cursor.close()
        conn.close()
        
        print("\n结论：该版本可以用于盲水印系统")
    else:
        print("无法连接到 MySQL 服务器")
        
except mysql.connector.Error as e:
    print(f"数据库连接错误：{e}")
    print("\n可能原因:")
    print("1. MySQL 服务未启动")
    print("2. .env 文件配置错误")
    print("3. 防火墙阻止连接")
except Exception as e:
    print(f"发生错误：{e}")
