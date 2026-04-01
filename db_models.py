#!/usr/bin/env python3
# coding=utf-8
"""
数据库模型 - 用户和水印记录
"""
import mysql.connector
from db_config import get_connection, close_connection, create_database_if_not_exists

def init_db():
    """初始化数据库表结构"""
    # 先创建数据库
    create_database_if_not_exists()
    
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # 创建用户表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id VARCHAR(100) UNIQUE NOT NULL COMMENT '用户 ID',
                password_img INT NOT NULL COMMENT '图片加密密码',
                password_wm INT NOT NULL COMMENT '水印密码',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                INDEX idx_user_id (user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户信息表'
        """)
        
        # 创建水印记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS watermark_records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id VARCHAR(100) NOT NULL COMMENT '用户 ID',
                original_filename VARCHAR(255) NOT NULL COMMENT '原始文件名',
                output_filename VARCHAR(255) NOT NULL COMMENT '输出文件名',
                wm_type VARCHAR(20) DEFAULT 'text' COMMENT '水印类型：text=文本水印，image=图片水印',
                wm_content TEXT COMMENT '水印内容（文本）或水印图片路径（图片）',
                wm_length INT COMMENT '水印长度（文本水印的比特数）',
                wm_shape VARCHAR(50) COMMENT '水印形状/维度（文本：整数；图片：宽 x 高格式）',
                password_img INT NOT NULL COMMENT '图片加密密码',
                password_wm INT NOT NULL COMMENT '水印密码',
                file_path VARCHAR(500) COMMENT '文件存储路径',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                is_deleted TINYINT(1) DEFAULT 0 COMMENT '是否删除',
                INDEX idx_user_id (user_id),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='水印记录表'
        """)
        
        # 尝试添加 wm_type 字段（如果不存在）
        try:
            cursor.execute("ALTER TABLE watermark_records ADD COLUMN wm_type VARCHAR(20) DEFAULT 'text' COMMENT '水印类型：text=文本水印，image=图片水印'")
            print("成功添加 wm_type 字段")
        except Exception as e:
            if "Duplicate column name" not in str(e):
                print(f"添加 wm_type 字段失败：{e}")
        
        # 修改 wm_content 为可空
        try:
            cursor.execute("ALTER TABLE watermark_records MODIFY COLUMN wm_content TEXT COMMENT '水印内容（文本）或水印图片路径（图片）'")
            print("成功修改 wm_content 字段")
        except Exception as e:
            print(f"修改 wm_content 字段失败：{e}")
        
        # 修改 wm_length 为可空
        try:
            cursor.execute("ALTER TABLE watermark_records MODIFY COLUMN wm_length INT COMMENT '水印长度（文本水印的比特数）'")
            print("成功修改 wm_length 字段")
        except Exception as e:
            print(f"修改 wm_length 字段失败：{e}")
        
        # 修改 wm_shape 为 VARCHAR 类型
        try:
            cursor.execute("ALTER TABLE watermark_records MODIFY COLUMN wm_shape VARCHAR(50) COMMENT '水印形状/维度（文本：整数；图片：宽 x 高格式）'")
            print("成功修改 wm_shape 字段")
        except Exception as e:
            print(f"修改 wm_shape 字段失败：{e}")
        
        # 创建提取记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS extract_records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id VARCHAR(100) NOT NULL COMMENT '用户 ID',
                filename VARCHAR(255) NOT NULL COMMENT '文件名',
                extracted_wm TEXT NOT NULL COMMENT '提取的水印内容',
                password_img INT NOT NULL COMMENT '图片加密密码',
                password_wm INT NOT NULL COMMENT '水印密码',
                wm_length INT COMMENT '使用的水印长度',
                file_path VARCHAR(500) COMMENT '文件存储路径',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                is_success TINYINT(1) DEFAULT 1 COMMENT '是否成功',
                error_message TEXT COMMENT '错误信息',
                INDEX idx_user_id (user_id),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='水印提取记录表'
        """)
        
        conn.commit()
        print("数据库表初始化成功")
        return True
        
    except mysql.connector.Error as e:
        print(f"初始化数据库表失败：{e}")
        if conn:
            conn.rollback()
        return False
    finally:
        close_connection(conn, cursor)

# ==================== 用户操作 ====================

def save_user(user_id, password_img, password_wm):
    """保存或更新用户信息"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # 检查用户是否存在
        cursor.execute("SELECT id FROM users WHERE user_id = %s", (user_id,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            # 更新现有用户
            cursor.execute("""
                UPDATE users 
                SET password_img = %s, password_wm = %s 
                WHERE user_id = %s
            """, (password_img, password_wm, user_id))
        else:
            # 插入新用户
            cursor.execute("""
                INSERT INTO users (user_id, password_img, password_wm) 
                VALUES (%s, %s, %s)
            """, (user_id, password_img, password_wm))
        
        conn.commit()
        print(f"用户 {user_id} 保存成功")
        return True
        
    except mysql.connector.Error as e:
        print(f"保存用户失败：{e}")
        if conn:
            conn.rollback()
        return False
    finally:
        close_connection(conn, cursor)

def get_user(user_id):
    """获取用户信息"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT id, user_id, password_img, password_wm, created_at, updated_at 
            FROM users 
            WHERE user_id = %s
        """, (user_id,))
        
        user = cursor.fetchone()
        return user
        
    except mysql.connector.Error as e:
        print(f"获取用户失败：{e}")
        return None
    finally:
        close_connection(conn, cursor)

def delete_user(user_id):
    """删除用户"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
        conn.commit()
        
        return cursor.rowcount > 0
        
    except mysql.connector.Error as e:
        print(f"删除用户失败：{e}")
        if conn:
            conn.rollback()
        return False
    finally:
        close_connection(conn, cursor)

# ==================== 水印记录操作 ====================

def save_watermark_record(user_id, original_filename, output_filename, wm_content, 
                          wm_length=None, wm_shape=None, password_img=1, password_wm=1, 
                          file_path=None, wm_type='text'):
    """保存水印嵌入记录"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO watermark_records 
            (user_id, original_filename, output_filename, wm_type, wm_content, wm_length, wm_shape,
             password_img, password_wm, file_path) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (user_id, original_filename, output_filename, wm_type, wm_content, wm_length, 
              wm_shape, password_img, password_wm, file_path))
        
        conn.commit()
        record_id = cursor.lastrowid
        print(f"水印记录保存成功，ID: {record_id}")
        return record_id
        
    except mysql.connector.Error as e:
        print(f"保存水印记录失败：{e}")
        if conn:
            conn.rollback()
        return None
    finally:
        close_connection(conn, cursor)

