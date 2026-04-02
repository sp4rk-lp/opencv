<template>
  <AppLayout>
    <el-tabs v-model="activeTab" type="border-card">
      <el-tab-pane label="🛡️ 抗攻击测试" name="attack-test">
        <el-form :model="attackForm" label-width="140px">
          <!-- 选择水印图片 -->
          <el-form-item label="选择水印图片" required>
            <el-select
              v-model="selectedRecordId"
              placeholder="从个人信息中选择已保存的水印图片"
              filterable
              style="width: 100%;"
              @change="handleRecordSelect"
            >
              <el-option
                v-for="record in watermarkRecords"
                :key="record.id"
                :value="record.id"
              >
                <div style="display: flex; align-items: center; gap: 12px;">
                  <!-- 所有记录都显示含水印的图片 -->
                  <el-image 
                    :src="`/api/user/${currentUser.user_id}/download/${record.id}`"
                    fit="cover"
                    style="width: 50px; height: 50px; border-radius: 4px; flex-shrink: 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1);"
                  />
                  <div style="flex: 1; min-width: 0;">
                    <div style="font-weight: 500; color: #303133; font-size: 14px;">{{ record.original_filename }}</div>
                    <div style="font-size: 12px; color: #909399; margin-top: 2px;">
                      {{ record.wm_type === 'image' ? '图片水印' : '文本水印' }}
                      <span v-if="record.wm_type === 'image' && record.wm_shape"> · 尺寸：{{ record.wm_shape }}</span>
                      <span v-if="record.wm_length"> · 长度：{{ record.wm_length }}</span>
                    </div>
                  </div>
                </div>
              </el-option>
            </el-select>
            <el-text type="info" style="margin-top: 5px; display: block;">
              请选择您在个人信息中保存的水印记录
            </el-text>
          </el-form-item>

          <!-- 预览选中的图片 -->
          <div class="image-preview-wrapper" v-if="selectedImageUrl">
            <div class="preview-content">
              <img 
                :src="selectedImageUrl"
                alt="预览图片"
                class="preview-image"
              />
            </div>
          </div>

          <!-- 攻击类型选择 -->
          <el-form-item label="攻击类型" required>
            <el-select
              v-model="attackForm.attackType"
              placeholder="请选择攻击类型"
              style="width: 100%;"
            >
              <el-option label="JPEG 压缩" value="jpeg_compression" />
              <el-option label="高斯噪声" value="gaussian_noise" />
              <el-option label="椒盐噪声" value="salt_pepper_noise" />
              <el-option label="中值滤波" value="median_filter" />
              <el-option label="高斯滤波" value="gaussian_filter" />
              <el-option label="缩放攻击" value="resize_attack" />
              <el-option label="裁剪攻击" value="crop_attack" />
              <el-option label="亮度调整" value="brightness_adjustment" />
              <el-option label="对比度调整" value="contrast_adjustment" />
              <el-option label="多攻击组合" value="combined_attacks" />
            </el-select>
          </el-form-item>

          <!-- 攻击强度参数 -->
          <el-form-item label="攻击强度" v-if="showIntensity">
            <el-slider v-model="attackForm.intensity" :min="0" :max="100" :step="1" show-input />
          </el-form-item>

          <!-- JPEG 质量参数 -->
          <el-form-item label="JPEG 质量" v-if="showJpegQuality">
            <el-slider v-model="attackForm.jpegQuality" :min="1" :max="100" :step="1" show-input />
          </el-form-item>

          <!-- 噪声参数 -->
          <el-form-item label="噪声密度" v-if="showNoiseDensity">
            <el-input-number v-model="attackForm.noiseDensity" :min="0.01" :max="0.5" :step="0.01" :precision="2" />
          </el-form-item>

          <!-- 滤波核大小 -->
          <el-form-item label="滤波核大小" v-if="showKernelSize">
            <el-input-number v-model="attackForm.kernelSize" :min="3" :max="15" :step="2" />
          </el-form-item>

          <!-- 缩放比例 -->
          <el-form-item label="缩放比例%" v-if="showResizeScale">
            <el-input-number v-model="attackForm.resizeScale" :min="10" :max="200" :step="5" />
          </el-form-item>

          <!-- 裁剪区域 -->
          <el-form-item label="裁剪区域%" v-if="showCropArea">
            <div style="display: flex; gap: 10px; align-items: center; flex-wrap: wrap;">
              <el-tooltip content="遮挡块数量：0-25% 为 0 个，26-50% 为 1 个，51-75% 为 2 个，76-100% 为 3 个" placement="top">
                <el-input-number 
                  v-model="attackForm.cropX" 
                  :min="0" 
                  :max="100" 
                  :step="5" 
                  placeholder="块数控制"
                  controls-position="right"
                  style="width: 110px;"
                />
              </el-tooltip>
              <el-tooltip content="遮挡块宽度：60-300 像素（0%=60px, 100%=300px）" placement="top">
                <el-input-number 
                  v-model="attackForm.cropWidth" 
                  :min="0" 
                  :max="100" 
                  :step="5" 
                  placeholder="宽度"
                  controls-position="right"
                  style="width: 90px;"
                />
              </el-tooltip>
              <el-tooltip content="遮挡块高度：60-300 像素（0%=60px, 100%=300px）" placement="top">
                <el-input-number 
                  v-model="attackForm.cropHeight" 
                  :min="0" 
                  :max="100" 
                  :step="5" 
                  placeholder="高度"
                  controls-position="right"
                  style="width: 90px;"
                />
              </el-tooltip>
            </div>
            <div style="margin-top: 5px; font-size: 12px; color: #909399;">
              <el-tag type="warning" size="small">随机选择 0-3 个矩形区域填充为白色</el-tag>
              <span style="margin-left: 10px;">尺寸范围：60×60 到 300×300 像素</span>
            </div>
          </el-form-item>

          <!-- 亮度和对比度 -->
          <el-form-item label="亮度因子" v-if="showBrightness">
            <el-slider v-model="attackForm.brightness" :min="-100" :max="100" :step="5" show-input />
          </el-form-item>

          <el-form-item label="对比度因子" v-if="showContrast">
            <el-slider v-model="attackForm.contrast" :min="-100" :max="100" :step="5" show-input />
          </el-form-item>

          <!-- 提交按钮 -->
          <el-form-item>
            <el-button 
              type="primary" 
              @click="submitAttackTest" 
              :loading="attackLoading"
              :disabled="!selectedRecordId || !attackForm.attackType"
            >
              {{ attackLoading ? '测试中...' : '开始抗攻击测试' }}
            </el-button>
            <el-button @click="resetAttackForm">重置</el-button>
          </el-form-item>
        </el-form>

        <!-- 测试结果展示 -->
        <el-alert
          v-if="attackResult.message"
          :title="attackResult.title"
          :type="attackResult.type"
          :closable="false"
          show-icon
          style="margin-top: 20px;"
        >
          <div v-if="attackResult.success">
            <p><strong>状态:</strong> {{ attackResult.message }}</p>
            
            <!-- 攻击后的图片 -->
            <div v-if="attackResult.attackedImage" style="margin-top: 15px;">
              <h4>攻击后的图片：</h4>
              <el-image 
                :src="attackResult.attackedImageUrl"
                fit="contain"
                :preview-src-list="[attackResult.attackedImageUrl]"
                class="attacked-image-preview"
              />
              <div style="margin-top: 10px; text-align: center;">
                <el-button type="primary" size="small" @click="downloadAttackedImage(attackResult.attackedImage)" icon="Download">
                  下载攻击后图片
                </el-button>
              </div>
            </div>

            <!-- 提取的水印 -->
            <div v-if="attackResult.extractedWm" style="margin-top: 15px;">
              <h4>提取的水印：</h4>
              <el-card>
                <p style="word-break: break-all; white-space: pre-wrap;">{{ attackResult.extractedWm }}</p>
              </el-card>
            </div>

            <!-- NC 值（相似度） -->
            <div v-if="attackResult.ncValue !== undefined" style="margin-top: 15px;">
              <el-progress 
                :percentage="Math.round(attackResult.ncValue * 100)" 
                :format="(val) => `相似度 NC: ${(attackResult.ncValue * 100).toFixed(2)}%`"
                :status="attackResult.ncValue > 0.8 ? 'success' : 'exception'"
              />
              <p style="margin-top: 10px; font-size: 13px; color: #909399;">
                NC 值越接近 1，说明水印提取效果越好
              </p>
            </div>
          </div>
          <div v-else>
            <p>{{ attackResult.message }}</p>
          </div>
        </el-alert>
      </el-tab-pane>
    </el-tabs>
  </AppLayout>
