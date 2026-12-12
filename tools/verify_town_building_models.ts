/** Bundle for Node with esbuild; tests actual game GLBs with the Babylon loader.
 * Tests lifecycle and transforms without claiming GPU/browser rendering coverage. */
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {resolve} from "node:path";
import {NullEngine} from "@babylonjs/core/Engines/nullEngine";
import {Scene} from "@babylonjs/core/scene";
import {Observable} from "@babylonjs/core/Misc/observable";
import {gunzipSync} from "node:zlib";
import {packedTownModelIds,townModelTransport,townModelSource} from "../src/buildings/visual-assets";
import {PioneerBuildingVisuals} from "../src/rendering/PioneerBuildingVisuals";
import {pioneerBuildings,pioneerStaticModels,pioneerMonument} from "../src/world/pioneer-town.js";

const origin="https://game-unit-test.invalid";
Object.defineProperty(globalThis,"location",{value:new URL(origin+"/babylon.html")});
const eng=new NullEngine(),scene=new Scene(eng);scene.useRightHandedSystem=true;
let release=()=>{};
const pause=new Promise<void>(r=>{release=r});
const loads=new Map<string,number>(),fallback=new Map<string,boolean[]>();
const src=resolve(process.argv[2]??"asset_sources/town-buildings");
const assets=JSON.parse(await readFile(resolve(src,"manifest.json"),"utf8"));
const manifest=[...assets.buildings,...assets.landmarks];
const ids=packedTownModelIds(assets,new Set(pioneerStaticModels));
const root=new URL(origin+"/town-buildings/");
assert.throws(()=>townModelTransport(root,"../outside.glb",true),/Invalid local/);
assert.equal(await townModelSource(townModelTransport(root,"repair.glb",false)),root.href+"repair.glb");
assert.deepEqual([...packedTownModelIds({version:1,buildings:[{id:"repair",model:"https://example.test/repair.glb",packed:true},{id:"clinic",model:"clinic.glb",packed:"true"},{id:"forge",model:"forge.glb",packed:true},{id:"other",model:"other.glb",packed:true}]},new Set(pioneerStaticModels))],["forge"]);
let manifestLoads=0;
let transportInFlight=0;
let largestWave=0;
const old=process.argv[3];
globalThis.fetch=async(input,init)=>{
 const request=new URL(String(input));
 assert.equal(request.origin,origin);
 assert.equal(init?.credentials,"same-origin");
 if(request.pathname==="/town-buildings/manifest.json"){manifestLoads++;return Response.json(assets);}
 const match=/^\/town-buildings\/([a-z0-9_-]+)\.glb\.gz$/.exec(request.pathname);
 assert(match&&ids.has(match[1]),request.href);
 loads.set(match[1],(loads.get(match[1])??0)+1);
 transportInFlight++;
 largestWave=Math.max(largestWave,transportInFlight);
 await pause;
 const b=await readFile(resolve(src,match[1]+".glb.gz"));
 if(old)assert.deepEqual(gunzipSync(b),await readFile(resolve(old,match[1]+".glb")));
 transportInFlight--;
 return new Response(new Uint8Array(b));
};
scene._loadFile=(file,ok,_progress,_offline,ab)=>{
 const req={onCompleteObservable:new Observable<any>(),abort(){}};
 void pause.then(async()=>{
  const url=new URL(String(file),origin);
  assert.equal(url.origin,origin);
  const match=/^\/town-buildings\/([a-z0-9_-]+)\.glb$/.exec(url.pathname);
  assert(match&&pioneerStaticModels.includes(match[1])&&!ids.has(match[1]),url.href);
  loads.set(match[1],(loads.get(match[1])??0)+1);
  const b=await readFile(resolve(src,match[1]+".glb"));
  assert(ab);ok(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),url.href);
  req.onCompleteObservable.notifyObservers(req);
 });
 return req;
};
const v=new PioneerBuildingVisuals(scene,(id,on)=>{
  if(!fallback.has(id))fallback.set(id,[]);
  fallback.get(id)!.push(on);
});
const cases=pioneerStaticModels.map(id=>{
  const record=pioneerBuildings.find(a=>a[0]===id);
  const a=Number(record?.[7]??pioneerMonument.yaw),x=Number(record?.[2]??pioneerMonument.x),z=Number(record?.[3]??pioneerMonument.z);
  return {id,a,x,z,name:"town-building:"+id,m:[Math.cos(a),0,-Math.sin(a),0,0,1,0,0,Math.sin(a),0,Math.cos(a),0,x,2.31,z,1]};
});
const group=Object.fromEntries(cases.map(c=>[c.name,[{m:c.m}]]));
v.sync(group);
for(const c of cases)assert.equal(fallback.get(c.id)!.at(-1),true);
v.sync({});
for(const c of cases)assert.equal(fallback.get(c.id)!.at(-1),false);
release();
const firstWave=cases.slice(0,5);
for(let i=0;i<250&&firstWave.some(c=>!scene.getTransformNodeByName(c.name));i++)await new Promise(r=>setTimeout(r,15));
for(const c of firstWave)assert.equal(scene.getTransformNodeByName(c.name)?.isEnabled(),false);
assert.ok(cases.slice(5).every(c=>!scene.getTransformNodeByName(c.name)));
for(let i=0;i<250&&cases.some(c=>!scene.getTransformNodeByName(c.name));i++){
 v.sync(group);
 await new Promise(r=>setTimeout(r,15));
}
v.sync(group);
assert.equal(manifestLoads,1);
if(ids.size)assert.ok(largestWave>=1&&largestWave<=5,largestWave);
for(const c of cases){
  const root=scene.getTransformNodeByName(c.name)!;
  assert.equal(root.isEnabled(),true);
  assert.equal(fallback.get(c.id)!.at(-1),false);
  assert.deepEqual(root.position.asArray(),[c.x,2.31,c.z]);
  assert(Math.abs(root.rotation.y-c.a)<1e-5,c.id);
  const mesh=root.getChildMeshes().filter(m=>m.getTotalIndices()>0);
  assert(mesh.length>=8&&mesh.every(m=>!m.isPickable));
  assert(mesh.some(m=>m.material?.getActiveTextures().length));
  const n=mesh.reduce((s,m)=>s+m.getTotalIndices()/3,0);
  assert.equal(n,manifest.find((m:{id:string})=>m.id===c.id).triangles);
  assert.equal(loads.get(c.id),1);
  console.log(c.id,n,"Tris; real GLB loader, yaw, position, fallback and lifecycle pass");
}
v.sync({});
for(const c of cases)assert.equal(scene.getTransformNodeByName(c.name)?.isEnabled(),false);
v.dispose();assert.equal(scene.meshes.length,0);eng.dispose();
