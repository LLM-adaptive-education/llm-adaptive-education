import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  server: {
    // shared/ (örnek JSON'lar) frontend klasörünün dışında; dev sunucusunun okuyabilmesi için.
    fs: { allow: [".."] },
    // /api isteklerini backend'e yönlendir (CORS gerekmez).
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
