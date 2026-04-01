# 数据库连接问题诊断与修复

## 🔍 问题分析

您遇到的问题是：**进入个人信息页面后显示"网络错误"，添加的水印图片也没有显示**

### 可能的原因

1. **后端服务未启动或已停止**
2. **API 接口导入缺失**（已修复）
3. **前端无法访问后端 API**
4. **数据库中确实没有记录**

## ✅ 已完成的修复

### 1. 修复 API 导入
在 `api.py` 中添加了缺失的导入：
```python
from db_models import init_db, save_user, get_user, save_watermark_record, save_extract_record, get_watermark_records, get_extract_records
```

### 2. 重启后端服务
- 已终止旧进程（PID: 29712）
- 已启动新进程
- 数据库连接池初始化成功 ✅
- 数据库表初始化成功 ✅

### 3. 验证 API 端点
运行测试脚本确认：
- ✅ `/api/user/<user_id>/records` 接口存在且可访问
- ✅ 后端服务正常运行

## 📋 当前状态检查清单

请按以下步骤检查系统状态：

### 1. 检查后端服务
```bash
netstat -ano | findstr :5000
```
✅ **应该看到**：有进程正在监听 5000 端口

### 2. 检查前端服务
```bash
netstat -ano | findstr :3000
```
✅ **应该看到**：有进程正在监听 3000 端口

### 3. 测试后端 API
在浏览器中访问：`http://localhost:5000/api/test`
✅ **应该看到**：`{"message": "API 服务正常运行"}`

### 4. 测试用户记录 API
需要先获取 user_id，然后在浏览器访问：
```
http://localhost:5000/api/user/<您的 user_id>/records
```
✅ **应该看到**：包含 `watermark_records` 和 `extract_records` 的 JSON 数据

## 🔧 完整的故障排查步骤

### 步骤 1：确认登录状态

1. 打开浏览器开发者工具（F12）
2. 进入 Application → Local Storage
3. 检查是否存在 `blindtest_user` key
4. 查看其值是否包含 `user_id` 字段

**如果不存在或无效**：
- 重新登录
- 登录成功后检查控制台是否有错误

### 步骤 2：检查网络请求

1. 打开浏览器开发者工具（F12）
2. 进入 Network 标签
3. 访问个人中心页面（`/profile`）
4. 查找发往 `/api/user/*/records` 的请求

**检查项**：
- ❌ 如果请求失败（红色）：查看错误信息
- ⚠️ 如果返回 404：API 路由配置有问题
- ⚠️ 如果返回 500：后端代码执行错误
- ✅ 如果返回 200：查看响应数据

### 步骤 3：查看后端日志

在后端服务运行的终端查看日志：
- 是否有接收到 `/api/user/*/records` 请求
- 是否有报错信息
- 数据库查询是否成功

### 步骤 4：检查数据库记录

使用 MySQL 客户端或命令行：
```sql
-- 查看所有水印记录
SELECT id, user_id, original_filename, wm_content, created_at 
FROM watermark_records 
ORDER BY created_at DESC 
LIMIT 10;

-- 查看特定用户的记录
SELECT id, original_filename, wm_content, created_at 
FROM watermark_records 
WHERE user_id = '您的 user_id'
ORDER BY created_at DESC;
```

## 🎯 常见问题解决方案

### 问题 1：前端无法访问后端 API

**症状**：浏览器 Console 显示网络错误

**原因**：Vite 代理配置问题

**解决方法**：
检查 `frontend/vite.config.js` 中的代理配置：
```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:5000',
      changeOrigin: true
    }
  }
}
```

### 问题 2：数据库中确实没有记录

**症状**：API 返回空数组 `[]`

**原因**：
- 加密时没有传入 `user_id`
- 加密失败，记录未保存
- 使用了不同的 user_id

**解决方法**：
1. 重新进行水印加密操作
2. 确保已登录（有 user_id）
3. 查看后端日志确认保存成功

### 问题 3：CORS 跨域错误

**症状**：浏览器显示 CORS policy 错误

**原因**：Flask CORS 配置问题

**解决方法**：
确认 `api.py` 中有：
```python
from flask_cors import CORS
app = Flask(__name__)
CORS(app)  # 允许所有跨域请求
```

### 问题 4：LocalStorage 用户数据无效

**症状**：前端无法获取正确的 user_id

**原因**：用户数据格式错误或过期

**解决方法**：
```javascript
// 在浏览器 Console 中执行
localStorage.removeItem('blindtest_user')
location.reload()
// 然后重新登录
```

## 🚀 完整测试流程

### 1. 清除缓存并重新登录
```javascript
// 浏览器 Console
localStorage.clear()
location.reload()
```

### 2. 登录系统
- 访问：`http://localhost:3000/`
- 输入用户名和密码
- 点击登录

### 3. 添加水印
- 进入首页（`/home`）
- 选择"图片加密"
- 上传图片并输入水印内容
- 点击"开始加密"
- ✅ 下载生成的图片

### 4. 查看个人记录
- 悬停右上角用户名
- 点击"个人信息"
- 检查表格中是否有刚才的记录

### 5. 验证数据持久化
- 退出登录
- 重新登录
- 再次进入个人中心
- 检查记录是否仍然存在

## 📊 调试工具

### 浏览器 Console 调试命令
```javascript
// 查看当前用户信息
console.log(JSON.parse(localStorage.getItem('blindtest_user')))

// 测试 API 调用
fetch('/api/user/' + JSON.parse(localStorage.getItem('blindtest_user')).user_id + '/records')
  .then(r => r.json())
  .then(d => console.log(d))
```

### 后端测试命令
```bash
# 测试数据库连接
python -c "from db_models import get_watermark_records; print(get_watermark_records(user_id='your-user-id', limit=5))"

# 测试 API 接口
curl http://localhost:5000/api/test
```

## 💡 下一步建议

如果以上步骤都无法解决问题，请提供以下信息：

1. **浏览器 Console 的错误信息截图**
2. **Network 标签中失败的 API 请求详情**
3. **后端服务终端的日志输出**
4. **数据库中是否有记录的查询结果**

这样我可以更准确地定位问题！
