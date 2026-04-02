#!/usr/bin/env python3
# coding=utf-8
"""
盲水印系统启动脚本
同时启动Flask后端和Vue3前端
"""

import os
import subprocess
import sys
import time
import threading
from urllib.request import urlopen
from urllib.error import URLError

def check_port(port):
    """检查端口是否可用"""
    try:
        urlopen(f"http://localhost:{port}", timeout=1)
        return True
    except URLError:
        return False

def start_flask():
    """启动 Flask 后端服务"""
    print("正在启动 Flask 后端服务...")
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)  # 切换到项目根目录
    try:
        subprocess.run([sys.executable, "api.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Flask 服务启动失败：{e}")
    except KeyboardInterrupt:
        print("\nFlask 服务已停止")

def start_vue():
    """启动 Vue3 前端服务"""
    print("正在启动 Vue3 前端服务...")
    project_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(project_dir, "frontend")
    os.chdir(frontend_dir)
    
    # 检查是否已安装依赖
    if not os.path.exists("node_modules"):
        print("检测到首次运行，正在安装前端依赖...")
        try:
            subprocess.run(["npm", "install"], check=True)
        except subprocess.CalledProcessError as e:
            print(f"前端依赖安装失败: {e}")
            return
    
    try:
        subprocess.run(["npm", "run", "dev"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Vue服务启动失败: {e}")
    except KeyboardInterrupt:
        print("\nVue服务已停止")

def main():
    print("盲水印图片系统启动中...")
    print("Flask后端将在 http://localhost:5000 运行")
    print("Vue前端将在 http://localhost:3000 运行")
    print("-" * 50)
    
    # 创建线程运行Flask后端
    flask_thread = threading.Thread(target=start_flask)
    flask_thread.daemon = True
    flask_thread.start()
    
    # 等待Flask服务启动
    time.sleep(3)
    
    # 启动Vue前端
    start_vue()

if __name__ == "__main__":
    main()