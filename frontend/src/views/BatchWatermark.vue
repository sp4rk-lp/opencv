<template>
  <AppLayout>
    <el-tabs v-model="activeTab" type="border-card">
      <el-tab-pane label="📦 批量添加水印" name="batch-embed">
        <el-form :model="batchForm" label-width="140px">
          <el-form-item label="选择多张图片" required>
            <el-upload
              class="image-uploader"
              drag
              :auto-upload="false"
              :file-list="batchForm.imageList"
              :on-change="handleBatchImageChange"
              :on-remove="handleRemoveImage"
              multiple
              accept=".png,.jpg,.jpeg"
            >
              <div v-if="batchForm.imageList.length === 0" class="upload-placeholder">
                <el-icon class="upload-icon"><Plus /></el-icon>
                <span>拖拽图片到此处或点击上传<br/>(支持 PNG, JPG, JPEG 格式，可多选)</span>
              </div>
            </el-upload>
          </el-form-item>

          <el-form-item label="水印内容" prop="wmContent">
            <el-input
              v-model="form.wmContent"
              type="textarea"
              :rows="4"
              placeholder="请输入要嵌入的文本水印"
            />
          </el-form-item>

          <el-form-item label="图片密钥" prop="passwordImg">
            <el-input-number v-model="form.passwordImg" :min="1" :max="1000000" />
          </el-form-item>

          <el-form-item label="水印密钥" prop="passwordWm">
            <el-input-number v-model="form.passwordWm" :min="1" :max="1000000" />
          </el-form-item>

          <el-form-item>
            <el-button 
              type="primary" 
              @click="submitBatchEmbed" 
              :loading="batchLoading"
              :disabled="batchForm.imageList.length === 0 || !form.wmContent"
            >
              {{ batchLoading ? '批量处理中...' : `批量嵌入水印 (${batchForm.imageList.length} 张图片)` }}
            </el-button>
            <el-button @click="resetBatchForm">重置</el-button>
          </el-form-item>
        </el-form>

        <!-- 批量处理进度 -->
        <div v-if="batchProgress.total > 0" style="margin-top: 20px;">
          <el-alert
            title="批量处理进度"
            type="info"
            :closable="false"
            show-icon
          >
            <el-progress 
              :percentage="Math.round((batchProgress.current / batchProgress.total) * 100)" 
              :status="batchProgress.current === batchProgress.total ? 'success' : undefined"
            />
            <p style="margin-top: 10px;">
              正在处理第 {{ batchProgress.current }} / {{ batchProgress.total }} 张图片
            </p>
          </el-alert>
        </div>

        <!-- 批量处理结果 -->
        <div v-if="batchResults.length > 0" style="margin-top: 20px;">
          <el-alert
            :title="`批量处理完成 - 成功 ${batchResults.filter(r => r.success).length} / ${batchResults.length}`"
            :type="batchResults.every(r => r.success) ? 'success' : 'warning'"
            :closable="false"
            show-icon
          >
            <div class="batch-results">
              <div v-for="(result, index) in batchResults" :key="index" class="result-item">
                <el-tag :type="result.success ? 'success' : 'danger'" size="small">
                  {{ result.success ? '✓' : '✗' }}
                </el-tag>
                <span>{{ result.filename }}</span>
                <span v-if="result.success" style="margin-left: 10px;">
                  <el-button type="success" size="small" @click="downloadBatchResult(result.outputFile)">
                    下载
                  </el-button>
                </span>
                <span v-else style="margin-left: 10px; color: #f56c6c; font-size: 12px;">
                  {{ result.message }}
                </span>
              </div>
            </div>
          </el-alert>
        </div>
      </el-tab-pane>

      <el-tab-pane label="🔍 图片解密" name="decrypt">
        <batch-decrypt-tab :user-id="userId" />
      </el-tab-pane>
    </el-tabs>
  </AppLayout>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import axios from 'axios'
import AppLayout from '../components/AppLayout.vue'
import BatchDecryptTab from '../components/BatchDecryptTab.vue'

const activeTab = ref('batch-embed')
const userId = ref('')
const batchLoading = ref(false)

// 单张加密表单数据（复用 EncryptTab 的逻辑）
const form = reactive({
  wmContent: '',
  passwordImg: 1,
  passwordWm: 1
})

