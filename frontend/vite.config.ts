import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  // shared/ (örnek JSON'lar) frontend klasörünün dışında; dev sunucusunun okuyabilmesi için.
  server: { fs: { allow: [".."] } },
});
