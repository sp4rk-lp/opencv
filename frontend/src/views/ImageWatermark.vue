<template>
  <AppLayout>
    <el-tabs v-model="activeTab" type="border-card">
      <!-- 图片水印嵌入 -->
      <el-tab-pane label="🖼️ 图片水印嵌入" name="embed">
        <el-form :model="embedForm" label-width="140px">
          <el-form-item label="原始图片" required>
            <el-upload
              class="image-uploader"
              drag
              :auto-upload="false"
              :show-file-list="false"
              accept=".png,.jpg,.jpeg"
              :on-change="handleEmbedImageChange"
            >
              <div v-if="!embedForm.image" class="upload-placeholder">
                <el-icon class="upload-icon"><Plus /></el-icon>
                <span>拖拽图片到此处或点击上传<br/>(支持 PNG, JPG, JPEG 格式)</span>
              </div>
              <div v-else class="image-preview">
                <img :src="embedForm.imagePreview" alt="图片预览" />
              </div>
            </el-upload>
          </el-form-item>

          <el-form-item label="水印图片" required>
            <el-upload
              class="image-uploader"
              drag
              :auto-upload="false"
              :show-file-list="false"
              accept=".png,.jpg,.jpeg"
              :on-change="handleEmbedWmChange"
            >
              <div v-if="!embedForm.wmImage" class="upload-placeholder">
                <el-icon class="upload-icon"><Picture /></el-icon>
                <span>拖拽水印图片到此处或点击上传</span>
              </div>
              <div v-else class="image-preview">
                <img :src="embedForm.wmImagePreview" alt="水印预览" />
              </div>
            </el-upload>
          </el-form-item>

          <el-form-item label="图片密钥" prop="passwordImg">
            <el-input-number v-model="embedForm.passwordImg" :min="1" :max="1000000" />
          </el-form-item>

          <el-form-item label="水印密钥" prop="passwordWm">
            <el-input-number v-model="embedForm.passwordWm" :min="1" :max="1000000" />
          </el-form-item>

          <el-form-item>
            <el-button 
              type="primary" 
              @click="submitEmbed" 
              :loading="embedLoading"
              :disabled="!embedForm.image || !embedForm.wmImage"
            >
              {{ embedLoading ? '处理中...' : '嵌入图片水印' }}
            </el-button>
            <el-button @click="resetEmbedForm">重置</el-button>
          </el-form-item>
        </el-form>

        <el-alert
          v-if="embedResult.message"
          :title="embedResult.title"
          :type="embedResult.type"
          :closable="false"
          show-icon
        >
          <div v-if="embedResult.success">
            <p><strong>状态:</strong> {{ embedResult.message }}</p>
            <div v-if="embedResult.outputFile" style="margin-top: 15px;">
              <el-image 
                :src="embedResult.outputUrl" 
                fit="contain"
                style="width: 100%; max-height: 400px; border-radius: 8px;"
              />
              <div style="margin-top: 15px; text-align: center;">
                <el-button type="success" @click="downloadResult(embedResult.outputFile)" icon="Download">
                  下载结果图片
                </el-button>
              </div>
            </div>
          </div>
          <div v-else>
            <p>{{ embedResult.message }}</p>
          </div>
        </el-alert>
      </el-tab-pane>

      <!-- 图片水印提取 -->
      <el-tab-pane label="🔍 图片水印提取" name="extract">
        <el-form :model="extractForm" label-width="140px">
          <el-form-item label="含水印图片" required>
            <el-upload
              class="image-uploader"
              drag
              :auto-upload="false"
              :show-file-list="false"
              accept=".png,.jpg,.jpeg"
              :on-change="handleExtractImageChange"
            >
              <div v-if="!extractForm.image" class="upload-placeholder">
                <el-icon class="upload-icon"><Plus /></el-icon>
                <span>拖拽含水印图片到此处或点击上传</span>
              </div>
              <div v-else class="image-preview">
                <img :src="extractForm.imagePreview" alt="图片预览" />
              </div>
            </el-upload>
          </el-form-item>

          <el-form-item label="水印宽度" required>
            <el-input-number v-model="extractForm.wmWidth" :min="1" :max="10000" placeholder="请输入水印图片宽度" />
          </el-form-item>

          <el-form-item label="水印高度" required>
            <el-input-number v-model="extractForm.wmHeight" :min="1" :max="10000" placeholder="请输入水印图片高度" />
          </el-form-item>

          <el-form-item label="图片密钥" prop="passwordImg">
            <el-input-number v-model="extractForm.passwordImg" :min="1" :max="1000000" />
          </el-form-item>

          <el-form-item label="水印密钥" prop="passwordWm">
            <el-input-number v-model="extractForm.passwordWm" :min="1" :max="1000000" />
          </el-form-item>

          <el-form-item>
            <el-button 
              type="primary" 
              @click="submitExtract" 
              :loading="extractLoading"
              :disabled="!extractForm.image || !extractForm.wmWidth || !extractForm.wmHeight"
            >
              {{ extractLoading ? '处理中...' : '提取图片水印' }}
            </el-button>
            <el-button @click="resetExtractForm">重置</el-button>
          </el-form-item>
        </el-form>

        <el-alert
          v-if="extractResult.message"
          :title="extractResult.title"
          :type="extractResult.type"
          :closable="false"
          show-icon
        >
          <div v-if="extractResult.success">
            <p><strong>状态:</strong> {{ extractResult.message }}</p>
            <div v-if="extractResult.extractedWm" style="margin-top: 15px;">
              <el-image 
                :src="extractResult.extractedWmUrl" 
                fit="contain"
                style="width: 100%; max-height: 400px; border-radius: 8px;"
              />
              <div style="margin-top: 15px; text-align: center;">
                <el-button type="success" @click="downloadResult(extractResult.extractedWm)" icon="Download">
                  下载提取的水印
                </el-button>
              </div>
            </div>
          </div>
          <div v-else>
            <p>{{ extractResult.message }}</p>
          </div>
        </el-alert>
      </el-tab-pane>
    </el-tabs>
  </AppLayout>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Picture, Download } from '@element-plus/icons-vue'
