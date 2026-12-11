/** Bundle for Node with esbuild; tests actual game GLBs with the Babylon loader.
 * Tests lifecycle and transforms without claiming GPU/browser rendering coverage. */
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {resolve} from "node:path";
import {NullEngine} from "@babylonjs/core/Engines/nullEngine";
import {Scene} from "@babylonjs/core/scene";
import {Observable} from "@babylonjs/core/Misc/observable";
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
scene._loadFile=(file,ok,_progress,_offline,ab)=>{
 const req={onCompleteObservable:new Observable<any>(),abort(){}};
 void pause.then(async()=>{
  const url=new URL(String(file),origin);
  assert.equal(url.origin,origin);
  const match=/^\/town-buildings\/([a-z0-9_-]+)\.glb$/.exec(url.pathname);
  assert(match&&pioneerStaticModels.includes(match[1]),url.href);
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
for(let i=0;i<200&&cases.some(c=>!scene.getTransformNodeByName(c.name));i++)await new Promise(r=>setTimeout(r,15));
for(const c of cases)assert.equal(scene.getTransformNodeByName(c.name)?.isEnabled(),false);
v.sync(group);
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
