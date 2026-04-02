<template>
  <div class="batch-decrypt-container">
    <el-form :model="form" label-width="140px">
      <el-form-item label="选择多张图片" required>
        <el-upload
          class="image-uploader"
          drag
          :auto-upload="false"
          :file-list="imageList"
          :on-change="handleImageChange"
          :on-remove="handleRemoveImage"
          multiple
          accept=".png,.jpg,.jpeg"
        >
          <div v-if="imageList.length === 0" class="upload-placeholder">
            <el-icon class="upload-icon"><Plus /></el-icon>
            <span>拖拽含水印图片到此处或点击上传<br/>(支持 PNG, JPG, JPEG 格式，可多选)</span>
          </div>
        </el-upload>
      </el-form-item>

      <el-form-item label="图片密钥" prop="passwordImg">
        <el-input-number v-model="form.passwordImg" :min="1" :max="1000000" />
        <el-text type="info" style="margin-top: 5px; display: block;">
          请输入加密时使用的图片密钥
        </el-text>
      </el-form-item>
      
      <el-form-item label="水印密钥" prop="passwordWm">
        <el-input-number v-model="form.passwordWm" :min="1" :max="1000000" />
        <el-text type="info" style="margin-top: 5px; display: block;">
          请输入加密时使用的水印密钥
        </el-text>
      </el-form-item>
      
      <el-form-item label="水印长度" prop="wmLength">
        <el-input-number v-model="form.wmLength" :min="1" :max="10000" placeholder="请输入水印长度" />
        <el-text type="info" style="margin-top: 5px; display: block;">
          提示：输入水印长度可提高提取准确性
        </el-text>
      </el-form-item>

      <el-form-item>
        <el-button 
          type="primary" 
          @click="submitBatchDecrypt" 
          :loading="batchLoading"
          :disabled="imageList.length === 0"
        >
          {{ batchLoading ? '批量处理中...' : `批量提取水印 (${imageList.length} 张图片)` }}
        </el-button>
        <el-button @click="resetForm">重置</el-button>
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
            <span class="filename">{{ result.filename }}</span>
            <div v-if="result.success" class="result-actions">
              <el-popover
                placement="top"
                :width="300"
                trigger="click"
              >
                <template #reference>
                  <el-button type="info" size="small">查看水印</el-button>
                </template>
                <div class="watermark-content">
                  <p><strong>提取的水印:</strong></p>
                  <p style="word-break: break-all; white-space: pre-wrap;">{{ result.extractedWm }}</p>
                </div>
              </el-popover>
            </div>
            <span v-else class="error-message">{{ result.message }}</span>
          </div>
        </div>
      </el-alert>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import axios from 'axios'

const props = defineProps({
  userId: {
    type: String,
    default: ''
  }
})

const batchLoading = ref(false)

// 表单数据
const form = reactive({
  passwordImg: 1,
  passwordWm: 1,
  wmLength: ''
})

// 图片列表
const imageList = reactive([])
const images = reactive([])

// 批量处理进度
const batchProgress = reactive({
  current: 0,
  total: 0
})

// 批量处理结果
const batchResults = reactive([])

// 处理图片选择
const handleImageChange = (file, fileList) => {
  // 清空之前的结果
  batchResults.length = 0
  batchProgress.current = 0
  batchProgress.total = 0
  
  // 更新文件列表
  while (imageList.length > 0) {
    imageList.pop()
  }
  while (images.length > 0) {
    images.pop()
  }
  
  fileList.forEach(f => {
    imageList.push(f)
    images.push(f.raw)
  })
}

// 移除图片
const handleRemoveImage = (file, fileList) => {
  // 清空之前的结果
  batchResults.length = 0
  batchProgress.current = 0
  batchProgress.total = 0
  
  // 更新文件列表
  while (imageList.length > 0) {
    imageList.pop()
  }
  while (images.length > 0) {
    images.pop()
  }
  
  fileList.forEach(f => {
    imageList.push(f)
    images.push(f.raw)
  })
}

// 提交批量解密请求
const submitBatchDecrypt = async () => {
  if (images.length === 0) {
    ElMessage.error('请选择至少一张图片')
    return
  }

  try {
    batchLoading.value = true
    batchResults.length = 0 // 清空之前的结果
    batchProgress.current = 0
    batchProgress.total = images.length

    // 逐个处理图片
    for (let i = 0; i < images.length; i++) {
      const image = images[i]
      const formData = new FormData()
      
      formData.append('image', image)
      formData.append('password_img', form.passwordImg)
      formData.append('password_wm', form.passwordWm)
      
      // 如果提供了水印长度，也发送该参数
      if (form.wmLength && parseInt(form.wmLength) > 0) {
        formData.append('wm_length', parseInt(form.wmLength))
      }

      try {
        const response = await axios.post('/api/decrypt', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })

        if (response.data.success) {
          batchResults.push({
            success: true,
            filename: image.name,
            extractedWm: response.data.extracted_wm,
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
    ElMessage.success(`批量处理完成，成功 ${successCount} / ${images.length} 张`)
  } catch (error) {
    ElMessage.error('批量处理发生错误：' + error.message)
  } finally {
    batchLoading.value = false
  }
}

// 重置表单
const resetForm = () => {
  // 清空图片列表
  while (imageList.length > 0) {
    imageList.pop()
  }
  while (images.length > 0) {
    images.pop()
  }
  
  // 重置表单
  form.passwordImg = 1
  form.passwordWm = 1
  form.wmLength = ''
  
  // 清空结果
  batchResults.length = 0
  batchProgress.current = 0
  batchProgress.total = 0
}
</script>

<style scoped>
.batch-decrypt-container {
  max-width: 800px;
  margin: 0 auto;
}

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
  padding: 10px 0;
  border-bottom: 1px solid #eee;
  gap: 10px;
}

.result-item:last-child {
  border-bottom: none;
}

.filename {
  flex: 1;
  font-size: 14px;
}

.result-actions {
  display: flex;
  gap: 5px;
}

.error-message {
  color: #f56c6c;
  font-size: 12px;
  margin-left: 10px;
}

.watermark-content {
  max-height: 200px;
  overflow-y: auto;
}
</style>
