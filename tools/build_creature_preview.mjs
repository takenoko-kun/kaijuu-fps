import { spawnSync } from "node:child_process";
import { readFileSync, mkdtempSync, renameSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const source = "asset_sources/highpoly";
const master = join(root, source, "green_soldier_ant_highpoly.glb");
const stage = mkdtempSync(join(tmpdir(), "ch-creature-lods-"));
const catalogue = JSON.parse(readFileSync(join(root,"data/creature-models.json"),"utf8"));
const workspace = process.argv.includes("--workspace");
const dist = workspace ? "dist-workspace" : "dist-creature-preview";
const runTool = (cmd,...args) => {
  const child = spawnSync(cmd, args, { cwd: root, stdio: "inherit" });
  if (child.error) throw child.error;
  if (child.status !== 0) throw new Error(args[0] + " did not complete");
};
const run = (...args) => runTool(process.execPath,...args);
const python = process.env.CH_PYTHON || "python3";
try {
  run("tools/sync_monster_catalog.mjs");
  run("tools/create_ant_lods.mjs", master, stage);
  runTool(python, "tools/create_grassland_boss.py", join(stage,"boss"));
  runTool(python, "tools/create_forest_creatures.py", join(stage,"forest"));
  runTool(python, "tools/create_ruins_creatures.py", join(stage,"ruins"));
  runTool(python, "tools/create_city_creatures.py", join(stage,"city"));
  run("node_modules/typescript/bin/tsc", "--noEmit");
  run("node_modules/vite/bin/vite.js", "build", "--config", workspace ? "vite.workspace.config.ts" : "vite.creature-preview.config.ts");
  const inputs = {
    beetle: level=>level==="highpoly"?join(root,source,"grassland_beetle.glb"):join(root,"public/assets/models/enemies/grassland_beetle","grassland_beetle_"+level+".glb"),
    ant: level=>level==="highpoly"?master:join(stage,"green_soldier_ant_"+level+".glb"),
    boss: level=>join(stage,"boss","great_horn_beetle_"+level+".glb"),
    spider: level=>join(stage,"forest","forest_spider_"+level+".glb"),
    wasp: level=>join(stage,"forest","venom_wasp_"+level+".glb"),
    ruinAnt: level=>join(stage,"ruins","ruin_ant_"+level+".glb"),
    slateback: level=>join(stage,"ruins","slateback_lizard_"+level+".glb"),
    citySpider: level=>join(stage,"city","city_spider_"+level+".glb"),
    twinhorn: level=>join(stage,"city","twinhorn_beast_"+level+".glb"),
  };
  runTool(python,"tools/pack_runtime_creature.py","--lossless",...Object.entries(catalogue).flatMap(([id,model])=>
    ["highpoly",...model.lods].flatMap(level=>[inputs[id](level),join(root,dist,"preview-models",model.stem,level+".glb")])
  ));
  if (workspace) {
    runTool(python,"tools/pack_runtime_creature.py",...Object.entries(catalogue).flatMap(([id,model])=>
      model.lods.flatMap(level=>[inputs[id](level),join(root,dist,"creatures",model.stem,level+".glb")])
    ));
    renameSync(join(root,dist,"workspace.html"),join(root,dist,"index.html"));
  }
  console.log("Owner-only development artifact: " + dist + (workspace ? "/index.html" : "/creature-preview.html"));
} finally {
  rmSync(stage, {recursive: true, force: true});
}