</template>

<script setup>
import { reactive, ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Document } from '@element-plus/icons-vue'
import axios from 'axios'
import AppLayout from '../components/AppLayout.vue'

const activeTab = ref('attack-test')
const attackLoading = ref(false)
const currentUser = ref(null)

// 用户的水印记录
const watermarkRecords = ref([])
const selectedRecordId = ref('')
const selectedImageUrl = ref('')

// 攻击表单数据
const attackForm = reactive({
  attackType: '',
  intensity: 50,
  jpegQuality: 75,
  noiseDensity: 0.05,
  kernelSize: 3,
  resizeScale: 50,
  cropX: 50,      // 遮挡块数量控制：0-25% 为 0 个，26-50% 为 1 个，51-75% 为 2 个，76-100% 为 3 个
  cropWidth: 50,  // 遮挡块宽度：0%=60px, 100%=300px
  cropHeight: 50, // 遮挡块高度：0%=60px, 100%=300px
  brightness: 0,
  contrast: 0
})

// 测试结果
const attackResult = reactive({
  success: false,
  title: '',
  type: 'info',
  message: '',
  attackedImage: '',
  attackedImageUrl: '',
  extractedWm: '',
  ncValue: undefined
})

// 动态显示表单项
const showIntensity = computed(() => {
  return ['jpeg_compression', 'gaussian_noise', 'salt_pepper_noise', 'combined_attacks'].includes(attackForm.attackType)
})

