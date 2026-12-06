/// <reference types="vitest/config" />
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const backendOrigin = process.env.VITE_BACKEND_ORIGIN || 'http://127.0.0.1:8000'

const mediaProxy = {
  '/media': {
    target: backendOrigin,
    changeOrigin: true,
  },
  '/uploads': {
    target: backendOrigin,
    changeOrigin: true,
  },
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: mediaProxy,
  },
  preview: {
    proxy: mediaProxy,
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
  },
})
