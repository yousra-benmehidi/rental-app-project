import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { tanstackRouter } from "@tanstack/router-plugin/vite";
import path from "node:path";

// En développement, le navigateur appelle /api/... et Vite redirige vers les services lancés
// en local (comme le fait la passerelle Istio dans le cluster, qui retire le préfixe /api).
export default defineConfig({
  plugins: [
    tanstackRouter({ target: "react", autoCodeSplitting: true }),
    react(),
    tailwindcss(),
  ],
  resolve: { alias: { "@": path.resolve(__dirname, "src") } },
  server: {
    proxy: {
      "/api/biens": {
        target: process.env.BIENS_URL ?? "http://localhost:8001",
        rewrite: (p) => p.replace(/^\/api/, ""),
      },
      "/api/visites": {
        target: process.env.VISITES_URL ?? "http://localhost:8000",
        rewrite: (p) => p.replace(/^\/api/, ""),
      },
    },
  },
});