const showJpegQuality = computed(() => {
  return attackForm.attackType === 'jpeg_compression'
})

const showNoiseDensity = computed(() => {
  return ['gaussian_noise', 'salt_pepper_noise'].includes(attackForm.attackType)
})

const showKernelSize = computed(() => {
  return ['median_filter', 'gaussian_filter'].includes(attackForm.attackType)
})

const showResizeScale = computed(() => {
  return attackForm.attackType === 'resize_attack'
})

const showCropArea = computed(() => {
  return attackForm.attackType === 'crop_attack'
})

const showBrightness = computed(() => {
  return attackForm.attackType === 'brightness_adjustment'
})

const showContrast = computed(() => {
  return attackForm.attackType === 'contrast_adjustment'
})

// 加载用户信息和水印记录
const loadUserRecords = async () => {
  const userStr = localStorage.getItem('blindtest_user')
  if (!userStr) {
    ElMessage.error('请先登录')
    return
  }

  try {
    currentUser.value = JSON.parse(userStr)
    
    // 获取用户的水印记录
    const response = await fetch(`/api/user/${currentUser.value.user_id}/records`)
    const result = await response.json()

    if (result.success) {
      watermarkRecords.value = result.watermark_records || []
    }
  } catch (error) {
    console.error('加载记录失败:', error)
  }
}

// 处理记录选择
const handleRecordSelect = (recordId) => {
  const record = watermarkRecords.value.find(r => r.id === recordId)
  if (record) {
    // 构造预览图片 URL
    selectedImageUrl.value = `/api/user/${currentUser.value.user_id}/download/${recordId}`
  }
}

