<template>
  <div class="auth-container">
    <el-card class="auth-card">
      <template #header>
        <div class="card-header">
          <span>{{ isLogin ? '用户登录' : '用户注册' }}</span>
          <el-button type="text" @click="toggleMode">
            {{ isLogin ? '没有账号？去注册' : '已有账号？去登录' }}
          </el-button>
        </div>
      </template>

      <el-form :model="form" :rules="rules" ref="authFormRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名（3-20 个字符）" />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>

        <el-form-item v-if="!isLogin" label="确认密码" prop="confirmPassword">
          <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入密码" show-password />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" style="width: 100%" @click="handleSubmit" :loading="loading">
            {{ isLogin ? '登录' : '注册' }}
          </el-button>
        </el-form-item>
      </el-form>

      <div v-if="currentUser" class="user-info">
        <el-divider />
        <div class="info-content">
          <el-avatar :size="50" :icon="UserFilled" />
          <div class="info-details">
            <p class="username">{{ currentUser.username }}</p>
            <p class="user-id">ID: {{ formatUserId(currentUser.user_id) }}</p>
          </div>
          <el-button type="danger" size="small" @click="handleLogout">退出</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { UserFilled } from '@element-plus/icons-vue'

const props = defineProps({
  modelValue: Boolean
})

const emit = defineEmits(['update:modelValue', 'login', 'logout'])

const authFormRef = ref(null)
const isLogin = ref(true)
const loading = ref(false)
const currentUser = ref(null)

// 从 localStorage 加载已登录用户
const savedUser = localStorage.getItem('blindtest_user')
if (savedUser) {
  try {
    currentUser.value = JSON.parse(savedUser)
  } catch (e) {
    console.error('Failed to parse saved user:', e)
  }
}

const form = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度必须在 3-20 个字符之间', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少为 6 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== form.password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const toggleMode = () => {
  isLogin.value = !isLogin.value
  // 切换时清空表单
  form.username = ''
  form.password = ''
  form.confirmPassword = ''
  if (authFormRef.value) {
    authFormRef.value.clearValidate()
  }
}

const handleSubmit = async () => {
  if (!authFormRef.value) return
  
  await authFormRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true

    try {
      const url = isLogin.value 
        ? '/api/login' 
        : '/api/register'

      const payload = {
        username: form.username,
        password: form.password
      }

      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      })

      const result = await response.json()

      if (result.success) {
        ElMessage.success(isLogin.value ? '登录成功' : '注册成功，自动登录')
        
        if (isLogin.value) {
          // 登录成功
          currentUser.value = {
            user_id: result.user_id,
            username: result.username,
            password_img: result.password_img || 1,
            password_wm: result.password_wm || 1
          }
          // 保存到 localStorage
          localStorage.setItem('blindtest_user', JSON.stringify(currentUser.value))
          emit('login', currentUser.value)
        } else {
          // 注册成功后自动登录
          currentUser.value = {
            user_id: result.user_id,
            username: form.username,
            password_img: 1,
            password_wm: 1
          }
          localStorage.setItem('blindtest_user', JSON.stringify(currentUser.value))
          emit('login', currentUser.value)
        }

        // 清空表单
        form.username = ''
        form.password = ''
        form.confirmPassword = ''
        if (authFormRef.value) {
          authFormRef.value.clearValidate()
        }
      } else {
        ElMessage.error(result.error || '操作失败')
      }
    } catch (error) {
      console.error('请求错误:', error)
      ElMessage.error('网络错误，请稍后重试')
    } finally {
      loading.value = false
    }
  })
}

const handleLogout = () => {
  currentUser.value = null
  localStorage.removeItem('blindtest_user')
  emit('logout')
  ElMessage.success('已退出登录')
}

const formatUserId = (userId) => {
  if (!userId) return ''
  return userId.length > 10 
    ? userId.substring(0, 6) + '...' + userId.substring(userId.length - 4)
    : userId
}
</script>

<style scoped>
.auth-container {
  max-width: 450px;
  margin: 20px auto;
}

.auth-card {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.user-info {
  margin-top: 20px;
}

.info-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.info-details {
  flex: 1;
}

.info-details .username {
  font-weight: bold;
  margin-bottom: 5px;
  color: #303133;
}

.info-details .user-id {
  font-size: 12px;
  color: #909399;
}
</style>
