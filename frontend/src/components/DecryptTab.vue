<template>
  <div class="decrypt-container">
    <el-form :model="form" :rules="rules" ref="decryptForm" label-width="120px">
      <el-form-item label="选择图片" prop="image">
        <el-upload
          class="image-uploader"
          drag
          :auto-upload="false"
          :show-file-list="false"
          accept=".png,.jpg,.jpeg"
          :on-change="handleImageChange"
        >
          <div v-if="!form.image" class="upload-placeholder">
            <el-icon class="upload-icon"><Plus /></el-icon>
            <span>拖拽含水印图片到此处或点击上传<br/>(支持 PNG, JPG, JPEG 格式)</span>
          </div>
          <div v-else class="image-preview">
            <img :src="form.imagePreview" alt="图片预览" />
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
          @click="submitDecrypt" 
          :loading="loading"
          :disabled="!form.image"
        >
          {{ loading ? '处理中...' : '提取水印' }}
        </el-button>
        <el-button @click="resetForm">重置</el-button>
      </el-form-item>
    </el-form>

    <el-alert
      v-if="result.message"
      :title="result.title"
      :type="result.type"
      :closable="false"
      show-icon
    >
      <div v-if="result.success">
        <p><strong>提取的水印:</strong></p>
        <el-card>
          <p style="word-break: break-all; white-space: pre-wrap;">{{ result.extractedWm }}</p>
        </el-card>
        <p><strong>状态:</strong> {{ result.message }}</p>
      </div>
      <div v-else>
        <p>{{ result.message }}</p>
      </div>
    </el-alert>
  </div>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { Plus } from '@element-plus/icons-vue'

const props = defineProps({
  userId: {
    type: String,
    default: ''
  }
})

const decryptForm = ref(null)
const loading = ref(false)

const form = reactive({
  image: null,
  imagePreview: '',
  passwordImg: 1,
  passwordWm: 1,
  wmLength: ''
})

// 监听 props.userId 的变化，自动更新 userIdInput
watch(() => props.userId, (newVal) => {
  // 已移除 user_id 相关逻辑
})

const rules = {
  passwordImg: [
    { required: true, message: '请输入图片密钥', trigger: 'blur' }
  ],
  passwordWm: [
    { required: true, message: '请输入水印密钥', trigger: 'blur' }
  ]
}

const result = reactive({
  success: false,
  title: '',
  type: 'info',
  message: '',
  extractedWm: ''
})

const handleImageChange = (file) => {
  form.image = file.raw
  form.imagePreview = URL.createObjectURL(file.raw)
}

const submitDecrypt = async () => {
  if (!form.image) {
    ElMessage.error('请先选择图片')
    return
  }

  try {
    loading.value = true
    const formData = new FormData()
    formData.append('image', form.image)
    formData.append('password_img', form.passwordImg)
    formData.append('password_wm', form.passwordWm)
    // 如果提供了水印长度，也发送该参数
    if (form.wmLength && parseInt(form.wmLength) > 0) {
      formData.append('wm_length', parseInt(form.wmLength))
    }
    // 固定使用文本模式，不再发送 wm_mode 参数

    console.log('开始发送解密请求...')
    console.log('文件:', form.image.name)
    console.log('图片密钥:', form.passwordImg)
    console.log('水印密钥:', form.passwordWm)
    console.log('水印长度:', form.wmLength || '未指定')

    // 使用相对路径，通过 Vite 代理转发到后端
    const response = await axios.post('/api/decrypt', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    console.log('解密响应:', response.data)

    if (response.data.success) {
      result.success = true
      result.type = 'success'
      result.title = '水印提取成功'
      result.message = response.data.message
      result.extractedWm = response.data.extracted_wm
      
      ElMessage.success('水印提取成功！')
    } else {
      result.success = false
      result.type = 'error'
      result.title = '操作失败'
      result.message = response.data.error || '未知错误'
      ElMessage.error(response.data.error || '操作失败')
    }
  } catch (error) {
    result.success = false
    result.type = 'error'
    result.title = '请求失败'
    result.message = error.response?.data?.error || error.message
    ElMessage.error('网络请求失败：' + (error.message || '请检查后端服务是否运行'))
    console.error('解密错误详情:', error)
    console.error('错误响应:', error.response?.data)
    console.error('错误状态码:', error.response?.status)
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  if (decryptForm.value) {
    decryptForm.value.resetFields()
  }
  form.image = null
  form.imagePreview = ''
  form.passwordImg = 1
  form.passwordWm = 1
  form.wmLength = ''
  result.message = ''
  result.extractedWm = ''
  result.success = false
}
</script>

<style scoped>
.decrypt-container {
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
  font-size: 40px;
  color: #8c939d;
  margin-bottom: 10px;
}

.image-preview {
  width: 100%;
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.image-preview img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}
</style>