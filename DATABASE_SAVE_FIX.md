# 数据库保存问题修复 - user_id 不匹配

## 🔍 问题诊断

### 症状
- 添加水印后，后端日志显示"水印记录已保存到数据库，ID: X"
- 但在个人中心页面看不到任何记录
- 数据库中确实有记录，但 user_id 与当前登录用户不匹配

### 根本原因
**EncryptTab.vue 组件在加密时没有传递 user_id 参数**，导致后端使用自动生成的 UUID 作为 user_id，而不是当前登录用户的 ID。

```javascript
// ❌ 错误代码（修复前）
const formData = new FormData()
formData.append('image', form.image)
formData.append('wm_content', form.wmContent)
formData.append('password_img', form.passwordImg)
formData.append('password_wm', form.passwordWm)
// 缺少 user_id 参数！
```

### 数据分析
- 数据库中记录的 user_id: `cd107418...` 和 `b548f54a...` (自动生成的 UUID)
- 前端查询的 user_id: `2df89fae-e023-468b-860e-0e831f02e42f` (登录用户的 ID)
- **两者不匹配！**

## ✅ 修复方案

### 修复文件
**文件**: `frontend/src/components/EncryptTab.vue`  
**位置**: `submitEncrypt` 函数

### 修复代码
```javascript
try {
  loading.value = true
  const formData = new FormData()
  
  // 获取当前登录用户的 user_id
  const userStr = localStorage.getItem('blindtest_user')
  let currentUserId = ''
  if (userStr) {
    try {
      const user = JSON.parse(userStr)
      currentUserId = user.user_id || ''
    } catch (e) {
      console.error('解析用户信息失败:', e)
    }
  }
  
  formData.append('image', form.image)
  formData.append('wm_content', form.wmContent)
  formData.append('password_img', form.passwordImg)
  formData.append('password_wm', form.passwordWm)
  // 添加 user_id 参数
  if (currentUserId) {
    formData.append('user_id', currentUserId)
  }
  
  // ... 后续代码
}
```

### 关键改动
1. ✅ 从 LocalStorage 读取当前登录用户信息
2. ✅ 解析获取 user_id
3. ✅ 将 user_id 添加到 FormData 中传递给后端
4. ✅ 异常处理：如果解析失败，记录错误日志

## 🧪 验证方法

### 步骤 1：清除旧数据（可选）
```sql
-- 删除测试产生的不一致记录
DELETE FROM watermark_records WHERE user_id NOT IN (SELECT user_id FROM users);
```

### 步骤 2：重新测试
1. 刷新浏览器（`Ctrl + Shift + R`）
2. 登录账号
3. 上传一张图片并添加水印
4. 查看后端日志

**预期日志**：
```
临时文件保存到：...
水印图片保存到：...
返回给前端的文件名：..., 水印长度：...
水印记录已保存到数据库，ID: 3  ← 新的记录
```

### 步骤 3：检查数据库
```bash
python verify_save_function.py --user-id '您的user_id'
```

或使用 SQL 查询：
```sql
SELECT id, original_filename, wm_content, created_at 
FROM watermark_records 
WHERE user_id = '您的user_id'
ORDER BY created_at DESC;
```

✅ **应该能看到刚才添加的记录**

### 步骤 4：查看个人中心
访问 `http://localhost:3000/profile`

✅ **"我的水印记录"表格应该显示新添加的记录**

## 📊 数据流向

### 修复前 ❌
```
前端 EncryptTab → /api/encrypt (无 user_id)
                  ↓
              后端自动生成 UUID
                  ↓
              保存到数据库 (user_id = 自动生成的 UUID)
                  ↓
              前端查询 (user_id = 登录用户 ID)
                  ↓
              查不到记录 ❌
```

### 修复后 ✅
```
前端 EncryptTab → 读取 LocalStorage 获取 user_id
                  ↓
              /api/encrypt (包含 user_id)
                  ↓
              后端使用传入的 user_id
                  ↓
              保存到数据库 (user_id = 登录用户 ID)
                  ↓
              前端查询 (user_id = 登录用户 ID)
                  ↓
              查到记录 ✅
```

## ⚠️ 注意事项

### 1. LocalStorage 数据格式
确保 LocalStorage 中的用户数据格式正确：
```javascript
{
  "user_id": "2df89fae-e023-468b-860e-0e831f02e42f",
  "username": "testuser",
  "password_img": 1,
  "password_wm": 1
}
```

### 2. 异常处理
代码包含了完整的异常处理：
- 如果 LocalStorage 为空 → `currentUserId = ''`
- 如果 JSON 解析失败 → 记录错误日志，`currentUserId = ''`
- 如果 user_id 不存在 → 不传递该参数，后端会生成新的 UUID

### 3. 向后兼容
即使没有 user_id，加密功能仍然可以正常工作，只是记录不会关联到特定用户。

## 🎯 完整测试流程

1. **登录系统**
   ```
   http://localhost:3000/
   ```

2. **添加水印**
   - 进入首页
   - 选择"图片加密"标签
   - 上传图片
   - 输入水印内容
   - 点击"开始加密"

3. **验证保存成功**
   - 查看后端日志是否有"水印记录已保存到数据库"
   - 访问个人中心页面
   - 检查表格中是否显示新记录

4. **测试下载功能**
   - 在记录表格中点击"下载"按钮
   - 验证文件是否正确下载

## 💡 相关问题排查

### 问题 1：仍然看不到记录
**检查**：
```javascript
// 浏览器 Console 执行
console.log('当前用户:', JSON.parse(localStorage.getItem('blindtest_user')))
```

**确认**：
- user_id 是否存在
- 是否与数据库中记录的 user_id 一致

### 问题 2：后端日志没有显示保存成功
**可能原因**：
- 数据库连接失败
- save_watermark_record 函数未调用
- 异常被捕获

**解决方法**：
查看后端终端完整日志

### 问题 3：前端显示网络错误
**检查**：
- F12 Network 面板查看 API 请求状态
- 确认后端服务正在运行（端口 5000）
- 确认前端代理配置正确

## 📝 总结

本次修复的核心是：
- ✅ **确保加密时使用登录用户的 user_id**
- ✅ **从 LocalStorage 读取用户信息**
- ✅ **将 user_id 传递给后端 API**
- ✅ **保证数据库记录与用户关联**

修复后，每次添加水印都会自动保存到当前登录用户名下，并在个人中心正确展示！🎉
