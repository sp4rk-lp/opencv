# 盲水印系统 - 数据库配置快速开始

## 第一步：安装 MySQL 数据库依赖

```bash
pip install -r requirements.txt
```

## 第二步：配置数据库连接

### 方法一：使用配置向导（推荐）

运行配置向导脚本：

```bash
python setup_database.py
```

按提示输入你的 MySQL 配置信息：
- MySQL 主机地址（默认：localhost）
- MySQL 端口（默认：3306）
- MySQL 用户名（默认：root）
- MySQL 密码
- 数据库名称（默认：blindtest_db）

### 方法二：手动创建配置文件

1. 复制示例文件：
```bash
cp .env.example .env
```

2. 编辑 `.env` 文件，修改为你的实际配置：
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=blindtest_db
```

## 第三步：初始化数据库

运行数据库初始化脚本：

```bash
python init_database.py
```

成功输出示例：
```
============================================================
盲水印系统 - 数据库初始化
============================================================

步骤 1: 创建数据库...
✓ 数据库创建成功

步骤 2: 初始化数据库连接池...
✓ 连接池初始化成功

步骤 3: 创建数据表...
✓ 数据表创建成功

============================================================
数据库初始化完成！
============================================================

创建的表:
  - users (用户信息表)
  - watermark_records (水印嵌入记录表)
  - extract_records (水印提取记录表)
```

## 第四步：启动系统

### 方式一：使用启动脚本（推荐）

```bash
python start_system.py
```

### 方式二：分别启动

1. **启动后端服务**（新窗口）：
```bash
python api.py
```
后端服务运行在：http://localhost:5000

2. **启动前端服务**（新窗口）：
```bash
cd frontend
npm run dev
```
前端服务运行在：http://localhost:3000

## 验证数据库连接

访问测试接口：http://localhost:5000/api/test

如果看到以下响应，说明数据库连接成功：
```json
{
  "message": "API 服务正常运行"
}
```

## 测试功能

### 1. 嵌入水印
- 访问前端界面：http://localhost:3000
- 选择"加密"标签页
- 上传一张图片
- 输入水印内容（如："Hello World"）
- 点击"嵌入水印"
- 成功后会返回水印图片和用户 ID

### 2. 提取水印
- 切换到"解密"标签页
- 上传刚才生成的水印图片
- 输入之前返回的用户 ID
- 点击"提取水印"
- 成功后会显示提取的水印内容

## 查看数据库记录

连接 MySQL 数据库查看记录：

```sql
-- 查看所有用户
SELECT * FROM users;

-- 查看水印嵌入记录
SELECT * FROM watermark_records ORDER BY created_at DESC LIMIT 10;

-- 查看水印提取记录
SELECT * FROM extract_records ORDER BY created_at DESC LIMIT 10;
```

## 常见问题

### Q1: 提示"MySQL 服务未启动"
**解决方法**：启动 MySQL 服务
- Windows: `net start MySQL80`（服务名可能不同）
- macOS: `brew services start mysql`
- Linux: `sudo systemctl start mysql`

### Q2: 提示"Access denied for user 'root'@'localhost'"
**解决方法**：
1. 检查 `.env` 文件中的用户名和密码是否正确
2. 如果使用非 root 用户，确保该用户有足够权限

### Q3: 数据库已存在，初始化失败
**解决方法**：
- 如果想重新创建，先删除旧数据库：
```sql
DROP DATABASE IF EXISTS blindtest_db;
```
- 然后重新运行：`python init_database.py`

### Q4: 端口 5000 被占用
**解决方法**：修改 `api.py` 中的端口号：
```python
app.run(debug=False, host='0.0.0.0', port=5001)  # 改为 5001
```

## 数据库配置说明

### 环境变量参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| DB_HOST | MySQL 服务器地址 | localhost |
| DB_PORT | MySQL 服务器端口 | 3306 |
| DB_USER | MySQL 用户名 | root |
| DB_PASSWORD | MySQL 密码 | (空) |
| DB_NAME | 数据库名称 | blindtest_db |

### 数据库权限要求

最小权限需求：
- CREATE（创建数据库和表）
- INSERT（插入数据）
- SELECT（查询数据）
- UPDATE（更新数据）
- DELETE（删除数据）

### 创建专用数据库用户（可选）

```sql
-- 创建用户
CREATE USER 'blindtest'@'localhost' IDENTIFIED BY 'your_secure_password';

-- 授权
GRANT CREATE, INSERT, SELECT, UPDATE, DELETE ON blindtest_db.* TO 'blindtest'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;
```

然后在 `.env` 文件中使用新用户：
```env
DB_USER=blindtest
DB_PASSWORD=your_secure_password
```

## 下一步

配置完成后，你可以：
1. 使用 Web 界面进行水印嵌入和提取
2. 查看数据库中的历史记录
3. 通过 API 接口集成到其他系统
4. 查看 `README_DATABASE.md` 了解更多 API 详情

祝你使用愉快！🎉
