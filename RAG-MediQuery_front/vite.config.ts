import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  base: "/", // 设置项目的基础路径
  // 设置服务器配置
  server: {
    open: true,// 自动打开浏览器
    hmr: true,// 启用热模块替换
    // 设置反向代理
    proxy: {
      // 代理/api路径
      '/api': {
        target: 'http://127.0.0.1:8000',// 设置目标服务器地址
        changeOrigin: true,// 改变源地址（开启反向代理）
        rewrite: path => path.replace(/^\/api/, ''),// 重写路径
      },
      '/static': {
        target: 'http://127.0.0.1:8000',  // Django 后端的静态文件路径
        changeOrigin: true,
        rewrite: path => path.replace(/^\/static/, '/static')
      },
      '/media': {
        target: 'http://127.0.0.1:8000',  // Django 后端的静态文件路径
        changeOrigin: true,
        rewrite: path => path.replace(/^\/media/, '/media')
      },

    }
  },
  plugins: [
    vue(),
    vueDevTools(),

  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
})
