import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const isDockerWatch = process.env.CHOKIDAR_USEPOLLING === 'true'
const apiProxyTarget = process.env.API_PROXY_TARGET

// Dev only. Vite injects inline scripts and styles for hot reload and uses a
// websocket, so this is looser than the production policy in default.conf.
const DEV_CONTENT_SECURITY_POLICY = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: blob:",
  "font-src 'self' data:",
  "connect-src 'self' ws: wss:",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'self'",
].join('; ')

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: '0.0.0.0',
    headers: {
      'Content-Security-Policy': DEV_CONTENT_SECURITY_POLICY,
      'X-Content-Type-Options': 'nosniff',
    },
    watch: isDockerWatch
      ? {
          usePolling: true,
          interval: 300,
        }
      : undefined,
    proxy: apiProxyTarget ? { '/api': apiProxyTarget } : {},
  },
  test: {
    environment: 'jsdom',
    include: ['tests/**/*.test.{js,jsx}'],
  },
})
