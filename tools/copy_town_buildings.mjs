import assert from "node:assert/strict";
import {mkdirSync,readFileSync,writeFileSync} from "node:fs";
import {join} from "node:path";
import {gunzipSync} from "node:zlib";
import {pioneerBespokeBuildings,pioneerBuildings,pioneerMonument,pioneerStaticModels} from "../src/world/pioneer-town.js";
const source=process.argv[2]??"asset_sources/town-buildings",out=process.argv[3];
const raw=readFileSync(join(source,"manifest.json"));
const data=JSON.parse(raw);
assert.equal(data.version,1);
const ids=new Set();
if(out)mkdirSync(out,{recursive:true});
function file(name,suffix){
 assert(new RegExp("^[a-z0-9][a-z0-9_-]*\\."+suffix+"$").test(name),name);
 const b=readFileSync(join(source,name));
 if(out)writeFileSync(join(out,name),b);
 return b;
}
const landmarks=data.landmarks??[];
assert(landmarks.length===1&&landmarks[0]?.id===pioneerMonument.id);
for(const a of [...data.buildings,...landmarks]){
 assert((a.id===pioneerMonument.id||pioneerBuildings.some(([id])=>id===a.id))&&!ids.has(a.id),a.id);
 ids.add(a.id);
 for(const k of ["concept","preview"])if(a[k]){
  const b=file(a[k],"webp");
  assert(b.slice(0,4).toString()==="RIFF"&&b.slice(8,12).toString()==="WEBP"&&b.length<400000);
 }
 if(!a.model)continue;
 assert(pioneerStaticModels.includes(a.id)&&a.model===a.id+".glb");
 const b=a.packed===true ? gunzipSync(file(a.model+".gz","glb\\.gz"),{maxOutputLength:1100000}) : file(a.model,"glb");
 assert(b.toString("ascii",0,4)==="glTF"&&b.readUInt32LE(8)===b.length&&b.length<1100000);
 const j=JSON.parse(b.toString("utf8",20,20+b.readUInt32LE(12)));
 assert(j.buffers.every(x=>!x.uri)&&j.images.length>=2&&j.images.every(x=>x.bufferView!==undefined&&!x.uri));
 const ps=j.meshes.flatMap(m=>m.primitives);
 const n=ps.reduce((n,p)=>n+j.accessors[p.indices].count/3,0);
 assert(n===a.triangles&&n>400&&n<9000&&n<a.masterTriangles&&a.preview&&a.concept);
 assert(Math.min(...ps.map(p=>j.accessors[p.attributes.POSITION].min[1]))>=-.18);
 assert(!j.animations?.length&&!j.skins?.length);
}
for(const id of pioneerBespokeBuildings)assert(data.buildings.find(a=>a.id===id&&a.model),id);
assert(landmarks[0].model===pioneerMonument.id+".glb");
if(out)writeFileSync(join(out,"manifest.json"),raw);
console.log(`${data.buildings.length} building asset records and ${landmarks.length} landmark; ${pioneerStaticModels.length} in-game GLBs checked`);
