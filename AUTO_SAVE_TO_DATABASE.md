# 水印自动保存到数据库 - 完整使用指南

## ✅ 功能说明

系统现在已经实现了**完整的自动保存功能**：

1. **每次加密水印后** → 自动保存到数据库
2. **个人中心页面** → 展示所有历史记录
3. **支持下载** → 可以直接从个人中心下载水印图片

## 🔄 完整工作流程

### 步骤 1：登录系统
```
访问：http://localhost:3000/
输入用户名和密码
点击登录
```
✅ 成功后跳转到 `/home` 页面

### 步骤 2：添加水印（自动保存）
```
1. 在首页"图片加密"标签页
2. 上传一张图片（PNG/JPG/JPEG）
3. 输入水印内容（如："Hello World"）
4. 设置图片密钥和水印密钥（可选）
5. 点击"开始加密"
6. 下载生成的水印图片
```

✅ **关键**：此时系统会自动将以下信息保存到数据库：
- 原始文件名
- 输出文件名
- 水印内容
- 水印长度
- 图片密钥
- 水印密钥
- 文件存储路径
- 创建时间

### 步骤 3：查看个人记录
```
1. 鼠标悬停右上角用户名
2. 点击"个人信息"
3. 进入 /profile 页面
```

✅ 页面会显示：
- **用户信息卡片**：头像、用户名、ID、注册时间
- **我的水印记录表格**：所有加密过的图片记录
- **我的提取记录表格**：所有提取过的记录

### 步骤 4：下载历史文件
```
在"我的水印记录"表格中
找到目标记录
点击"下载"按钮
```

✅ 自动下载原始文件名的水印图片

## 📊 数据库保存详情

### 保存的字段信息

当您在 `/api/encrypt` 接口成功添加水印后，系统会在 `watermark_records` 表中保存一条记录：

| 字段名 | 说明 | 示例值 |
|--------|------|--------|
| id | 记录 ID（自增主键） | 1 |
| user_id | 用户 ID | "abc-123-def" |
| original_filename | 原始文件名 | "test.png" |
| output_filename | 输出文件名 | "watermarked_xyz.png" |
| wm_content | 水印内容 | "Hello World" |
| wm_length | 水印长度 | 87 |
| wm_shape | 水印形状 | 87 |
| password_img | 图片密钥 | 1 |
| password_wm | 水印密钥 | 1 |
| file_path | 文件路径 | "/path/to/file.png" |
| created_at | 创建时间 | 2024-01-01 12:00:00 |
| is_deleted | 删除标记 | 0（未删除） |

### SQL 查询示例

查看最近添加的水印记录：
```sql
SELECT 
    id,
    original_filename,
    wm_content,
    wm_length,
    password_img,
    password_wm,
    created_at
FROM watermark_records
ORDER BY created_at DESC
LIMIT 10;
```

查看特定用户的所有记录：
```sql
SELECT * FROM watermark_records
WHERE user_id = '您的 user_id'
ORDER BY created_at DESC;
```

统计每个用户的水印数量：
```sql
SELECT 
    user_id,
    COUNT(*) as total_count
FROM watermark_records
WHERE is_deleted = 0
GROUP BY user_id;
```

## 🔍 验证保存是否成功

### 方法 1：查看后端日志

当您点击"开始加密"后，在后端服务终端应该看到：
```
临时文件保存到：...
水印图片保存到：...
返回给前端的文件名：..., 水印长度：...
水印记录已保存到数据库，ID: 123
```

✅ 如果看到"水印记录已保存到数据库"，说明保存成功

### 方法 2：直接查询数据库

使用 MySQL 客户端或命令行：
```bash
mysql -u root -p
use blindtest_db;
SELECT * FROM watermark_records ORDER BY created_at DESC LIMIT 5;
```

✅ 应该能看到刚才添加的记录

### 方法 3：访问个人中心

访问 `http://localhost:3000/profile`
- 刷新页面
- 查看"我的水印记录"表格

✅ 如果有数据显示，说明保存和读取都成功

### 方法 4：调用 API 测试

在浏览器地址栏输入：
```
http://localhost:5000/api/user/您的user_id/records
```

✅ 应该返回 JSON 格式的水印记录列表

## 🎯 完整测试用例

### 测试用例 1：基本保存功能

