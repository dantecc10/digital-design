import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// En desarrollo, Vite sirve el frontend en :5173 y reenvia /api, /pasos y
// /proyecto al backend Python. API_BACKEND se lee de web/.env (o del entorno);
// por defecto :8000. En produccion el backend sirve web/dist directamente.
const backend = process.env.API_BACKEND || 'http://localhost:8000';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': backend,
      '/pasos': backend,
      '/proyecto': backend,
    },
  },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
  },
});
