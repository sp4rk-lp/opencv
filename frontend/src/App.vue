<template>
  <div class="app-container">
    <el-container>
      <el-header>
        <h1>盲水印图片系统</h1>
      </el-header>
      <el-main>
        <el-tabs v-model="activeTab" type="card">
          <el-tab-pane label="图片加密" name="encrypt">
            <encrypt-tab @user-id-changed="handleUserIdChange" />
          </el-tab-pane>
          <el-tab-pane label="图片解密" name="decrypt">
            <decrypt-tab :user-id="userId" />
          </el-tab-pane>
        </el-tabs>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, provide } from 'vue'
import EncryptTab from './components/EncryptTab.vue'
import DecryptTab from './components/DecryptTab.vue'

const activeTab = ref('encrypt')
const userId = ref('')

const handleUserIdChange = (id) => {
  userId.value = id
}

// 提供全局的userId，以便子组件可以访问
provide('userId', userId)
</script>

<style>
.app-container {
  min-height: 100vh;
  background-color: #f5f5f5;
}

.el-header {
  background-color: #409EFF;
  color: white;
  display: flex;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.el-header h1 {
  margin: 0;
}

.el-main {
  padding: 20px;
}
</style>