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
  runTool(python, "tools/create_desert_creatures.py", join(stage,"desert"));
  runTool(python, "tools/create_snow_creatures.py", join(stage,"snow"));
  runTool(python, "tools/create_volcano_creatures.py", join(stage,"volcano"));
  runTool(python, "tools/create_hive_creatures.py", join(stage,"hive"));
  runTool(python, "tools/create_abyss_creatures.py", join(stage,"abyss"));
  runTool(python, "tools/create_otherworld_creatures.py", join(stage,"otherworld"));
  runTool(python, "tools/create_early_colossi.py", join(stage,"early-colossi"));
  runTool(python, "tools/create_city_desert_bosses.py", join(stage,"city-desert-bosses"));
  runTool(python, "tools/create_glacial_volcanic_dragons.py", join(stage,"glacial-volcanic-dragons"));
  runTool(python, "tools/create_hive_and_sky_colossi.py", join(stage,"hive-sky-colossi"));
  runTool(python, "tools/create_world_devourer.py", join(stage,"world-devourer"));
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
    duneScorpion: level=>join(stage,"desert","dune_scorpion_"+level+".glb"),
    sandDrake: level=>join(stage,"desert","sand_drake_"+level+".glb"),
    snowfield: level=>join(stage,"snow","snowfield_beast_"+level+".glb"),
    frostwing: level=>join(stage,"snow","frostwing_wyvern_"+level+".glb"),
    magmaBeetle: level=>join(stage,"volcano","magma_beetle_"+level+".glb"),
    emberMonitor: level=>join(stage,"volcano","ember_monitor_"+level+".glb"),
    hiveCrawler: level=>join(stage,"hive","hive_crawler_"+level+".glb"),
    bastionSpider: level=>join(stage,"hive","bastion_spider_"+level+".glb"),
    calamityBeast: level=>join(stage,"abyss","calamity_beast_"+level+".glb"),
    abyssDrake: level=>join(stage,"abyss","abyss_drake_"+level+".glb"),
    otherworldInsect: level=>join(stage,"otherworld","otherworld_insect_"+level+".glb"),
    voidBeast: level=>join(stage,"otherworld","void_beast_"+level+".glb"),
    deepwoodBoss: level=>join(stage,"early-colossi","deepwood_spider_"+level+".glb"),
    ruinedWardBoss: level=>join(stage,"early-colossi","ruined_ward_beast_"+level+".glb"),
    skyscraperBoss: level=>join(stage,"city-desert-bosses","skyscraper_colossus_"+level+".glb"),
    imperialScorpionBoss: level=>join(stage,"city-desert-bosses","imperial_dune_scorpion_"+level+".glb"),
    glacialBoss: level=>join(stage,"glacial-volcanic-dragons","glacial_sovereign_"+level+".glb"),
    calderaBoss: level=>join(stage,"glacial-volcanic-dragons","caldera_guardian_"+level+".glb"),
    hiveQueenBoss: level=>join(stage,"hive-sky-colossi","deep_hive_matriarch_"+level+".glb"),
    skyDevourerBoss: level=>join(stage,"hive-sky-colossi","sky_devourer_"+level+".glb"),
    worldDevourerBoss: level=>join(stage,"world-devourer","world_devourer_"+level+".glb"),
  };
  runTool(python,"tools/pack_runtime_creature.py","--lossless",...Object.entries(catalogue).flatMap(([id,model])=>
    (workspace?["highpoly"]:["highpoly",...model.lods]).flatMap(level=>[inputs[id](level),join(root,dist,"preview-models",model.stem,level+".glb")])
  ));
  if (workspace) {
    runTool(python,"tools/pack_creature_comparison.py", join(root,dist,"preview-models"), join(stage,"exact-uncompressed-comparisons"), join(root,"data","creature-models.json"));
    runTool(python,"tools/pack_runtime_creature.py",...Object.entries(catalogue).flatMap(([id,model])=>
      model.lods.flatMap(level=>[inputs[id](level),join(root,dist,"creatures",model.stem,level+".glb")])
    ));
    runTool(python,"tools/pack_game_creature_lods.py", join(root,dist,"creatures"), join(stage,"exact-uncompressed-game-lods"), join(root,"data","creature-models.json"));
    run("tools/verify_pioneer_town.mjs");
    run("tools/copy_pioneer_residents.mjs",join(root,"asset_sources","pioneer-residents"),join(root,dist,"pioneer-residents"));
    run("tools/copy_town_buildings.mjs",join(root,"asset_sources","town-buildings"),join(root,dist,"town-buildings"));
    run("tools/build_world_atlas.mjs", join(root,dist,"maps"));
    run("tools/verify_world_atlas.mjs", join(root,dist,"maps"));
    renameSync(join(root,dist,"workspace.html"),join(root,dist,"index.html"));
  }
  console.log("Owner-only development artifact: " + dist + (workspace ? "/index.html" : "/creature-preview.html"));
} finally {
  rmSync(stage, {recursive: true, force: true});
}
