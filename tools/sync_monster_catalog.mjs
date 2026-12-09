import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const source = fileURLToPath(new URL("../src/legacy/runtime.js", import.meta.url));
const catalogue = fileURLToPath(new URL("../data/monster-regions.json", import.meta.url));
const world = readFileSync(source,"utf8").split("const Z=[")[1]?.split("].map((v,i)=>({i,name:v[0]")[0];
assert.ok(world, "Production region table was not found; update the catalog generator.");
const records = [...world.matchAll(/^\['([^']+)',(\d+),(\d+),'([^']+)','([^']+)','([^']+)','[^']+',(\d+),/gm)];
assert.equal(records.length,10,"Expected ten regions in the current game");
const catalog=records.map((m,i)=>({zone:i,name:m[1],minLevel:Number(m[2]),maxLevel:Number(m[3]),
  monsters:[0,1,2].map(slot=>({
    no:slot===2?21+i:i*2+1+slot,
    name:m[4+slot],
    kind:slot===2?"boss":"normal",
    ...(slot===2?{size:Number(m[7])}:{})
  }))}));
const text="[\n"+catalog.map(v=>"  "+JSON.stringify(v)).join(",\n")+"\n]\n";
if(process.argv.includes("--write"))writeFileSync(catalogue,text);
else assert.equal(readFileSync(catalogue,"utf8"),text,"Monster catalog is stale. Run node tools/sync_monster_catalog.mjs --write");
console.log(`${catalog.length} regions / ${catalog.flatMap(r=>r.monsters).length} enemies verified against the game table.`);
