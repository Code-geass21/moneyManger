import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: Number(process.env.DEV_WEB_PORT || 54306),
    proxy: {
      "/api": {
        target: `http://127.0.0.1:${process.env.DEV_API_PORT || 54305}`,
        changeOrigin: true,
      },
    },
  },
});