1. 登录账号
2. 上传 test.png 图片
3. 输入水印内容 "Test123"
4. 点击加密并下载
5. **验证**：
   - 后端日志显示保存成功
   - 数据库中有新记录
   - 个人中心页面显示该记录

### 测试用例 2：多次添加

1. 连续添加 3 个不同的水印
2. **验证**：
   - 数据库中有 3 条记录
   - 个人中心显示 3 条记录
   - 每条记录信息完整

### 测试用例 3：退出重进

1. 添加一个水印
2. 退出登录
3. 重新登录
4. **验证**：
   - 个人中心仍然显示之前的记录
   - 数据持久化成功

### 测试用例 4：文件下载

1. 在个人中心找到一条记录
2. 点击下载按钮
3. **验证**：
   - 文件成功下载
   - 文件名与原始文件名一致
   - 文件内容与加密后的一致

## ⚠️ 常见问题排查

### 问题 1：加密成功但个人中心没有显示

**可能原因**：
- user_id 不一致
- 前端缓存问题
- API 调用失败

**解决方法**：
```javascript
// 浏览器 Console 执行
console.log('当前用户:', JSON.parse(localStorage.getItem('blindtest_user')))
// 检查 user_id 是否正确

// 强制刷新页面
location.reload(true)
```

### 问题 2：数据库查询为空

**可能原因**：
- 保存逻辑未执行
- 数据库连接失败
- user_id 不匹配

**解决方法**：
1. 查看后端日志是否有错误
2. 检查数据库连接状态
3. 确认加密时传入了正确的 user_id

### 问题 3：下载文件失败（404）

**可能原因**：
- 文件路径不正确
- 临时文件被清理
- 权限问题

**解决方法**：
1. 检查 temp 目录是否存在
2. 查看文件路径是否有效
3. 重新添加水印测试

## 📝 代码实现位置

### 后端保存逻辑
**文件**：`api.py`  
**位置**：`/api/encrypt` 接口（约 203-219 行）

```python
# 保存到数据库
try:
    record_id = save_watermark_record(
        user_id=user_id,
        original_filename=original_filename,
        output_filename=output_filename,
        wm_content=wm_content,
        wm_length=wm_bit_length,
        wm_shape=wm_bit_shape,
        password_img=password_img,
        password_wm=password_wm,
        file_path=output_img_path
    )
    if record_id:
        print(f"水印记录已保存到数据库，ID: {record_id}")
        result['record_id'] = record_id
except Exception as e:
    print(f"保存水印记录失败：{e}")
```

### 前端展示逻辑
**文件**：`Profile.vue`  
**功能**：加载并展示用户记录

```javascript
// 加载用户记录
const loadUserRecords = async () => {
  try {
    const response = await fetch(`/api/user/${currentUser.value.user_id}/records`)
    const result = await response.json()

    if (result.success) {
      watermarkRecords.value = result.watermark_records || []
      extractRecords.value = result.extract_records || []
    } else {
      ElMessage.error('加载记录失败：' + result.error)
    }
  } catch (error) {
    console.error('加载记录失败:', error)
    ElMessage.error('网络错误，请稍后重试')
  }
}
```

## 🚀 下一步优化建议

1. **分页功能**
   - 当前限制 100 条记录
   - 可实现前后翻页

2. **批量操作**
   - 批量下载
   - 批量删除

3. **搜索过滤**
   - 按时间范围筛选
   - 按文件名搜索
   - 按水印内容搜索

4. **统计图表**
   - 水印数量趋势
   - 成功率统计
   - 使用频率分析

5. **记录管理**
   - 添加删除功能
   - 支持编辑水印信息
   - 导出记录为 CSV/Excel

## 💡 最佳实践

1. **及时下载重要文件**
   - 临时文件可能被清理
   - 建议下载后妥善保存

2. **合理设置密钥**
   - 使用安全的密码组合
   - 记录密钥信息便于后续提取

3. **定期备份数据库**
   - 防止数据丢失
   - 可使用 mysqldump 工具备份

4. **监控磁盘空间**
   - 临时文件会占用空间
   - 定期清理过期文件

---

**现在请按照上述步骤测试功能！**

每添加一张水印图片，它都会自动保存到数据库，并在个人中心展示。🎉