// 批量处理表单数据
const batchForm = reactive({
  imageList: [],
  images: []
})

// 批量处理进度
const batchProgress = reactive({
  current: 0,
  total: 0
})

// 批量处理结果
const batchResults = reactive([])

// 处理批量图片选择
const handleBatchImageChange = (file, fileList) => {
  batchForm.imageList = fileList
  batchForm.images = fileList.map(f => f.raw)
}

// 移除图片
const handleRemoveImage = (file, fileList) => {
  batchForm.imageList = fileList
  batchForm.images = fileList.map(f => f.raw)
}

// 提交批量嵌入请求
const submitBatchEmbed = async () => {
  if (batchForm.images.length === 0) {
    ElMessage.error('请选择至少一张图片')
    return
  }

  if (!form.wmContent) {
    ElMessage.error('请输入水印内容')
    return
  }

  try {
    batchLoading.value = true
    batchResults.length = 0 // 清空之前的结果
    batchProgress.current = 0
    batchProgress.total = batchForm.images.length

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

    // 逐个处理图片
    for (let i = 0; i < batchForm.images.length; i++) {
      const image = batchForm.images[i]
      const formData = new FormData()
      
      formData.append('image', image)
      formData.append('wm_content', form.wmContent)
      formData.append('password_img', form.passwordImg)
      formData.append('password_wm', form.passwordWm)
      
      if (currentUserId) {
        formData.append('user_id', currentUserId)
      }

      try {
        const response = await axios.post('/api/encrypt', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })

        if (response.data.success) {
          batchResults.push({
            success: true,
            filename: image.name,
            outputFile: response.data.output_file,
            message: response.data.message
          })
          ElMessage.success(`${image.name} 处理成功`)
        } else {
          batchResults.push({
            success: false,
            filename: image.name,
            message: response.data.error || '处理失败'
          })
          ElMessage.error(`${image.name} 处理失败`)
        }
      } catch (error) {
        batchResults.push({
          success: false,
          filename: image.name,
          message: error.response?.data?.error || error.message
        })
        ElMessage.error(`${image.name} 网络请求失败`)
      }

      batchProgress.current = i + 1
    }

    const successCount = batchResults.filter(r => r.success).length
    ElMessage.success(`批量处理完成，成功 ${successCount} / ${batchForm.images.length} 张`)
  } catch (error) {
    ElMessage.error('批量处理发生错误：' + error.message)
  } finally {
    batchLoading.value = false
  }
}

// 重置表单
const resetBatchForm = () => {
  batchForm.imageList = []
  batchForm.images = []
  form.wmContent = ''
  form.passwordImg = 1
  form.passwordWm = 1
  batchResults.length = 0
  batchProgress.current = 0
  batchProgress.total = 0
}

// 下载批量结果
const downloadBatchResult = (filename) => {
  const url = `/api/download/${filename}`
  window.open(url, '_blank')
  ElMessage.success('开始下载')
}
</script>

<style scoped>
.image-uploader {
  width: 100%;
}

.image-uploader :deep(.el-upload) {
  width: 100%;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  border: 2px dashed #d9d9d9;
  border-radius: 6px;
  cursor: pointer;
  transition: border-color 0.3s;
}

.upload-placeholder:hover {
  border-color: #409eff;
}

.upload-icon {
  font-size: 48px;
  color: #8c939d;
  margin-bottom: 16px;
}

.batch-results {
  margin-top: 15px;
  max-height: 400px;
  overflow-y: auto;
}

.result-item {
  display: flex;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #eee;
}

.result-item:last-child {
  border-bottom: none;
}

:deep(.el-tabs) {
  max-width: 100%;
  margin: 0;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
}

:deep(.el-tabs__header) {
  margin-bottom: 20px;
  background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%);
  padding: 15px 20px;
  border-bottom: none;
}

:deep(.el-tabs__item) {
  font-size: 16px;
  padding: 0 20px;
  color: rgba(255, 255, 255, 0.9);
  transition: all 0.3s;
  border-radius: 6px;
  margin-right: 10px;
}

:deep(.el-tabs__item.is-active) {
  color: #ffffff;
  background-color: rgba(255, 255, 255, 0.2);
}

:deep(.el-tabs__item:hover) {
  color: #ffffff;
}

:deep(.el-tabs__content) {
  padding: 20px;
  color: #303133;
}
</style>
