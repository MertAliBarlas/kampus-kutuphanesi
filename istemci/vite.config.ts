import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [react()],
  // Sunucunun CORS izni yalnız bu adrese verildiği için port sabittir.
  server: { port: 5173, strictPort: true },
});
