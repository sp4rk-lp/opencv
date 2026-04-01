<template>
  <div class="profile-page">
    <div class="profile-container">
      <!-- 返回按钮 -->
      <el-button @click="goBack" icon="ArrowLeft" size="small" class="back-button">
        返回首页
      </el-button>

      <!-- 用户信息卡片 -->
      <el-card class="user-info-card">
        <template #header>
          <div class="card-header">
            <el-avatar :size="50" icon="User" style="background: rgba(255, 255, 255, 0.3); flex-shrink: 0;" />
            <div class="user-details">
              <h2 v-if="currentUser && currentUser.username">{{ currentUser.username }}</h2>
              <p v-if="currentUser" class="user-id">用户 ID: {{ currentUser.user_id }}</p>
              <p v-if="currentUser" class="join-time">注册时间：{{ formatTime(currentUser.created_at) }}</p>
            </div>
          </div>
        </template>
      </el-card>

      <!-- 水印嵌入记录卡片 -->
      <el-card class="records-card">
        <template #header>
          <div class="section-header">
            <h3> 我的水印记录</h3>
            <el-tag type="success" effect="dark">
              共 {{ watermarkRecords.length }} 条
            </el-tag>
          </div>
        </template>

        <el-table :data="watermarkRecords" style="width: 100%" border>
          <el-table-column prop="original_filename" label="原始文件名" min-width="150" show-overflow-tooltip />
          <el-table-column label="水印图片" width="150" align="center">
            <template #default="scope">
              <div style="position: relative; z-index: 1;">
                <el-image 
                  :src="`${baseUrl}/api/user/${currentUser.user_id}/download/${scope.row.id}`"
                  :preview-src-list="[`${baseUrl}/api/user/${currentUser.user_id}/download/${scope.row.id}`]"
                  fit="cover"
                  style="width: 120px; height: 120px; border-radius: 8px; cursor: pointer; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);"
                  preview-teleported
                >
                  <template #placeholder>
                    <div style="display: flex; justify-content: center; align-items: center; width: 120px; height: 120px; background: #f5f7fa;">
                      <el-icon size="40"><picture /></el-icon>
                    </div>
                  </template>
                  <template #error>
                    <div style="display: flex; justify-content: center; align-items: center; width: 120px; height: 120px; background: #fef0f0;">
                      <el-icon size="40" color="#f56c6c"><picture-filled /></el-icon>
                    </div>
                  </template>
                </el-image>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="水印类型" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.wm_type === 'image' ? 'success' : 'primary'">
                {{ scope.row.wm_type === 'image' ? '图片水印' : '文本水印' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="水印内容" min-width="150">
            <template #default="scope">
              <div v-if="scope.row.wm_type === 'image'" style="position: relative; z-index: 1; display: flex; align-items: center; gap: 8px;">
                <!-- 图片水印：显示原始水印图片（图片 2） -->
                <el-image 
                  :src="`/api/user/${currentUser.user_id}/watermark-image/${scope.row.id}`"
                  :preview-src-list="[`/api/user/${currentUser.user_id}/watermark-image/${scope.row.id}`]"
                  fit="cover"
                  style="width: 60px; height: 60px; border-radius: 4px; cursor: pointer;"
                  preview-teleported
                >
                  <template #placeholder>
                    <div style="display: flex; justify-content: center; align-items: center; width: 60px; height: 60px; background: #f5f7fa;">
                      <el-icon><picture /></el-icon>
                    </div>
                  </template>
                  <template #error>
                    <div style="display: flex; justify-content: center; align-items: center; width: 60px; height: 60px; background: #f5f7fa;">
                      <el-icon><picture-filled /></el-icon>
                    </div>
                  </template>
                </el-image>
                <span style="color: #909399; font-size: 13px;">点击预览</span>
              </div>
              <!-- 文本水印：显示文本内容 -->
              <span v-else style="word-break: break-all;">{{ scope.row.wm_content }}</span>
            </template>
          </el-table-column>
          <el-table-column label="水印尺寸/长度" width="120">
            <template #default="scope">
              <div v-if="scope.row.wm_type === 'image' && scope.row.wm_shape" style="display: flex; align-items: center; gap: 4px;">
                <el-icon><monitor /></el-icon>
                <span>({{ scope.row.wm_shape }})</span>
              </div>
              <span v-else-if="scope.row.wm_length">
                {{ scope.row.wm_length }}
              </span>
              <span v-else>-</span>
            </template>
          </el-table-column>
          <el-table-column prop="password_img" label="图片密钥" width="100" />
          <el-table-column prop="password_wm" label="水印密钥" width="100" />
          <el-table-column prop="created_at" label="创建时间" width="160" />
          <el-table-column label="下载和删除" width="200" fixed="right">
            <template #default="scope">
              <div style="display: flex; gap: 8px;">
                <el-button 
                  type="primary" 
                  size="small" 
                  @click="downloadWatermark(scope.row)"
                  icon="Download"
                >
                  下载
                </el-button>
                <el-button 
                  type="danger" 
                  size="small" 
                  @click="deleteRecord(scope.row)"
                  icon="Delete"
                >
                  删除
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Picture, PictureFilled, Monitor, Download, Delete, User } from '@element-plus/icons-vue'

const router = useRouter()
const currentUser = ref(null)
const watermarkRecords = ref([])
const baseUrl = `${window.location.protocol}//${window.location.host}`

// 加载用户信息和记录
onMounted(async () => {
  const userStr = localStorage.getItem('blindtest_user')
  if (!userStr) {
    ElMessage.error('请先登录')
    router.push('/')
    return
  }

  try {
    currentUser.value = JSON.parse(userStr)
    await loadUserRecords()
  } catch (e) {
    console.error('解析用户信息失败:', e)
    ElMessage.error('用户信息无效')
    router.push('/')
  }
})

// 加载用户记录
const loadUserRecords = async () => {
  try {
    const response = await fetch(`/api/user/${currentUser.value.user_id}/records`)
    const result = await response.json()

    console.log('API 响应结果:', result)
    console.log('水印记录数量:', result.watermark_records?.length)

    if (result.success) {
      watermarkRecords.value = result.watermark_records || []
      console.log('数据已赋值:', watermarkRecords.value.length, '条')
    } else {
      ElMessage.error('加载记录失败：' + result.error)
    }
  } catch (error) {
    console.error('加载记录失败:', error)
    ElMessage.error('网络错误，请稍后重试')
  }
}

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return '-'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 下载水印文件
const downloadWatermark = (record) => {
  const url = `/api/user/${currentUser.value.user_id}/download/${record.id}`
  window.open(url, '_blank')
  ElMessage.success('开始下载')
}

// 删除记录
const deleteRecord = async (record) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除这条记录吗？删除后将无法恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    // 调用删除 API
    const response = await fetch(`/api/user/${currentUser.value.user_id}/delete/${record.id}`, {
      method: 'DELETE'
    })
    
    const result = await response.json()
    
    if (result.success) {
      ElMessage.success('删除成功')
      // 重新加载记录
      await loadUserRecords()
    } else {
      ElMessage.error('删除失败：' + result.error)
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('网络错误，请稍后重试')
    }
  }
}

