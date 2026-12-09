import { defineConfig } from "vite";
import { fileURLToPath } from "node:url";
export default defineConfig({
  base: "./",
  publicDir: false,
  build: {
    target: "es2022",
    outDir: "dist-creature-preview",
    rollupOptions: { input: fileURLToPath(new URL("./creature-preview.html", import.meta.url)) }
  }
});