// 提交攻击测试
const submitAttackTest = async () => {
  if (!selectedRecordId.value) {
    ElMessage.error('请选择水印图片')
    return
  }

  if (!attackForm.attackType) {
    ElMessage.error('请选择攻击类型')
    return
  }

  try {
    attackLoading.value = true
    
    // 准备表单数据
    const formData = new FormData()
    formData.append('record_id', selectedRecordId.value)
    formData.append('attack_type', attackForm.attackType)
    
    // 添加攻击参数
    if (showIntensity.value) formData.append('intensity', attackForm.intensity)
    if (showJpegQuality.value) formData.append('jpegQuality', attackForm.jpegQuality)
    if (showNoiseDensity.value) formData.append('noiseDensity', attackForm.noiseDensity)
    if (showKernelSize.value) formData.append('kernelSize', attackForm.kernelSize)
    if (showResizeScale.value) formData.append('resizeScale', attackForm.resizeScale)
    if (showCropArea.value) {
      formData.append('cropX', attackForm.cropX)
      formData.append('cropWidth', attackForm.cropWidth)
      formData.append('cropHeight', attackForm.cropHeight)
    }
    if (showBrightness.value) formData.append('brightness', attackForm.brightness)
    if (showContrast.value) formData.append('contrast', attackForm.contrast)
    
    // 调用后端接口
    const response = await axios.post('/api/attack_test', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    if (response.data.success) {
      // 处理响应结果
      attackResult.success = true
      attackResult.type = response.data.is_success ? 'success' : 'warning'
      attackResult.title = response.data.is_success ? '抗攻击测试成功' : '抗攻击测试失败'
      attackResult.message = response.data.message
      attackResult.attackedImage = response.data.attacked_image
      // 攻击后的图片是临时文件，直接使用 download 接口
      attackResult.attackedImageUrl = `/api/download/${response.data.attacked_image}`
      attackResult.extractedWm = response.data.extracted_wm
      attackResult.originalWm = response.data.original_wm
      attackResult.ncValue = response.data.nc_value
      
      ElMessage.success(response.data.message)
    } else {
      ElMessage.error(response.data.error || '测试失败')
    }
    
  } catch (error) {
    console.error('抗攻击测试失败:', error)
    ElMessage.error(error.response?.data?.error || '测试失败，请重试')
    attackResult.success = false
    attackResult.type = 'error'
    attackResult.title = '测试失败'
    attackResult.message = error.response?.data?.error || '测试失败，请重试'
  } finally {
    attackLoading.value = false
  }
}

// 重置表单
const resetAttackForm = () => {
  selectedRecordId.value = ''
  selectedImageUrl.value = ''
  attackForm.attackType = ''
  attackForm.intensity = 50
  attackForm.jpegQuality = 75
  attackForm.noiseDensity = 0.05
  attackForm.kernelSize = 3
  attackForm.resizeScale = 50
  attackForm.cropX = 50      // 同步修改默认值
  attackForm.cropWidth = 50
  attackForm.cropHeight = 50
  attackForm.brightness = 0
  attackForm.contrast = 0
  
  attackResult.message = ''
  attackResult.success = false
  attackResult.attackedImage = ''
  attackResult.attackedImageUrl = ''
  attackResult.extractedWm = ''
  attackResult.ncValue = undefined
}

// 下载攻击后的图片
const downloadAttackedImage = (filename) => {
  const url = `/api/download/${filename}`
  window.open(url, '_blank')
  ElMessage.success('开始下载')
}

// 初始化加载数据
loadUserRecords()
</script>

<style scoped>
.image-preview-wrapper {
  width: 100%;
  margin-bottom: 20px;
}

.preview-content {
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 10px;
  box-sizing: border-box;
}

.preview-image {
  display: block !important;
  width: auto !important;
  height: auto !important;
  max-width: 100% !important;
  max-height: 60vh !important;
  object-fit: contain !important;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.attacked-image-preview {
  width: 100%;
  min-height: 400px;
  max-height: 70vh;
  object-fit: contain;
  background-color: #f5f7fa;
  border-radius: 8px;
}

/* 深度选择器，用于修改 el-image 内部样式 */
:deep(.el-image__inner) {
  width: auto !important;
  height: auto !important;
  max-width: 100% !important;
  max-height: inherit !important;
  object-fit: contain !important;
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
