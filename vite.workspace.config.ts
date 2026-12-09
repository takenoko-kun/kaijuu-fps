import { defineConfig } from "vite";
import { fileURLToPath } from "node:url";
const entry = (file: string) => fileURLToPath(new URL(file, import.meta.url));
export default defineConfig({
  base: "./",
  publicDir: false,
  build: {
    target: "es2022",
    outDir: "dist-workspace",
    rollupOptions: { input: {
      workspace: entry("./workspace.html"),
      game: entry("./babylon.html"),
      units: entry("./creature-preview.html"),
    } },
  },
});