def get_watermark_records(user_id=None, limit=100, offset=0):
    """获取水印记录列表"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        if user_id:
            cursor.execute("""
                SELECT id, user_id, original_filename, output_filename, wm_type, wm_content, 
                       wm_length, wm_shape, password_img, password_wm, file_path, created_at
                FROM watermark_records 
                WHERE user_id = %s AND is_deleted = 0
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """, (user_id, limit, offset))
        else:
            cursor.execute("""
                SELECT id, user_id, original_filename, output_filename, wm_type, wm_content, 
                       wm_length, wm_shape, password_img, password_wm, file_path, created_at
                FROM watermark_records 
                WHERE is_deleted = 0
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """, (limit, offset))
        
        records = cursor.fetchall()
        return records
        
    except mysql.connector.Error as e:
        print(f"获取水印记录失败：{e}")
        return []
    finally:
        close_connection(conn, cursor)

def delete_watermark_record(record_id):
    """删除水印记录（软删除）"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE watermark_records 
            SET is_deleted = 1 
            WHERE id = %s
        """, (record_id,))
        
        conn.commit()
        return cursor.rowcount > 0
        
    except mysql.connector.Error as e:
        print(f"删除水印记录失败：{e}")
        if conn:
            conn.rollback()
        return False
    finally:
        close_connection(conn, cursor)

# ==================== 提取记录操作 ====================

def save_extract_record(user_id, filename, extracted_wm, password_img, password_wm, 
                       wm_length=None, file_path=None, is_success=True, error_message=None):
    """保存水印提取记录"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO extract_records 
            (user_id, filename, extracted_wm, password_img, password_wm, wm_length, 
             file_path, is_success, error_message) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (user_id, filename, extracted_wm, password_img, password_wm, 
              wm_length, file_path, 1 if is_success else 0, error_message))
        
        conn.commit()
        record_id = cursor.lastrowid
        print(f"提取记录保存成功，ID: {record_id}")
        return record_id
        
    except mysql.connector.Error as e:
        print(f"保存提取记录失败：{e}")
        if conn:
            conn.rollback()
        return None
    finally:
        close_connection(conn, cursor)

def get_extract_records(user_id=None, limit=100, offset=0):
    """获取提取记录列表"""
    conn = None
    cursor = None
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        if user_id:
            cursor.execute("""
                SELECT id, user_id, filename, extracted_wm, password_img, password_wm, 
                       wm_length, file_path, created_at, is_success, error_message
                FROM extract_records 
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """, (user_id, limit, offset))
        else:
            cursor.execute("""
                SELECT id, user_id, filename, extracted_wm, password_img, password_wm, 
                       wm_length, file_path, created_at, is_success, error_message
                FROM extract_records 
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """, (limit, offset))
        
        records = cursor.fetchall()
        return records
        
    except mysql.connector.Error as e:
        print(f"获取提取记录失败：{e}")
        return []
    finally:
        close_connection(conn, cursor)

if __name__ == '__main__':
    # 测试数据库初始化
    print("开始初始化数据库...")
    init_db()
    print("数据库初始化完成！")