import axios from 'axios'
import AppLayout from '../components/AppLayout.vue'

const activeTab = ref('embed')

// 嵌入表单数据
const embedForm = reactive({
  image: null,
  imagePreview: '',
  wmImage: null,
  wmImagePreview: '',
  passwordImg: 1,
  passwordWm: 1
})

const embedLoading = ref(false)
const embedResult = reactive({
  success: false,
  title: '',
  type: 'info',
  message: '',
  outputFile: '',
  outputUrl: ''
})

// 提取表单数据
const extractForm = reactive({
  image: null,
  imagePreview: '',
  wmWidth: 64,
  wmHeight: 64,
  passwordImg: 1,
  passwordWm: 1
})

const extractLoading = ref(false)
const extractResult = reactive({
  success: false,
  title: '',
  type: 'info',
  message: '',
  extractedWm: '',
  extractedWmUrl: ''
})

// 处理嵌入图片选择
const handleEmbedImageChange = (file) => {
  embedForm.image = file.raw
  embedForm.imagePreview = URL.createObjectURL(file.raw)
}

// 处理嵌入水印图片选择
const handleEmbedWmChange = (file) => {
  embedForm.wmImage = file.raw
  embedForm.wmImagePreview = URL.createObjectURL(file.raw)
}

// 处理提取图片选择
const handleExtractImageChange = (file) => {
  extractForm.image = file.raw
  extractForm.imagePreview = URL.createObjectURL(file.raw)
}

