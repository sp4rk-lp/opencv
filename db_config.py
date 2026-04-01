#!/usr/bin/env python3
# coding=utf-8
"""
数据库配置和连接管理
"""
import mysql.connector
from mysql.connector import pooling
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 数据库配置
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'blindtest_db'),
    'charset': 'utf8mb4',
    'pool_name': 'blindtest_pool',
    'pool_size': 5,
    'pool_reset_session': True
}

# 创建连接池
connection_pool = None

def init_db_pool():
    """初始化数据库连接池"""
    global connection_pool
    try:
        connection_pool = pooling.MySQLConnectionPool(**DB_CONFIG)
        print("数据库连接池初始化成功")
        return connection_pool
    except mysql.connector.Error as e:
        print(f"数据库连接池初始化失败：{e}")
        raise

def get_connection():
    """从连接池获取数据库连接"""
    if connection_pool is None:
        init_db_pool()
    return connection_pool.get_connection()

def close_connection(conn, cursor=None):
    """关闭数据库连接"""
    try:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    except mysql.connector.Error as e:
        print(f"关闭连接时出错：{e}")

def create_database_if_not_exists():
    """如果数据库不存在则创建"""
    try:
        # 先连接到 MySQL 服务器（不指定数据库）
        config = DB_CONFIG.copy()
        db_name = config.pop('database')
        
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        # 创建数据库
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"数据库 {db_name} 创建成功或已存在")
        
        cursor.close()
        conn.close()
        
        return True
    except mysql.connector.Error as e:
        print(f"创建数据库失败：{e}")
        return False
