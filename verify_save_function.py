#!/usr/bin/env python3
# coding=utf-8
"""
测试水印自动保存到数据库功能
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def print_section(title):
    """打印分节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_encrypt_and_save():
    """测试加密并自动保存到数据库"""
    print_section("测试 1：加密并自动保存功能")
    
    # 注意：这个测试需要实际的文件，所以主要用于演示
    print("\n提示：此测试需要实际的图片文件")
    print("请手动测试以下步骤：")
    print("1. 访问 http://localhost:3000/")
    print("2. 登录账号")
    print("3. 在首页'图片加密'标签页上传图片")
    print("4. 输入水印内容并点击'开始加密'")
    print("5. 查看后端日志是否显示'水印记录已保存到数据库'")
    print("6. 访问 http://localhost:3000/profile 查看记录")

def check_database_records(user_id=None):
    """检查数据库中的记录"""
    print_section("测试 2：检查数据库记录")
    
    if not user_id:
        print("\n⚠️  需要提供 user_id 来查询记录")
        print("示例：python verify_save_function.py --user-id '您的user_id'")
        return
    
    try:
        # 获取用户记录
        response = requests.get(f"{BASE_URL}/api/user/{user_id}/records")
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                watermark_records = result.get('watermark_records', [])
                extract_records = result.get('extract_records', [])
                
                print(f"\n✅ API 调用成功")
                print(f"\n📷 水印记录数量：{len(watermark_records)}")
                if watermark_records:
                    print("\n最近 5 条水印记录：")
                    for i, record in enumerate(watermark_records[:5], 1):
                        print(f"\n  [{i}] {record['original_filename']}")
                        print(f"      水印内容：{record['wm_content']}")
                        print(f"      水印长度：{record['wm_length']}")
                        print(f"      创建时间：{record['created_at']}")
                
                print(f"\n🔍 提取记录数量：{len(extract_records)}")
                if extract_records:
                    print("\n最近 5 条提取记录：")
                    for i, record in enumerate(extract_records[:5], 1):
                        print(f"\n  [{i}] {record['filename']}")
                        print(f"      提取结果：{record['extracted_wm']}")
                        print(f"      状态：{'✅ 成功' if record['is_success'] else '❌ 失败'}")
                        print(f"      提取时间：{record['created_at']}")
                
                if not watermark_records and not extract_records:
                    print("\n⚠️  数据库中暂无记录，请先添加一些水印")
            else:
                print(f"\n❌ API 返回错误：{result.get('error')}")
        else:
            print(f"\n❌ HTTP 错误：{response.status_code}")
            print(f"响应内容：{response.text}")
            
    except Exception as e:
        print(f"\n❌ 测试失败：{e}")

def verify_backend_status():
    """验证后端服务状态"""
    print_section("测试 3：后端服务状态")
    
    try:
        response = requests.get(f"{BASE_URL}/api/test")
        if response.status_code == 200:
            print("\n✅ 后端服务正常运行")
            print(f"响应：{response.json()}")
        else:
            print(f"\n❌ 后端服务异常：{response.status_code}")
    except Exception as e:
        print(f"\n❌ 无法连接到后端服务：{e}")

def show_database_structure():
    """显示数据库表结构"""
    print_section("数据库表结构说明")
    
    print("""
📊 watermark_records 表（水印记录）
├─ id              INT          记录 ID（自增）
├─ user_id         VARCHAR(100) 用户 ID
├─ original_filename VARCHAR(255) 原始文件名
├─ output_filename VARCHAR(255) 输出文件名
├─ wm_content      TEXT         水印内容
├─ wm_length       INT          水印长度
├─ wm_shape        INT          水印形状
├─ password_img    INT          图片密钥
├─ password_wm     INT          水印密钥
├─ file_path       VARCHAR(500) 文件路径
├─ created_at      TIMESTAMP    创建时间
└─ is_deleted      TINYINT(1)   删除标记（0=未删除）

📊 extract_records 表（提取记录）
├─ id              INT          记录 ID（自增）
├─ user_id         VARCHAR(100) 用户 ID
├─ filename        VARCHAR(255) 文件名
├─ extracted_wm    TEXT         提取的水印内容
├─ password_img    INT          图片密钥
├─ password_wm     INT          水印密钥
├─ wm_length       INT          使用的水印长度
├─ file_path       VARCHAR(500) 文件路径
├─ created_at      TIMESTAMP    创建时间
├─ is_success      TINYINT(1)   是否成功
└─ error_message   TEXT         错误信息
    """)

def show_usage_guide():
    """显示使用指南"""
    print_section("完整使用流程")
    
    print("""
🎯 步骤 1：登录系统
   访问：http://localhost:3000/
   输入用户名和密码
   点击登录

🎯 步骤 2：添加水印（自动保存）
   1. 在首页"图片加密"标签页
   2. 上传一张图片（PNG/JPG）
   3. 输入水印内容
   4. 点击"开始加密"
   ✅ 系统会自动保存到数据库

🎯 步骤 3：查看个人记录
   1. 鼠标悬停右上角用户名
   2. 点击"个人信息"
   3. 查看所有历史记录

🎯 步骤 4：下载历史文件
   在记录表格中点击"下载"按钮
   ✅ 自动下载水印图片
    """)

if __name__ == '__main__':
    import sys
    
    print("\n" + "🚀" * 30)
    print("  水印自动保存到数据库 - 验证工具")
    print("🚀" * 30)
    
    # 简单的命令行参数解析
    user_id = None
    if len(sys.argv) > 1:
        if sys.argv[1] == '--user-id' and len(sys.argv) > 2:
            user_id = sys.argv[2]
    
    # 执行测试
    verify_backend_status()
    show_database_structure()
    check_database_records(user_id)
    show_usage_guide()
    test_encrypt_and_save()
    
    print_section("测试完成")
    print("\n💡 提示：")
    print("  - 如果要查询特定用户的记录，请使用：")
    print("    python verify_save_function.py --user-id '您的user_id'")
    print("\n  - 确保后端服务正在运行（端口 5000）")
    print("  - 确保前端服务正在运行（端口 3000）")
    print("=" * 60 + "\n")