// 返回首页
const goBack = () => {
  router.push('/home')
}
</script>

<style scoped>
.profile-page {
  width: 100%;
  margin: 0;
  padding: 20px;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.profile-container {
  max-width: 1400px;
  margin: 0 auto;
}

.back-button {
  margin-bottom: 20px;
}

.user-info-card {
  margin-bottom: 20px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 20px;
  background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%);
}

.user-details {
  flex: 1;
  min-width: 0;
}

.user-details h2 {
  margin: 0 0 8px 0;
  color: #ffffff;
  font-size: 24px;
  font-weight: 600;
}

.user-id {
  margin: 0 0 5px 0;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
  font-family: monospace;
}

.join-time {
  margin: 0;
  color: rgba(255, 255, 255, 0.7);
  font-size: 13px;
}

.records-card {
  margin-bottom: 20px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%);
}

.section-header h3 {
  margin: 0;
  color: #ffffff;
  font-size: 18px;
  font-weight: 600;
}

:deep(.el-table) {
  font-size: 14px;
  background: rgba(255, 255, 255, 0.9);
}

:deep(.el-table th) {
  background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%);
  color: #ffffff;
  font-weight: 600;
  border: none;
  padding: 12px 8px;
}

/* 强制设置所有表头背景为紫色渐变 */
:deep(.el-table thead tr th) {
  background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%) !important;
  color: #ffffff !important;
}

:deep(.el-table td) {
  padding: 12px 8px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  color: #303133;
}

:deep(.el-table tr:hover) {
  background: rgba(90, 103, 216, 0.05);
}

:deep(.el-tag) {
  font-weight: 500;
  padding: 4px 12px;
  border-radius: 6px;
}
</style>