// 提交嵌入请求
const submitEmbed = async () => {
  if (!embedForm.image || !embedForm.wmImage) {
    ElMessage.error('请上传原始图片和水印图片')
    return
  }

  try {
    embedLoading.value = true
    const formData = new FormData()
    formData.append('image', embedForm.image)
    formData.append('wm_image', embedForm.wmImage)
    formData.append('password_img', embedForm.passwordImg)
    formData.append('password_wm', embedForm.passwordWm)
    
    // 添加用户 ID（如果已登录）
    const userStr = localStorage.getItem('blindtest_user')
    if (userStr) {
      try {
        const user = JSON.parse(userStr)
        if (user && user.user_id) {
          formData.append('user_id', user.user_id)
        }
      } catch (e) {
        console.error('解析用户信息失败:', e)
      }
    }

    const response = await axios.post('/api/image_embed', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    if (response.data.success) {
      embedResult.success = true
      embedResult.type = 'success'
      embedResult.title = '图片水印嵌入成功'
      embedResult.message = response.data.message
      embedResult.outputFile = response.data.output_file
      embedResult.outputUrl = `/api/download/${response.data.output_file}`
      
      ElMessage.success('图片水印嵌入成功！')
    } else {
      embedResult.success = false
      embedResult.type = 'error'
      embedResult.title = '操作失败'
      embedResult.message = response.data.error || '未知错误'
      ElMessage.error(response.data.error || '操作失败')
    }
  } catch (error) {
    embedResult.success = false
    embedResult.type = 'error'
    embedResult.title = '请求失败'
    embedResult.message = error.response?.data?.error || error.message
    ElMessage.error('网络请求失败：' + (error.message || '请检查后端服务是否运行'))
    console.error('嵌入错误详情:', error)
  } finally {
    embedLoading.value = false
  }
}

// 提交提取请求
const submitExtract = async () => {
  if (!extractForm.image) {
    ElMessage.error('请上传含水印的图片')
    return
  }

  if (!extractForm.wmWidth || !extractForm.wmHeight) {
    ElMessage.error('请输入水印图片的尺寸')
    return
  }

  try {
    extractLoading.value = true
    const formData = new FormData()
    formData.append('image', extractForm.image)
    formData.append('wm_width', extractForm.wmWidth)
    formData.append('wm_height', extractForm.wmHeight)
    formData.append('password_img', extractForm.passwordImg)
    formData.append('password_wm', extractForm.passwordWm)

    const response = await axios.post('/api/image_extract', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    if (response.data.success) {
      extractResult.success = true
      extractResult.type = 'success'
      extractResult.title = '图片水印提取成功'
      extractResult.message = response.data.message
      extractResult.extractedWm = response.data.extracted_wm
      extractResult.extractedWmUrl = `/api/download/${response.data.extracted_wm}`
      
      ElMessage.success('图片水印提取成功！')
    } else {
      extractResult.success = false
      extractResult.type = 'error'
      extractResult.title = '操作失败'
      extractResult.message = response.data.error || '未知错误'
      ElMessage.error(response.data.error || '操作失败')
    }
  } catch (error) {
    extractResult.success = false
    extractResult.type = 'error'
    extractResult.title = '请求失败'
    extractResult.message = error.response?.data?.error || error.message
    ElMessage.error('网络请求失败：' + (error.message || '请检查后端服务是否运行'))
    console.error('提取错误详情:', error)
  } finally {
    extractLoading.value = false
  }
}

// 重置嵌入表单
const resetEmbedForm = () => {
  embedForm.image = null
  embedForm.imagePreview = ''
  embedForm.wmImage = null
  embedForm.wmImagePreview = ''
  embedForm.passwordImg = 1
  embedForm.passwordWm = 1
  embedResult.message = ''
  embedResult.success = false
  embedResult.outputFile = ''
  embedResult.outputUrl = ''
}

// 重置提取表单
const resetExtractForm = () => {
  extractForm.image = null
  extractForm.imagePreview = ''
  extractForm.wmWidth = 64
  extractForm.wmHeight = 64
  extractForm.passwordImg = 1
  extractForm.passwordWm = 1
  extractResult.message = ''
  extractResult.success = false
  extractResult.extractedWm = ''
  extractResult.extractedWmUrl = ''
}

// 下载结果文件
const downloadResult = (filename) => {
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

.image-preview {
  width: 100%;
  max-height: 300px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.image-preview img {
  max-width: 100%;
  max-height: 300px;
  object-fit: contain;
  border-radius: 6px;
}

:deep(.el-tabs) {
  max-width: 100%;
  margin: 0;
  border-radius: 16px;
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
  border-radius: 16px 16px 0 0;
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
