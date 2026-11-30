import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// Em desenvolvimento, /api vai para o protótipo Flask da Parte 2 (porta 5050).
// O proxy evita problema de CORS: para o navegador, tudo vem da mesma origem.
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { '/api': 'http://localhost:5050' } },
  test: { environment: 'jsdom', globals: true, setupFiles: './src/setup-testes.js' },
})
