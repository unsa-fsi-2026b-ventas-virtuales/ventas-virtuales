import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

const backend = process.env.ERP_VITE_BACKEND || 'http://127.0.0.1:8000'

export default defineConfig({
  server: {
    proxy: {
      '/api': backend,
      '/admin': backend,
      '/static': backend,
    },
  },
  plugins: [
    react(),
    tailwindcss(),
  ],
})
