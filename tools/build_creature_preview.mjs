import { spawnSync } from "node:child_process";
import { copyFileSync, mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const master = join(root, "asset_sources/highpoly/green_soldier_ant_highpoly.glb");
const stage = mkdtempSync(join(tmpdir(), "ch-ant-lod-"));
const run = (...args) => {
  const child = spawnSync(process.execPath, args, { cwd: root, stdio: "inherit" });
  if (child.error) throw child.error;
  if (child.status !== 0) throw new Error(args[0] + " did not complete");
};
try {
  run("tools/create_ant_lods.mjs", master, stage);
  run("node_modules/typescript/bin/tsc", "--noEmit");
  run("node_modules/vite/bin/vite.js", "build", "--config", "vite.creature-preview.config.ts");
  const models = join(root, "dist-creature-preview/preview-models");
  mkdirSync(models, {recursive: true});
  copyFileSync(master, join(models, "green_soldier_ant_highpoly.glb"));
  for (const level of [4000, 1500, 400]) {
    const filename = "green_soldier_ant_" + level + ".glb";
    copyFileSync(join(stage,filename), join(models,filename));
  }
  console.log("Private preview only: dist-creature-preview/creature-preview.html");
} finally {
  rmSync(stage, {recursive: true, force: true});
}
