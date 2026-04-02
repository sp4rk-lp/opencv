<template>
  <div class="app-layout">
    <!-- 顶部标题栏 -->
    <div class="header-bar">
      <div class="header-left">
        <h1>盲水印图片产权保护系统</h1>
      </div>
      <div class="header-right">
        <!-- 返回按钮（只在个人中心页面显示） -->
        <el-button 
          v-if="isProfilePage" 
          @click="goBack" 
          icon="ArrowLeft" 
          size="small"
        >
          返回首页
        </el-button>
        
        <!-- 用户信息栏 -->
        <el-dropdown trigger="hover" @command="handleCommand">
          <div class="user-info">
            <el-avatar :size="40" icon="User" />
            <span class="username">{{ currentUser?.username || '用户' }}</span>
            <el-icon class="dropdown-icon"><arrow-down /></el-icon>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">
                <el-icon><user /></el-icon>
                个人信息
              </el-dropdown-item>
              <el-dropdown-item command="logout" style="color: #f56c6c;">
                <el-icon><switch-button /></el-icon>
                退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 左侧导航栏 -->
      <div class="left-sidebar">
        <div class="nav-block" :class="{ active: isActive('/home') }" @click="navigateTo('/home')">
          <el-icon size="28"><home-filled /></el-icon>
          <span>主页</span>
        </div>
        <div class="nav-block" :class="{ active: isActive('/watermark') }" @click="navigateTo('/watermark')">
          <el-icon size="28"><picture-filled /></el-icon>
          <span>图片水印</span>
        </div>
        <div class="nav-block" :class="{ active: isActive('/batch') }" @click="navigateTo('/batch')">
          <el-icon size="28"><files /></el-icon>
          <span>批量操作</span>
        </div>
        <div class="nav-block" :class="{ active: isActive('/security') }" @click="navigateTo('/security')">
          <el-icon size="28"><lock /></el-icon>
          <span>抗攻击验证</span>
        </div>
      </div>

      <!-- 右侧内容区 -->
      <div class="right-panel">
        <slot></slot>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, SwitchButton, User, HomeFilled, PictureFilled, Files, Lock, ArrowLeft } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const currentUser = ref(null)

// 判断是否是个人中心页
const isProfilePage = computed(() => {
  return route.path === '/profile'
})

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
      
      localStorage.removeItem('blindtest_user')
      ElMessage.success('已退出登录')
      router.push('/')
    } catch (e) {
      console.log('用户取消退出')
    }
  } else if (command === 'profile') {
    router.push('/profile')
  }
}

// 导航到指定页面
const navigateTo = (path) => {
  router.push(path)
}

// 判断是否是当前激活的页面
const isActive = (path) => {
  return route.path === path
}

// 返回首页
const goBack = () => {
  router.push('/home')
}
</script>

<style scoped>
.app-layout {
  width: 100%;
  margin: 0;
  padding: 0;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

/* 顶部标题栏样式 */
.header-bar {
  width: 100%;
  margin: 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 30px;
  background: rgba(0, 0, 0, 0.25);
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  box-sizing: border-box;
}

.header-left h1 {
  margin: 0;
  color: #ffffff;
  font-size: 24px;
  font-weight: 600;
  letter-spacing: 1px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

/* 主内容区布局 */
.main-content {
  display: flex;
  gap: 15px;
  padding: 20px;
  max-width: 1600px;
  margin: 0 auto;
}

/* 左侧导航栏样式 */
.left-sidebar {
  width: 140px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.nav-block {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 20px 10px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  color: #303133;
}

.nav-block:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.15);
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #ffffff;
}

.nav-block.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #ffffff;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.nav-block:active {
  transform: translateY(0);
}

.right-panel {
  flex: 1;
  min-width: 0;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 8px 16px;
  border-radius: 8px;
  transition: all 0.3s;
  background-color: rgba(255, 255, 255, 0.15);
  color: #ffffff;
}

.user-info:hover {
  background-color: rgba(255, 255, 255, 0.25);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
}

.username {
  font-size: 16px;
  color: #ffffff;
  font-weight: 500;
}

.dropdown-icon {
  font-size: 14px;
  color: #ffffff;
}
</style>
