<template>
  <div class="encrypt-container">
    <el-form :model="form" :rules="rules" ref="encryptForm" label-width="120px">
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
            <span>拖拽图片到此处或点击上传<br/>(支持PNG, JPG, JPEG格式)</span>
          </div>
          <div v-else class="image-preview">
            <img :src="form.imagePreview" alt="图片预览" />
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

      <!-- 去掉了水印模式选择 -->

      <el-form-item label="图片密钥" prop="passwordImg">
        <el-input-number v-model="form.passwordImg" :min="1" :max="1000000" />
      </el-form-item>

      <el-form-item label="水印密钥" prop="passwordWm">
        <el-input-number v-model="form.passwordWm" :min="1" :max="1000000" />
      </el-form-item>

      <el-form-item>
        <el-button 
          type="primary" 
          @click="submitEncrypt" 
          :loading="loading"
          :disabled="!form.image"
        >
          {{ loading ? '处理中...' : '嵌入水印' }}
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
        <p><strong>用户ID:</strong> {{ result.userId }}</p>
        <p><strong>水印长度:</strong> {{ result.wmLength }}</p>
        <p><strong>状态:</strong> {{ result.message }}</p>
        <el-button type="success" @click="downloadImage" style="margin-top: 10px;">下载含水印图片</el-button>
      </div>
      <div v-else>
        <p>{{ result.message }}</p>
      </div>
    </el-alert>

    <el-card v-if="result.userId" style="margin-top: 20px;">
      <template #header>
        <strong>重要信息</strong>
      </template>
      <p><strong>您的用户ID:</strong> {{ result.userId }}</p>
      <p><strong>水印长度:</strong> {{ result.wmLength }}</p>
      <p>请保存此ID和水印长度，解密时需要使用相同的密钥或提供此用户ID，指定水印长度可提高提取准确性</p>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import { Plus } from '@element-plus/icons-vue'

const encryptForm = ref(null)
const loading = ref(false)

const form = reactive({
  image: null,
  imagePreview: '',
  wmContent: '',
  // 去掉了wmMode
  passwordImg: 1,
  passwordWm: 1
})

const rules = {
  wmContent: [
    { required: true, message: '请输入水印内容', trigger: 'blur' }
  ]
}

const result = reactive({
  success: false,
  title: '',
  type: 'info',
  message: '',
  userId: '',
  outputFile: '',
  wmLength: '' // 保留水印长度结果
})

const handleImageChange = (file) => {
  form.image = file.raw
  form.imagePreview = URL.createObjectURL(file.raw)
}

const submitEncrypt = async () => {
  if (!form.image) {
    ElMessage.error('请先选择图片')
    return
  }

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
    // 固定为文本模式，不再发送 wm_mode 参数
    formData.append('password_img', form.passwordImg)
    formData.append('password_wm', form.passwordWm)
    // 添加 user_id 参数
    if (currentUserId) {
      formData.append('user_id', currentUserId)
    }

    // 使用相对路径，通过 Vite 代理转发到后端
    const response = await axios.post('/api/encrypt', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    console.log('API Response:', response.data); // 添加调试日志

    if (response.data.success) {
      result.success = true
      result.type = 'success'
      result.title = '水印嵌入成功'
      result.message = response.data.message
      result.userId = response.data.user_id
      result.outputFile = response.data.output_file  // 这里是关键，需要确认API返回的字段名
      result.wmLength = response.data.wm_length || response.data.wm_shape || '' // 获取返回的水印长度
      
      // 触发父组件更新userId
      emit('user-id-changed', response.data.user_id)
      
      ElMessage.success('水印嵌入成功！')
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
    ElMessage.error('网络请求失败')
    console.error('加密错误:', error)
  } finally {
    loading.value = false
  }
}

const downloadImage = () => {
  if (result.outputFile) {
    console.log('尝试下载文件:', result.outputFile); // 添加调试日志
    // 直接访问Flask API服务器上的下载端点
    window.open(`http://localhost:5000/api/download/${result.outputFile}`, '_blank');
  } else {
    ElMessage.error('没有可下载的文件');
  }
}

const resetForm = () => {
  if (encryptForm.value) {
    encryptForm.value.resetFields()
  }
  form.image = null
  form.imagePreview = ''
  form.wmContent = ''
  result.message = ''
  result.userId = ''
  result.outputFile = ''
  result.wmLength = ''
  result.success = false
}

// 定义emit事件
const emit = defineEmits(['user-id-changed'])
</script>

<style scoped>
.encrypt-container {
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