<template>
  <AppLayout>
    <el-tabs v-model="activeTab" type="border-card">
      <el-tab-pane label="📷 图片加密" name="encrypt">
        <encrypt-tab @user-id-changed="handleUserIdChange" />
      </el-tab-pane>
      <el-tab-pane label="🔍 图片解密" name="decrypt">
        <decrypt-tab :user-id="userId" />
      </el-tab-pane>
    </el-tabs>
  </AppLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '../components/AppLayout.vue'
import EncryptTab from '../components/EncryptTab.vue'
import DecryptTab from '../components/DecryptTab.vue'

const router = useRouter()
const activeTab = ref('encrypt')
const userId = ref('')
const currentUser = ref(null)

// 加载当前用户信息
onMounted(() => {
  const userStr = localStorage.getItem('blindtest_user')
  if (userStr) {
    try {
      currentUser.value = JSON.parse(userStr)
    } catch (e) {
      console.error('解析用户信息失败:', e)
    }
  }
})

const handleUserIdChange = (id) => {
  userId.value = id
}

// 处理下拉菜单命令
const handleCommand = async (command) => {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm(
        '确定要退出登录吗？',
        '退出登录',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
      
      // 清除本地存储
      localStorage.removeItem('blindtest_user')
      
      ElMessage.success('已退出登录')
      
      // 跳转到登录页
      router.push('/')
    } catch (e) {
      // 用户取消退出
      console.log('用户取消退出')
    }
  } else if (command === 'profile') {
    // 跳转到个人中心
    router.push('/profile')
  }
}
</script>

<style scoped>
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
