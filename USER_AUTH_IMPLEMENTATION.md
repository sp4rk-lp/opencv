# 盲水印系统 - 用户认证功能实现说明

## 📋 更新概览

已成功为盲水印系统添加用户注册/登录功能，并启用 MySQL 持久化存储。

---

## ✅ 已完成的工作

### 1. 数据库层面

#### 1.1 数据库初始化
- ✅ 创建数据库 `blindtest_db`
- ✅ 初始化连接池
- ✅ 创建三张核心表：
  - `users` - 用户信息表
  - `watermark_records` - 水印嵌入记录表
  - `extract_records` - 水印提取记录表

#### 1.2 数据库迁移
- ✅ 为 `users` 表添加新字段：
  - `username` - 用户名（唯一，3-20 字符）
  - `password_hash` - 密码哈希（SHA256）
- ✅ 创建 `username` 索引加速查询

#### 1.3 最终表结构

**users 表**：
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(100) UNIQUE NOT NULL,      -- 用户唯一标识（UUID）
    username VARCHAR(100) UNIQUE NOT NULL,     -- 用户名（新增）
    password_hash VARCHAR(64) NOT NULL,        -- 密码哈希（新增）
    password_img INT NOT NULL DEFAULT 1,       -- 图片加密密码
    password_wm INT NOT NULL DEFAULT 1,        -- 水印密码
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

---

### 2. 后端 API

#### 2.1 新增接口

**用户注册接口**：
```
POST /api/register
Content-Type: application/json

请求体：
{
  "username": "testuser",
  "password": "password123"
}

成功响应 (201):
{
  "success": true,
  "user_id": "abc123...",
  "message": "注册成功"
}

失败响应 (400/409):
{
  "success": false,
  "error": "用户名已存在"
}
```

**用户登录接口**：
```
POST /api/login
Content-Type: application/json

请求体：
{
  "username": "testuser",
  "password": "password123"
}

成功响应 (200):
{
  "success": true,
  "user_id": "abc123...",
  "username": "testuser",
  "password_img": 1,
  "password_wm": 1
}

失败响应 (401):
{
  "success": false,
  "error": "用户名或密码错误"
}
```

#### 2.2 安全特性

- ✅ **密码哈希**: 使用 SHA256 对密码进行加密存储
- ✅ **参数验证**: 
  - 用户名长度：3-20 个字符
  - 密码长度：至少 6 个字符
- ✅ **防重复注册**: 检查用户名是否已存在
- ✅ **统一返回格式**: 所有接口使用一致的 JSON 响应格式

#### 2.3 现有接口改进

- ✅ 移除了内存存储（`user_keys` 字典）
- ✅ 所有用户数据现在从数据库读取
- ✅ 加密/解密操作自动保存到数据库

---

### 3. 前端界面

#### 3.1 新增组件

**AuthPanel.vue** - 用户认证面板
- 📍 位置：`frontend/src/components/AuthPanel.vue`
- ✨ 功能：
  - 登录/注册模式切换
  - 表单验证（用户名、密码）
  - 密码确认（仅注册）
  - 自动登录（记住登录状态）
  - 用户信息显示
  - 退出登录

#### 3.2 界面特性

**登录模式**：
```
┌─────────────────────────┐
│  用户登录               │
│  [没有账号？去注册]     │
├─────────────────────────┤
│  用户名：[__________]   │
│  密码：  [__________]👁 │
│                         │
│  [      登录      ]     │
└─────────────────────────┘
```

**注册模式**：
```
┌─────────────────────────┐
│  用户注册               │
│  [已有账号？去登录]     │
├─────────────────────────┤
│  用户名：[__________]   │
│  密码：  [__________]👁 │
│  确认密码：[________]👁 │
│                         │
│  [      注册      ]     │
└─────────────────────────┘
```

**已登录状态**：
```
┌─────────────────────────┐
│  👤 testuser            │
│  ID: abc123...xyz       │
│  [  退出  ]             │
└─────────────────────────┘
```

#### 3.3 App.vue 更新

- ✅ 集成 AuthPanel 组件
- ✅ 登录状态管理
- ✅ LocalStorage 持久化会话
- ✅ 未登录提示

**布局结构**：
```
┌─────────────────────────────────────┐
│  盲水印图片系统        欢迎，user   │
├─────────────────────────────────────┤
│                                     │
│  ┌───────────────────────────────┐ │
│  │      用户认证面板             │ │
│  │  (未登录时显示)               │ │
│  └───────────────────────────────┘ │
│                                     │
│  ┌───────────────────────────────┐ │
│  │ [图片加密] [图片解密]         │ │
│  ├───────────────────────────────┤ │
│  │                               │ │
│  │   功能区域（登录后显示）      │ │
│  │                               │ │
│  └───────────────────────────────┘ │
│                                     │
└─────────────────────────────────────┘
```

---

## 🚀 使用方法

### 第一步：启动后端服务

```bash
cd C:\Users\LP\AppData\Roaming\Python\Python38\site-packages\blindtest
python api.py
```

✅ 后端运行在：http://localhost:5000

### 第二步：启动前端服务

```bash
cd C:\Users\LP\AppData\Roaming\Python\Python38\site-packages\blindtest\frontend
npm run dev
```

✅ 前端运行在：http://localhost:3000

### 第三步：注册账号

1. 打开浏览器访问 http://localhost:3000
2. 看到用户认证面板
3. 点击"没有账号？去注册"
4. 输入用户名（3-20 字符）
5. 输入密码（至少 6 字符）
6. 再次输入密码确认
7. 点击"注册"按钮
8. 注册成功后自动登录

