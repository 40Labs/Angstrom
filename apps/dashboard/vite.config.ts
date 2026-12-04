import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Backend stays on the Mac loopback interface. Vite proxies API and WS.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': 'http://127.0.0.1:8001',
      '/ws': { target: 'ws://127.0.0.1:8001', ws: true },
    },
  },
});
