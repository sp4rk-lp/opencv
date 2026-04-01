import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    host: '0.0.0.0',
    port: 3000,
    strictPort: true, // 严格使用指定端口，不自动寻找其他端口
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false, // 对于自签名证书或HTTP目标设置为false
        rewrite: (path) => path.replace(/^\/api/, '/api') // 确保路径正确重写
      }
    }
  }
})