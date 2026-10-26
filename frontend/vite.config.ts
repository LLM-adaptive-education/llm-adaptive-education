import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    // shared/ (örnek JSON'lar) frontend klasörünün dışında; dev sunucusunun okuyabilmesi için.
    fs: { allow: [".."] },
    // /api isteklerini backend'e yönlendir (CORS gerekmez). API_TARGET ile değiştirilebilir.
    proxy: {
      "/api": {
        target: process.env.API_TARGET ?? "http://localhost:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
