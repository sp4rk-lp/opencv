#!/usr/bin/env python3
# coding=utf-8
"""
数据库迁移脚本 - 为 users 表添加 username 和 password_hash 字段
"""
from db_config import get_connection, close_connection

def migrate_users_table():
    """迁移 users 表，添加新字段"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        print("开始迁移 users 表...")
        
        # 检查 username 字段是否存在
        cursor.execute("""
            SELECT COUNT(*) 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = 'blindtest_db' 
            AND TABLE_NAME = 'users' 
            AND COLUMN_NAME = 'username'
        """)
        
        has_username = cursor.fetchone()[0] > 0
        
        if not has_username:
            print("添加 username 字段...")
            cursor.execute("""
                ALTER TABLE users 
                ADD COLUMN username VARCHAR(100) UNIQUE COMMENT '用户名'
            """)
            print("✓ username 字段添加成功")
        else:
            print("✓ username 字段已存在")
        
        # 检查 password_hash 字段是否存在
        cursor.execute("""
            SELECT COUNT(*) 
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = 'blindtest_db' 
            AND TABLE_NAME = 'users' 
            AND COLUMN_NAME = 'password_hash'
        """)
        
        has_password_hash = cursor.fetchone()[0] > 0
        
        if not has_password_hash:
            print("添加 password_hash 字段...")
            cursor.execute("""
                ALTER TABLE users 
                ADD COLUMN password_hash VARCHAR(64) COMMENT '密码哈希'
            """)
            print("✓ password_hash 字段添加成功")
        else:
            print("✓ password_hash 字段已存在")
        
        # 为 username 字段创建索引
        print("创建 username 索引...")
        try:
            cursor.execute("""
                CREATE INDEX idx_username ON users(username)
            """)
            print("✓ username 索引创建成功")
        except mysql.connector.Error as e:
            if 'Duplicate key name' in str(e):
                print("✓ username 索引已存在")
            else:
                raise
        
        conn.commit()
        print("\n数据库迁移完成！")
        print("users 表现在包含以下字段:")
        print("  - id (主键)")
        print("  - user_id (用户唯一标识)")
        print("  - username (用户名，唯一)")
        print("  - password_hash (密码哈希)")
        print("  - password_img (图片加密密码)")
        print("  - password_wm (水印密码)")
        print("  - created_at (创建时间)")
        print("  - updated_at (更新时间)")
        
        return True
        
    except mysql.connector.Error as e:
        print(f"数据库迁移失败：{e}")
        if conn:
            conn.rollback()
        return False
    finally:
        close_connection(conn, cursor)

if __name__ == '__main__':
    success = migrate_users_table()
    if success:
        print("\n✅ 迁移成功！")
    else:
        print("\n❌ 迁移失败！")
