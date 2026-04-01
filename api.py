#!/usr/bin/env python3
# coding=utf-8
"""
盲水印API接口 - Flask后端 (仅文本水印功能)
"""
import os
import uuid
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import cv2
from blind_watermark import WaterMark
import numpy as np
import json
import base64
from werkzeug.utils import secure_filename
import gc  # 导入垃圾回收模块

app = Flask(__name__)
CORS(app)  # 最简单的CORS配置

# 存储用户信息的简单字典（实际应用中应使用数据库）
user_keys = {}

# 临时文件存储路径
TEMP_DIR = os.path.join(os.path.dirname(__file__), 'temp')
if not os.path.exists(TEMP_DIR):
    os.makedirs(TEMP_DIR)

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_user_key(user_id, password_img, password_wm):
    """保存用户密钥"""
    user_keys[user_id] = {
        'password_img': password_img,
        'password_wm': password_wm
    }


def get_user_key(user_id):
    """获取用户密钥"""
    return user_keys.get(user_id)


@app.route('/api/encrypt', methods=['POST'])
def encrypt():
    """加密接口 - 在图片中嵌入文本水印"""
    try:
        # 获取上传的数据
        data = request.form
        image_file = request.files.get('image')
        wm_content = data.get('wm_content', '')
        user_id = data.get('user_id', str(uuid.uuid4()))
        password_img = int(data.get('password_img', 1))
        password_wm = int(data.get('password_wm', 1))

        # 保存用户密钥
        save_user_key(user_id, password_img, password_wm)

        if not image_file or not wm_content:
            return jsonify({'error': '缺少必要参数'}), 400

        # 检查文件扩展名
        if not allowed_file(image_file.filename):
            return jsonify({'error': '不支持的文件格式，仅支持PNG和JPG/JPEG'}), 400

        # 生成临时文件路径
        original_filename = secure_filename(image_file.filename)
        file_ext = original_filename.rsplit('.', 1)[1].lower()
        
        temp_img_path = os.path.join(TEMP_DIR, f"temp_{uuid.uuid4().hex}.{file_ext}")
        output_filename = f"watermarked_{uuid.uuid4().hex}.{file_ext}"
        output_img_path = os.path.join(TEMP_DIR, output_filename)

        # 保存上传的图片
        image_file.save(temp_img_path)

        print(f"临时文件保存到: {temp_img_path}")

        # 创建水印对象并嵌入文本水印 (遵循原始程序逻辑)
        bwm = WaterMark(password_wm=password_wm, password_img=password_img)
        bwm.read_img(temp_img_path)
        bwm.read_wm(wm_content, mode='str')  # 仅使用文本模式
        bwm.embed(output_img_path)

        print(f"水印图片保存到: {output_img_path}")

        # 验证文件是否存在
        if not os.path.exists(output_img_path):
            print(f"错误: 生成的文件不存在: {output_img_path}")
            return jsonify({'error': '生成的文件不存在'}), 500

        # 返回结果，包括水印长度信息
        wm_bit_length = 0
        wm_bit_shape = 0
        if hasattr(bwm, 'wm_bit'):
            wm_bit_length = len(bwm.wm_bit) if bwm.wm_bit is not None else 0
            wm_bit_shape = len(bwm.wm_bit) if bwm.wm_bit is not None else 0
        else:
            # 尝试从其他可能的属性获取水印信息
            if hasattr(bwm, 'wm_size'):
                wm_bit_length = bwm.wm_size
                wm_bit_shape = bwm.wm_size
            else:
                wm_bit_length = 0
                wm_bit_shape = 0

        result = {
            'success': True,
            'user_id': user_id,
            'output_file': output_filename,
            'wm_length': wm_bit_length,
            'wm_shape': wm_bit_shape,  # 添加wm_shape信息，便于提取时使用
            'message': '文本水印嵌入成功'
        }

        print(f"返回给前端的文件名: {output_filename}, 水印长度: {result['wm_length']}")
        return jsonify(result)

    except Exception as e:
        print(f"加密过程出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/decrypt', methods=['POST'])
def decrypt():
    """解密接口 - 从图片中提取文本水印"""
    try:
        print("开始解密请求处理...")
        # 获取上传的数据
        data = request.form
        image_file = request.files.get('image')
        user_id = data.get('user_id', '')
        password_img = int(data.get('password_img', 1))
        password_wm = int(data.get('password_wm', 1))
        # 新增：允许用户直接提供水印长度
        wm_length = data.get('wm_length', None)
        if wm_length is not None:
            try:
                wm_length = int(wm_length)
            except ValueError:
                return jsonify({'error': '水印长度必须是整数'}), 400

        print(f"接收到的参数: user_id={user_id}, wm_length={wm_length}")

        # 如果用户没有提供密钥，则尝试从存储中获取
        if user_id:
            user_key = get_user_key(user_id)
            if user_key:
                password_img = user_key['password_img']
                password_wm = user_key['password_wm']
                print(f"从用户存储获取密钥: password_img={password_img}, password_wm={password_wm}")
            else:
                print(f"用户ID {user_id} 不存在于存储中")
                return jsonify({'error': f'用户ID {user_id} 不存在'}), 400
        else:
            # 如果没有提供用户ID，使用请求中的密码参数
            print(f"使用请求中的密码: password_img={password_img}, password_wm={password_wm}")

        if not image_file:
            print(f"参数缺失: image_file={image_file is not None}")
            return jsonify({'error': '缺少必要参数'}), 400

        # 检查文件扩展名
        if not allowed_file(image_file.filename):
            return jsonify({'error': '不支持的文件格式，仅支持PNG和JPG/JPEG'}), 400

        # 生成临时文件路径，保持原始文件扩展名
        original_filename = secure_filename(image_file.filename)
        file_ext = original_filename.rsplit('.', 1)[1].lower()
        temp_img_path = os.path.join(TEMP_DIR, f"temp_{uuid.uuid4().hex}.{file_ext}")

        print(f"临时文件路径: {temp_img_path}")

        # 保存上传的图片
        image_file.save(temp_img_path)

        # 强制垃圾回收，避免内存问题
        gc.collect()
        
        extracted_wm = None
        success = False
        
        # 如果提供了水印长度，直接使用它
        if wm_length is not None and wm_length > 0:
            print(f"使用用户提供的水印长度: {wm_length}")
            try:
                # 创建新的WaterMark实例
                bwm = WaterMark(password_wm=password_wm, password_img=password_img)
                
                # 使用用户提供的长度提取水印
                extracted_wm_raw = bwm.extract(filename=temp_img_path, wm_shape=wm_length, mode='str')
                
                print(f"使用用户长度 {wm_length} 得到的原始结果: {repr(extracted_wm_raw)}, 类型: {type(extracted_wm_raw)}")
                
                # 检查提取结果是否有效
                if extracted_wm_raw is not None:
                    # 转换为字符串类型以确保处理一致性
                    extracted_wm_str = str(extracted_wm_raw)
                    
                    # 验证结果的有效性 - 检查是否是单一字符或明显无意义的结果
                    if len(extracted_wm_str) == 1 and extracted_wm_str.isdigit():
                        print(f"单一数字结果: {extracted_wm_str}, 可能不是有效水印")
                    else:
                        # 检查是否包含有意义的文本
                        if len(extracted_wm_str.strip()) > 1 or (len(extracted_wm_str.strip()) == 1 and not extracted_wm_str.isdigit()):
                            print(f"找到有意义的结果: {repr(extracted_wm_str)}")
                            
                            # 清理结果 - 移除控制字符和特殊字符，只保留可打印字符
                            cleaned_result = ""
                            for char in extracted_wm_str:
                                # 检查字符是否为可打印字符（排除控制字符）
                                if 32 <= ord(char) <= 126 or 0x4E00 <= ord(char) <= 0x9FFF or char.isspace():
                                    # 避免某些特殊Unicode字符
                                    if ord(char) < 0x10000 and char not in ['\x00', '\ufffd']:  # 排除替换字符等
                                        cleaned_result += char
                        
                            cleaned_result = cleaned_result.strip()
                            
                            if len(cleaned_result) > 0:
                                print(f"提取成功，清理后结果: {repr(cleaned_result)}")
                                extracted_wm = cleaned_result
                                success = True
                        else:
                            print(f"结果太短或无意义: {repr(extracted_wm_str)}")
            except Exception as e:
                print(f"使用用户提供的长度 {wm_length} 提取失败: {str(e)}")
        
        # 如果使用用户提供的长度未成功，或者用户未提供长度，则尝试自动检测
        if not success:
            print("用户提供的长度未成功或未提供长度，尝试自动检测...")
            
            # 根据盲水印算法的典型参数，文本水印通常使用一维数组
            # 基于算法原理，尝试一些常见的水印长度
            # 生成可能的长度列表，优先考虑常见长度
            possible_lengths = []
            for base_len in [8, 10, 12, 16, 20, 24, 32, 39, 40, 48, 55, 56, 64, 72, 80, 87, 96, 104, 112, 120, 128]:
                # 为每个基础长度添加一些变化
                possible_lengths.extend([base_len, base_len-1, base_len+1])
            
            # 去重并排序，保持优先级
            seen = set()
            ordered_possible_lengths = []
            for item in possible_lengths:
                if item not in seen and item > 0:  # 确保长度大于0
                    seen.add(item)
                    ordered_possible_lengths.append(item)
            
            print("开始尝试不同长度进行水印提取...")
            
            # 先尝试文本模式，使用不同长度
            for length in ordered_possible_lengths:
                try:
                    print(f"尝试长度 {length}")
                    
                    # 创建新的WaterMark实例
                    bwm = WaterMark(password_wm=password_wm, password_img=password_img)
                    
                    # 使用盲水印库的标准方法提取水印 - 使用文本模式
                    extracted_wm_raw = bwm.extract(filename=temp_img_path, wm_shape=length, mode='str')
                    
                    print(f"从长度 {length} 得到的原始结果: {repr(extracted_wm_raw)}, 类型: {type(extracted_wm_raw)}")
                    
                    # 检查提取结果是否有效
                    if extracted_wm_raw is not None:
                        # 转换为字符串类型以确保处理一致性
                        extracted_wm_str = str(extracted_wm_raw)
                        
                        # 验证结果的有效性 - 检查是否是单一字符或明显无意义的结果
                        if len(extracted_wm_str) == 1 and extracted_wm_str.isdigit():
                            print(f"跳过单一数字结果: {extracted_wm_str}")
                            continue
                        
                        # 检查是否包含有意义的文本
                        if len(extracted_wm_str.strip()) > 1 or (len(extracted_wm_str.strip()) == 1 and not extracted_wm_str.isdigit()):
                            print(f"找到有意义的结果: {repr(extracted_wm_str)}")
                            
                            # 清理结果 - 移除控制字符和特殊字符，只保留可打印字符
                            cleaned_result = ""
                            for char in extracted_wm_str:
                                # 检查字符是否为可打印字符（排除控制字符）
                                if 32 <= ord(char) <= 126 or 0x4E00 <= ord(char) <= 0x9FFF or char.isspace():
                                    # 避免某些特殊Unicode字符
                                    if ord(char) < 0x10000 and char not in ['\x00', '\ufffd']:  # 排除替换字符等
                                        cleaned_result += char
                        
                            cleaned_result = cleaned_result.strip()
                            
                            if len(cleaned_result) > 0:
                                print(f"提取成功，清理后结果: {repr(cleaned_result)}")
                                extracted_wm = cleaned_result
                                success = True
                                break  # 找到合理结果后立即退出
                            else:
                                print(f"清理后结果为空: {repr(cleaned_result)}")
                                continue
                        else:
                            print(f"结果太短或无意义: {repr(extracted_wm_str)}")
                            continue
                    else:
                        print(f"长度 {length} 未提取到任何内容")
                        continue
                            
                except Exception as e:
                    print(f"使用长度 {length} 提取失败: {str(e)}")
                    continue

        if not success:
            print("文本模式提取失败，尝试位模式提取并手动转换")
            # 如果文本模式提取失败，尝试位模式提取
            for length in ordered_possible_lengths[:15]:  # 只尝试前15个最常见的长度
                try:
                    print(f"位模式尝试长度 {length}")
                    
                    bwm = WaterMark(password_wm=password_wm, password_img=password_img)
                    extracted_bits = bwm.extract(filename=temp_img_path, wm_shape=length, mode='bit')
                    
                    if extracted_bits is not None and len(extracted_bits) > 0:
                        print(f"位模式提取成功，得到 {len(extracted_bits)} 位数据: {extracted_bits[:20]}...")
                        
                        # 将位数组转换为二进制字符串
                        binary_str = ''.join(['1' if bit else '0' for bit in extracted_bits])
                        print(f"二进制字符串: {binary_str[:50]}...")
                        
                        # 尝试将二进制转换为文本
                        # 首先确保二进制字符串长度是8的倍数
                        while len(binary_str) % 8 != 0:
                            binary_str = binary_str[:-1]  # 移除最后一位直到长度是8的倍数
                        
                        if len(binary_str) > 0:
                            # 将二进制转换为十六进制
                            hex_str = hex(int(binary_str, 2))[2:]  # 去掉'0x'前缀
                            
                            # 确保十六进制字符串长度为偶数
                            if len(hex_str) % 2 == 1:
                                hex_str = '0' + hex_str  # 在前面补0
                            
                            try:
                                extracted_wm = bytes.fromhex(hex_str).decode('utf-8', errors='ignore')
                                print(f"位模式转换成功: {repr(extracted_wm)}")
                                
                                # 清理结果
                                cleaned_result = ""
                                for char in extracted_wm:
                                    if 32 <= ord(char) <= 126 or 0x4E00 <= ord(char) <= 0x9FFF or char.isspace():
                                        if ord(char) < 0x10000 and char not in ['\x00', '\ufffd']:
                                            cleaned_result += char
                                
                                cleaned_result = cleaned_result.strip()
                                
                                if len(cleaned_result) > 0:
                                    extracted_wm = cleaned_result
                                    success = True
                                    print(f"位模式提取成功，清理后: {repr(extracted_wm)}")
                                    break
                                else:
                                    print(f"位模式结果清理后为空: {repr(cleaned_result)}")
                                    continue
                            except Exception as hex_error:
                                print(f"十六进制转换失败: {str(hex_error)}")
                                continue
                        else:
                            print("二进制字符串为空")
                            continue
                    else:
                        print(f"位模式未提取到内容: {extracted_bits}")
                        continue
                except Exception as e:
                    print(f"位模式使用长度 {length} 提取失败: {str(e)}")
                    continue

        if not success:
            print("所有提取尝试都失败了")
            return jsonify({'error': '无法提取文本水印，请确保图片包含水印且参数正确'}), 500

        print(f"最终提取的文本水印: {repr(extracted_wm)}")

        # 返回结果
        result = {
            'success': True,
            'extracted_wm': extracted_wm,
            'message': '文本水印提取成功'
        }

        return jsonify(result)

    except Exception as e:
        print(f"解密过程出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    """下载文件接口"""
    import re
    # 确保filename是安全的，防止路径遍历攻击
    if not re.match(r'^[\w\.-]+$', filename):
        print(f"无效的文件名格式: {filename}")
        return jsonify({'error': '无效的文件名'}), 400
        
    file_path = os.path.join(TEMP_DIR, filename)
    
    # 添加调试日志
    print(f"尝试下载文件: {file_path}")
    print(f"当前工作目录: {os.getcwd()}")
    print(f"临时目录绝对路径: {os.path.abspath(TEMP_DIR)}")
    print(f"完整文件路径: {os.path.abspath(file_path)}")
    print(f"文件路径存在: {os.path.exists(file_path)}")
    
    if os.path.exists(file_path):
        print(f"文件存在，大小: {os.path.getsize(file_path)} 字节")
        return send_file(file_path, as_attachment=True)
    else:
        print(f"目录内容: {os.listdir(TEMP_DIR)}")
        return jsonify({'error': '文件不存在'}), 404


@app.route('/api/test', methods=['GET'])
def test():
    """测试接口"""
    return jsonify({'message': 'API服务正常运行'})


@app.route('/api/users/<user_id>', methods=['GET'])
def get_user_info(user_id):
    """获取用户信息接口"""
    user_key = get_user_key(user_id)
    if user_key:
        return jsonify({
            'success': True,
            'user_id': user_id,
            'password_img': user_key['password_img'],
            'password_wm': user_key['password_wm']
        })
    else:
        return jsonify({'success': False, 'error': '用户不存在'}), 404


@app.route('/api/list-files', methods=['GET'])
def list_files():
    """列出临时目录中的文件 - 用于调试"""
    try:
        files = os.listdir(TEMP_DIR)
        abs_temp_dir = os.path.abspath(TEMP_DIR)
        return jsonify({'files': files, 'temp_dir': abs_temp_dir})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("盲水印API服务启动中...")
    print("服务地址: http://localhost:5000")
    print("当前工作目录:", os.getcwd())
    print("临时文件目录绝对路径:", os.path.abspath(TEMP_DIR))
    print("支持的文件格式: PNG, JPG, JPEG")
    print("API文档:")
    print("  POST /api/encrypt - 图片加密(文本水印)")
    print("  POST /api/decrypt - 图片解密(文本水印) - 参数: image(必填), user_id(必填), password_img, password_wm, wm_length(可选)")
    print("  GET  /api/download/<filename> - 下载文件")
    print("  GET  /api/test - 测试接口")
    print("  GET  /api/users/<user_id> - 获取用户信息")
    print("  GET  /api/list-files - 列出临时文件（调试用）")
    app.run(debug=False, host='0.0.0.0', port=5000)  # 禁用调试模式