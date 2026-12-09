import { spawnSync } from "node:child_process";
import { copyFileSync, mkdirSync, mkdtempSync, renameSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const source = "asset_sources/highpoly";
const master = join(root, source, "green_soldier_ant_highpoly.glb");
const stage = mkdtempSync(join(tmpdir(), "ch-ant-lod-"));
const workspace = process.argv.includes("--workspace");
const dist = workspace ? "dist-workspace" : "dist-creature-preview";
const run = (...args) => {
  const child = spawnSync(process.execPath, args, { cwd: root, stdio: "inherit" });
  if (child.error) throw child.error;
  if (child.status !== 0) throw new Error(args[0] + " did not complete");
};
try {
  run("tools/create_ant_lods.mjs", master, stage);
  run("node_modules/typescript/bin/tsc", "--noEmit");
  run("node_modules/vite/bin/vite.js", "build", "--config", workspace ? "vite.workspace.config.ts" : "vite.creature-preview.config.ts");
  const models = join(root, dist, "preview-models");
  mkdirSync(models, {recursive: true});
  copyFileSync(master, join(models, "green_soldier_ant_highpoly.glb"));
  copyFileSync(join(root, source, "grassland_beetle.glb"), join(models, "grassland_beetle_highpoly.glb"));
  for (const level of [4000, 1500, 400]) {
    const ant = "green_soldier_ant_" + level + ".glb";
    const beetle = "grassland_beetle_" + level + ".glb";
    copyFileSync(join(stage,ant), join(models,ant));
    copyFileSync(join(root,"public/assets/models/enemies/grassland_beetle",beetle), join(models,beetle));
  }
  if (workspace) renameSync(join(root,dist,"workspace.html"),join(root,dist,"index.html"));
  console.log("Owner-only development artifact: " + dist + (workspace ? "/index.html" : "/creature-preview.html"));
} finally {
  rmSync(stage, {recursive: true, force: true});
}