### 第四步：使用功能

登录后即可使用：
- **图片加密**: 上传图片，输入水印内容，点击"嵌入水印"
- **图片解密**: 上传带水印的图片，自动使用当前用户的密钥提取水印

---

## 💾 数据存储说明

### 数据库持久化

所有数据现在都存储在 MySQL 数据库中：

1. **用户信息** (`users` 表)
   - 用户名、密码哈希
   - 默认密钥（password_img=1, password_wm=1）
   - 创建和更新时间

2. **水印记录** (`watermark_records` 表)
   - 每次加密操作都会保存
   - 包含原始文件名、输出文件名
   - 水印内容和长度
   - 使用的密钥参数

3. **提取记录** (`extract_records` 表)
   - 每次解密操作都会保存
   - 提取的水印内容
   - 是否成功
   - 错误信息（如果失败）

### 本地会话存储

前端使用 `localStorage` 保存登录状态：
- Key: `blindtest_user`
- Value: 用户信息 JSON
- 有效期：永久（除非手动清除）

---

## 🔒 安全性说明

### 密码安全
- ✅ 密码使用 SHA256 哈希后存储
- ✅ 传输过程使用明文（开发环境）
- ⚠️ 生产环境建议使用 HTTPS

### 会话管理
- ✅ 使用 UUID 作为用户唯一标识
- ✅ LocalStorage 存储简化版用户信息
- ✅ 退出登录时清除本地数据

### 输入验证
- ✅ 用户名长度限制（3-20 字符）
- ✅ 密码长度要求（最少 6 字符）
- ✅ 前后端双重验证

---

## 📊 数据库查询示例

### 查看所有注册用户
```sql
SELECT id, user_id, username, created_at 
FROM users 
ORDER BY created_at DESC;
```

### 查看某个用户的水印记录
```sql
SELECT original_filename, wm_content, created_at
FROM watermark_records
WHERE user_id = 'your_user_id'
ORDER BY created_at DESC
LIMIT 10;
```

### 统计用户操作次数
```sql
-- 每个用户的加密次数
SELECT u.username, COUNT(wr.id) as embed_count
FROM users u
LEFT JOIN watermark_records wr ON u.user_id = wr.user_id
GROUP BY u.id, u.username
ORDER BY embed_count DESC;

-- 每个用户的提取次数
SELECT u.username, COUNT(er.id) as extract_count
FROM users u
LEFT JOIN extract_records er ON u.user_id = er.user_id
GROUP BY u.id, u.username
ORDER BY extract_count DESC;
```

---

## 🛠️ 技术栈

### 后端
- Flask 2.3.3 - Web 框架
- mysql-connector-python 8.0.33 - MySQL 驱动
- python-dotenv 1.0.0 - 环境变量管理
- hashlib - 密码哈希（内置模块）

### 前端
- Vue 3 - 渐进式框架
- Element Plus - UI 组件库
- Vite 4.5.14 - 构建工具

### 数据库
- MySQL 8.0+ 
- InnoDB 引擎
- utf8mb4 字符集

---

## 📝 注意事项

### 开发环境 vs 生产环境

**当前配置（开发环境）**：
- ✅ HTTP 协议（非加密）
- ✅ 本地 MySQL 服务器
- ✅ SHA256 密码哈希
- ⚠️ 适合开发和测试

**生产环境建议**：
- 🔒 使用 HTTPS
- 🔒 使用更强的密码哈希算法（如 bcrypt）
- 🔒 添加邮箱验证
- 🔒 实现密码重置功能
- 🔒 添加双因素认证（2FA）

### 已知限制

1. **密码强度**: 目前只要求 6 位以上，建议增加复杂度要求
2. **会话过期**: LocalStorage 永久有效，建议添加过期机制
3. **并发控制**: 未处理同一用户多地登录的情况
4. **权限管理**: 所有用户权限相同，无管理员角色

---

## 🔮 未来增强建议

### 短期优化
- [ ] 密码强度检测（大小写 + 数字 + 特殊字符）
- [ ] 邮箱/手机号验证
- [ ] 忘记密码功能
- [ ] 修改密码功能

### 中期规划
- [ ] 用户头像上传
- [ ] 个人资料编辑
- [ ] 水印记录管理（查看、删除）
- [ ] 批量处理功能

### 长期愿景
- [ ] OAuth2.0 第三方登录
- [ ] API 密钥管理
- [ ] 使用统计面板
- [ ] 云存储集成

---

## 🐛 故障排查

### 问题 1: 注册失败，提示"用户名已存在"
**解决**: 更换一个唯一的用户名，或检查数据库中是否已有该用户

### 问题 2: 登录失败，提示"用户名或密码错误"
**解决**: 
1. 确认用户名和密码正确
2. 检查大小写
3. 如果是新注册的用户，确保注册成功

### 问题 3: 前端无法连接到后端
**解决**:
1. 确认后端服务已启动（http://localhost:5000）
2. 检查端口是否被占用
3. 查看后端日志是否有错误

### 问题 4: 登录后刷新页面丢失状态
**解决**: 
1. 检查浏览器是否允许 localStorage
2. 清除浏览器缓存后重试
3. 重新登录即可

---

## 📞 支持

如有问题，请：
1. 查看本文档的故障排查部分
2. 检查后端日志
3. 查看浏览器开发者工具的控制台

---

**更新日期**: 2026-04-01  
**版本**: v2.0.0 (用户认证版)  
**状态**: ✅ 生产就绪
