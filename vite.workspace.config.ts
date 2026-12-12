import { defineConfig } from "vite";
import { fileURLToPath } from "node:url";
const entry = (file: string) => fileURLToPath(new URL(file, import.meta.url));
export default defineConfig({
  base: "./",
  publicDir: false,
  define: { __COLOSSUS_SHARED_GAME_LODS__: true, __COLOSSUS_PACKED_GAME_LODS__: true },
  build: {
    target: "es2022",
    outDir: "dist-workspace",
    rollupOptions: { input: {
      workspace: entry("./workspace.html"),
      game: entry("./babylon.html"),
      units: entry("./creature-preview.html"),
      maps: entry("./map-preview.html"),
      buildings: entry("./building-preview.html"),
    } },
  },
});
