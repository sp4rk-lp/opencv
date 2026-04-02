import { createRouter, createWebHistory } from 'vue-router'

// 页面组件
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Home from '../views/Home.vue'
import Profile from '../views/Profile.vue'
import ImageWatermark from '../views/ImageWatermark.vue'
import BatchWatermark from '../views/BatchWatermark.vue'
import SecurityTest from '../views/SecurityTest.vue'

const routes = [
  {
    path: '/',
    name: 'Login',
    component: Login,
    meta: { title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { title: '注册' }
  },
  {
    path: '/home',
    name: 'Home',
    component: Home,
    meta: { requiresAuth: true, title: '盲水印系统' }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: Profile,
    meta: { requiresAuth: true, title: '个人中心' }
  },
  {
    path: '/watermark',
    name: 'ImageWatermark',
    component: ImageWatermark,
    meta: { requiresAuth: true, title: '图片水印' }
  },
  {
    path: '/batch',
    name: 'BatchWatermark',
    component: BatchWatermark,
    meta: { requiresAuth: true, title: '批量操作' }
  },
  {
    path: '/security',
    name: 'SecurityTest',
    component: SecurityTest,
    meta: { requiresAuth: true, title: '抗攻击验证' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  console.log('=== 路由检查 ===')
  console.log('目标路径:', to.path)
  
  const userStr = localStorage.getItem('blindtest_user')
  let isAuthenticated = false
  
  if (userStr) {
    try {
      const user = JSON.parse(userStr)
      // 验证必要字段是否存在
      isAuthenticated = !!(user && user.user_id && user.username)
      if (isAuthenticated) {
        console.log('用户已登录:', user.username)
      } else {
        console.warn('用户数据无效，清除本地存储')
        localStorage.removeItem('blindtest_user')
        isAuthenticated = false
      }
    } catch (e) {
      console.error('解析用户失败:', e)
      localStorage.removeItem('blindtest_user')
      isAuthenticated = false
    }
  } else {
    console.log('未登录')
  }
  
  // 访问 /home、/batch 或 /security 需要登录
  if ((to.path === '/home' || to.path === '/batch' || to.path === '/security') && !isAuthenticated) {
    console.log('→ 未登录，跳转到 /login')
    return next('/login')
  }
  
  // 已登录时访问 / 或 /register 跳转到 /home
  if (isAuthenticated && (to.path === '/' || to.path === '/register')) {
    console.log('→ 已登录，跳转到 /home')
    return next('/home')
  }
  
  console.log('→ 允许访问')
  next()
})

export default router
