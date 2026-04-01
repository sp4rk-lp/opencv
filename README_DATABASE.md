# 盲水印系统 - MySQL 数据库持久化版本

## 项目简介
这是一个基于 Flask + Vue3 的盲水印系统，支持在图片中嵌入和提取文本水印。本项目已集成 MySQL 数据库，实现数据持久化存储。

## 技术栈
- **后端**: Flask 2.3.3
- **前端**: Vue 3 + Vite
- **数据库**: MySQL 8.0+
- **图像处理**: OpenCV, PyWavelets, numpy

## 数据库配置

### 1. 安装 MySQL
确保你已安装 MySQL 8.0 或更高版本。

### 2. 创建数据库用户（可选）
```sql
CREATE USER 'blindtest'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON blindtest_db.* TO 'blindtest'@'localhost';
FLUSH PRIVILEGES;
```

### 3. 配置环境变量
复制环境变量配置文件并修改：
```bash
cp .env.example .env
```

编辑 `.env` 文件，配置你的数据库信息：
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=blindtest_db
```

### 4. 初始化数据库
运行初始化脚本创建数据库和表：
```bash
python init_database.py
```

初始化后会创建以下表：
- `users`: 用户信息表
- `watermark_records`: 水印嵌入记录表
- `extract_records`: 水印提取记录表

## 安装依赖

### 后端依赖
```bash
pip install -r requirements.txt
```

### 前端依赖
```bash
cd frontend
npm install
```

## 运行服务

### 方式一：使用启动脚本（推荐）
```bash
python start_system.py
```

### 方式二：分别启动

#### 1. 启动后端服务
```bash
python api.py
```
后端服务运行在：http://localhost:5000

#### 2. 启动前端服务
```bash
cd frontend
npm run dev
```
前端服务运行在：http://localhost:3000

## API 接口文档

### 1. 图片加密（嵌入水印）
**POST** `/api/encrypt`

参数：
- `image`: 图片文件（必填）
- `wm_content`: 水印文本内容（必填）
- `user_id`: 用户 ID（可选，自动生成）
- `password_img`: 图片加密密码（可选，默认 1）
- `password_wm`: 水印密码（可选，默认 1）

返回：
```json
{
  "success": true,
  "user_id": "xxx",
  "output_file": "watermarked_xxx.png",
  "wm_length": 87,
  "wm_shape": 87,
  "message": "文本水印嵌入成功"
}
```

### 2. 图片解密（提取水印）
**POST** `/api/decrypt`

参数：
- `image`: 图片文件（必填）
- `user_id`: 用户 ID（必填）
- `wm_length`: 水印长度（可选，用于加速提取）
- `password_img`: 图片加密密码（可选）
- `password_wm`: 水印密码（可选）

返回：
```json
{
  "success": true,
  "extracted_wm": "提取的水印内容",
  "message": "文本水印提取成功"
}
```

### 3. 下载水印图片
**GET** `/api/download/<filename>`

### 4. 获取用户信息
**GET** `/api/users/<user_id>`

### 5. 测试接口
**GET** `/api/test`

## 数据库表结构

### users (用户信息表)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| user_id | VARCHAR(100) | 用户 ID（唯一） |
| password_img | INT | 图片加密密码 |
| password_wm | INT | 水印密码 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### watermark_records (水印嵌入记录表)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| user_id | VARCHAR(100) | 用户 ID |
| original_filename | VARCHAR(255) | 原始文件名 |
| output_filename | VARCHAR(255) | 输出文件名 |
| wm_content | TEXT | 水印内容 |
| wm_length | INT | 水印长度 |
| wm_shape | INT | 水印形状 |
| password_img | INT | 图片加密密码 |
| password_wm | INT | 水印密码 |
| file_path | VARCHAR(500) | 文件路径 |
| created_at | TIMESTAMP | 创建时间 |
| is_deleted | TINYINT(1) | 是否删除 |

### extract_records (水印提取记录表)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| user_id | VARCHAR(100) | 用户 ID |
| filename | VARCHAR(255) | 文件名 |
| extracted_wm | TEXT | 提取的水印 |
| password_img | INT | 图片加密密码 |
| password_wm | INT | 水印密码 |
| wm_length | INT | 水印长度 |
| file_path | VARCHAR(500) | 文件路径 |
| created_at | TIMESTAMP | 创建时间 |
| is_success | TINYINT(1) | 是否成功 |
| error_message | TEXT | 错误信息 |

## 功能特性

✅ **数据持久化**
- 用户信息永久保存，重启不丢失
- 所有水印操作记录可追溯
- 支持历史记录查询

✅ **安全性**
- 数据库连接池管理
- SQL 注入防护
- 用户密钥安全存储

✅ **性能优化**
- 数据库连接池复用连接
- 自动垃圾回收
- 智能水印长度猜测算法

✅ **易用性**
- 前后端分离架构
- RESTful API 设计
- 友好的错误提示

## 常见问题

### 1. 数据库连接失败
- 检查 MySQL 服务是否启动
- 验证 `.env` 文件中的数据库配置
- 确认数据库用户权限

### 2. 无法提取水印
- 确保使用正确的 user_id
- 尝试提供准确的 wm_length 参数
- 检查图片是否包含水印

### 3. 端口被占用
修改 `api.py` 或 `vite.config.js` 中的端口配置

## 开发环境
- Python 3.8+
- Node.js 16+
- MySQL 8.0+

## 许可证
MIT License

## 联系方式
如有问题请提交 Issue 或联系开发者。
