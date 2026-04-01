#!/usr/bin/env python3
# coding=utf-8
"""
数据库配置向导脚本
帮助用户快速配置数据库连接
"""
import os
import sys

def main():
    print("=" * 60)
    print("盲水印系统 - 数据库配置向导")
    print("=" * 60)
    print()
    
    # 检查 .env.example 是否存在
    if not os.path.exists('.env.example'):
        print("错误：找不到 .env.example 文件")
        print("请确保在当前目录下运行此脚本")
        return False
    
    # 复制示例文件
    if not os.path.exists('.env'):
        print("创建 .env 配置文件...")
        with open('.env.example', 'r', encoding='utf-8') as f:
            content = f.read()
        
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(content)
        print("✓ .env 文件创建成功")
    else:
        print("✓ .env 文件已存在")
    
    print("\n" + "=" * 60)
    print("请按提示输入数据库配置信息")
    print("(直接回车使用默认值)")
    print("=" * 60)
    print()
    
    # 获取用户输入
    db_host = input(f"MySQL 主机地址 [localhost]: ").strip() or 'localhost'
    db_port = input(f"MySQL 端口 [3306]: ").strip() or '3306'
    db_user = input(f"MySQL 用户名 [root]: ").strip() or 'root'
    db_password = input(f"MySQL 密码 []: ").strip()
    db_name = input(f"数据库名称 [blindtest_db]: ").strip() or 'blindtest_db'
    
    # 读取现有配置
    with open('.env', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 更新配置
    new_lines = []
    config_map = {
        'DB_HOST': db_host,
        'DB_PORT': db_port,
        'DB_USER': db_user,
        'DB_PASSWORD': db_password,
        'DB_NAME': db_name
    }
    
    updated = set()
    
    for line in lines:
        line_stripped = line.strip()
        if line_stripped.startswith('#') or '=' not in line_stripped:
            new_lines.append(line)
            continue
        
        key = line_stripped.split('=')[0]
        if key in config_map:
            new_lines.append(f"{key}={config_map[key]}\n")
            updated.add(key)
        else:
            new_lines.append(line)
    
    # 写入更新后的配置
    with open('.env', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    
    print("\n" + "=" * 60)
    print("配置已更新！")
    print("=" * 60)
    print("\n当前配置:")
    print(f"  DB_HOST: {db_host}")
    print(f"  DB_PORT: {db_port}")
    print(f"  DB_USER: {db_user}")
    print(f"  DB_PASSWORD: {'*' * len(db_password) if db_password else '(空)'}")
    print(f"  DB_NAME: {db_name}")
    
    print("\n下一步:")
    print("1. 确保 MySQL 服务已启动")
    print("2. 运行初始化脚本：python init_database.py")
    print("3. 启动系统：python start_system.py")
    
    return True

if __name__ == '__main__':
    try:
        success = main()
        if success:
            print("\n配置完成！")
            sys.exit(0)
        else:
            print("\n配置失败！")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n配置已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n发生错误：{e}")
        sys.exit(1)
