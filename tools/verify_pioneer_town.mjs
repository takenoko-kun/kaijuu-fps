import assert from "node:assert/strict";
import {readFileSync,writeFileSync} from "node:fs";
import {compileFunction} from "node:vm";
import ts from "typescript";
import {source,world} from "./read_world_geometry.mjs";
import {pioneerBuildings,pioneerResidents,pioneerGrade,townFallbackShape} from "../src/world/pioneer-town.js";

const {HOME,CHUNK,GEO,heightAt,pathInfo,generateChunk}=world;
const cx=Math.floor(HOME.x/CHUNK),cz=Math.floor(HOME.z/CHUNK);
const chunk=generateChunk(cx,cz),boxes=chunk.boxes.filter(b=>b.town);
const loadedMeshes=Object.entries(chunk.g);
for(const [k,objects] of loadedMeshes){
  if(k.startsWith("pioneer-npc:")||k.startsWith("town-building:"))continue;
  assert(GEO[townFallbackShape(k)]&&GEO[townFallbackShape(k)].length%33===0,"Missing/invalid geometry "+k);
  assert(objects.every(b=>b.m.every(Number.isFinite)&&b.c.every(Number.isFinite)),k);
}
const ids=new Set(boxes.map(b=>b.structure).filter(Boolean));
assert(pioneerBuildings.every(([id])=>ids.has(id)));
assert.equal(pioneerBuildings.length,23);
assert.equal(new Set(pioneerBuildings.map(([,kind])=>kind)).size,8);
for(const type of ["townHip","townTin","townCanvas","townLean","townArch","townTank","townCap"]){
  const has=(items)=>Object.entries(items).some(([k,instances])=>townFallbackShape(k)===type&&instances.length);
  assert(has(chunk.g),type);
  assert(has(chunk.far),type+" absent at binned distance");
}
const g=chunk.g["town-building:repair"],f=chunk.far["town-building:repair"];
assert.equal(g?.length,1);assert.equal(f?.length,1);
const repair=pioneerBuildings.find(([id])=>id==="repair");
assert.deepEqual(Array.from(g[0].m.slice(12,15)),[HOME.x+repair[2],heightAt(HOME.x+repair[2],HOME.z+repair[3]),HOME.z+repair[3]]);
assert(chunk.g["town-fallback:repair:metal"].length>11);
const nearCount=Object.values(chunk.g).reduce((a,b)=>a+b.length,0);
const farCount=Object.values(chunk.far).reduce((a,b)=>a+b.length,0);
const tris=(g)=>Object.entries(g).reduce((a,[k,b])=>a+b.length*(GEO[townFallbackShape(k)]?.length??0)/33,0);
assert(nearCount<4200&&farCount<1500,JSON.stringify({nearCount,farCount}));
const ast=ts.createSourceFile("runtime.js",source,ts.ScriptTarget.Latest,true,ts.ScriptKind.JS);
const collisionSrc=ast.statements.find(s=>ts.isFunctionDeclaration(s)&&s.name?.text==="collision").getText(ast);
const collide=compileFunction(collisionSrc+"\nreturn collision;",["obstacles"])(boxes);
const open=(x,z,rad=.35)=>!collide(HOME.x+x,HOME.z+z,heightAt(HOME.x+x,HOME.z+z),rad);
const rp=(u,v)=>[repair[2]+v,repair[3]-u];
assert(open(...rp(-4.2,10.4))&&open(...rp(-4.2,7.1))&&open(...rp(-4.2,-2.8)),"Open garage access must remain traversable");
assert(!open(...rp(8.7,2))&&!open(...rp(-13.05,0))&&!open(...rp(-8,-.10)),"Office, garage wall and lift must have collisions");
const clinic=pioneerBuildings.find(([id])=>id==="clinic");
const clinicMarker=chunk.g["town-building:clinic"];
assert.equal(clinicMarker?.length,1);
assert.equal(chunk.far["town-building:clinic"]?.length,1);
assert.equal(chunk.g["town-fallback:clinic:townArch"]?.length,3);
assert.deepEqual(Array.from(clinicMarker[0].m.slice(12,15)),[HOME.x+clinic[2],heightAt(HOME.x+clinic[2],HOME.z+clinic[3]),HOME.z+clinic[3]]);
const cl=(u,v)=>[clinic[2]-v,clinic[3]+u];
for(const v of [12,10,8.25,6.4,5.5,4.45])assert(open(...cl(1.23,v)),"Clinic portal and steps remain traversable v="+v);
for(const [u,v] of [[1.23,3.35],[-10.6,8.15],[-8.08,6.72],[11.10,8.98],[8.18,6.87],[8,5.5]])
  assert(!open(...cl(u,v)),"Player must not walk through clinic furniture/structure "+[u,v]);
const forge=pioneerBuildings.find(([id])=>id==="forge");
const forgeMarker=chunk.g["town-building:forge"];
assert.equal(forgeMarker?.length,1);
assert.equal(chunk.far["town-building:forge"]?.length,1);
assert(chunk.g["town-fallback:forge:townForgeWall"].length===1);
assert.deepEqual(Array.from(forgeMarker[0].m.slice(12,15)),[HOME.x+forge[2],heightAt(HOME.x+forge[2],HOME.z+forge[3]),HOME.z+forge[3]]);
const fg=(u,v)=>[forge[2]+v,forge[3]-u];
for(const v of [11,9,7,5.4,3.2,1.5,-3.1,-6])assert(open(...fg(.18,v)),"Forge bay and recessed entrance remain traversable v="+v);
for(const [u,v] of [[.18,-6.91],[-6.28,7.16],[7.9,4.48],[-4.37,5.59],[-8.94,6.17],[7,2]])
  assert(!open(...fg(u,v)),"Forge walls and work props must stay solid "+[u,v]);
const market=pioneerBuildings.find(([id])=>id==="market");
const marketMarker=chunk.g["town-building:market"];
assert.equal(marketMarker?.length,1);
assert.equal(chunk.far["town-building:market"]?.length,1);
assert.equal(chunk.g["town-fallback:market:townMarketArch"]?.length,2);
assert.deepEqual(Array.from(marketMarker[0].m.slice(12,15)),[HOME.x+market[2],heightAt(HOME.x+market[2],HOME.z+market[3]),HOME.z+market[3]]);
const mk=(u,v)=>[market[2]-v,market[3]+u];
for(const u of [-.50,0,.50])for(let v=-10;v<=10;v+=.25)
  assert(open(...mk(u,v)), "Market covered alley must remain walkable "+[u,v]);
for(const [u,v] of [[-2.4,6.76],[2.4,-6.94],[-4.82,5.60],[9.26,4.72],[9.17,-6.99],[-8.72,1.20],[7.15,5.73],[11.42,-1.65],[-6.9,-5.22]])
  assert(!open(...mk(u,v)), "Player must not walk through market structure/furnishings "+[u,v]);
const radio=pioneerBuildings.find(([id])=>id==="radio");
const radioMarker=chunk.g["town-building:radio"];
assert.equal(radioMarker?.length,1);
assert.equal(chunk.far["town-building:radio"]?.length,1);
assert.equal(chunk.g["town-fallback:radio:townRadioDish"]?.length,1);
assert.deepEqual(Array.from(radioMarker[0].m.slice(12,15)),[HOME.x+radio[2],heightAt(HOME.x+radio[2],HOME.z+radio[3]),HOME.z+radio[3]]);
const rd=(u,v)=>[radio[2]+u,radio[3]+v];
for(const v of [7.3,6.2,5.65,4.91,4.3,3.08])
  assert(open(...rd(-.81,v)),"Radio steps and vestibule must remain walkable "+v);
for(const [u,v] of [[-.81,2.59],[-4.12,0],[3.35,0],[3.43,4.89],[.75,4.91],[-4.56,4.88]])
  assert(!open(...rd(u,v)), "Player must not walk through service door or radio structure "+[u,v]);
assert(boxes.some(b=>b.structure==="radio-mast"&&b.x===HOME.x&&b.z===HOME.z-7),
  "Central tower remains separate from the new radio station");
const outfit=pioneerBuildings.find(([id])=>id==="outfit");
const outfitMarker=chunk.g["town-building:outfit"];
assert.equal(outfitMarker?.length,1);
assert.equal(chunk.far["town-building:outfit"]?.length,1);
assert.equal(chunk.g["town-fallback:outfit:townTin"]?.length,2,"Two separate gables are visible");
assert.deepEqual(Array.from(outfitMarker[0].m.slice(12,15)),[HOME.x+outfit[2],heightAt(HOME.x+outfit[2],HOME.z+outfit[3]),HOME.z+outfit[3]]);
const ot=(u,v)=>[outfit[2]+u,outfit[3]+v];
for(const u of [-.23,.37,.93])for(let v=2.10;v<=9.25;v+=.15)
  assert(open(...ot(u,v)), "Outfitter passage must be clear: "+[u,v]);
for(const [u,v] of [[.37,1.51],[-3.72,0],[4.69,0],[3.10,4.88],[2.00,6.36],[-1.09,4.48]])
  assert(!open(...ot(u,v)), "Player must not walk through outfitter structures: "+[u,v]);
const spawn=[0,4];
assert(open(...spawn), "Home spawn collides");
const modelIds=JSON.parse(readFileSync(new URL("../data/pioneer-residents.json",import.meta.url),"utf8")).map(f=>f.id);
assert.deepEqual(pioneerResidents.map(v=>v[2]),modelIds);
for(const [i,[x,z,id]] of pioneerResidents.entries()){
  assert(open(x,z,.22),"Resident "+i+" is in a footprint: "+JSON.stringify([x,z]));
  const key="pioneer-npc:"+id;
  assert.equal(chunk.g[key]?.length,1);
  assert.equal(chunk.far[key]?.length,1);
  const a=chunk.g[key][0].m;
  assert.deepEqual([a[12],a[13],a[14]],[HOME.x+x,heightAt(HOME.x+x,HOME.z+z),HOME.z+z]);
}

// Traverse using the legacy runtime's actual standing collision predicate and
// final ground height. 1m samples include all main and side exits from Home.
const X=134,Z=113,W=X*2+1,H=Z*2+1,idx=(x,z)=>(z+Z)*W+(x+X);
const visited=new Uint8Array(W*H),pending=[spawn];visited[idx(...spawn)]=1;
for(let head=0;head<pending.length;head++){
  const [x,z]=pending[head],h=heightAt(HOME.x+x,HOME.z+z);
  for(const [dx,dz] of [[-1,0],[1,0],[0,1],[0,-1]]){
    const a=x+dx,b=z+dz,k=idx(a,b);
    if(Math.abs(a)>X||Math.abs(b)>Z||visited[k]||!open(a,b))continue;
    if(Math.abs(heightAt(HOME.x+a,HOME.z+b)-h)>.65)continue;
    visited[k]=1;pending.push([a,b]);
  }
}
const places=[[0,-104],[0,105],[-123,26],[127,-40],[-74,49],[68,-42],[-27,25],[27,-37],[26,37],[-43,-39],[27,-68]];
for(const [x,z] of places)assert(visited[idx(x,z)],"Route from spawn not connected: "+JSON.stringify([x,z]));
for(let x=-107;x<=107;x++)assert(open(x,4,.55),"Blocked east-west lane beside the kiosk x="+x);
for(let z=-99;z<=94;z++)if(z<-10||z>5)assert(open(0,z,.55),"Blocked north-south lane z="+z);
for(const b of boxes)assert(b.y> -2&&b.h>0&&Math.abs(b.x-HOME.x)<125&&Math.abs(b.z-HOME.z)<115,"Invalid town collision box");
for(const [cx2,cz2] of [[cx-1,cz],[cx+1,cz],[cx,cz-1],[cx,cz+1]]){
  assert(!generateChunk(cx2,cz2).boxes.some(b=>b.town),"Town duplicated in a neighbor chunk");
}
assert.equal(pioneerGrade(HOME.x+145,HOME.z,29,HOME),29);
console.log(JSON.stringify({buildings:pioneerBuildings.length,nearCount,farCount,nearTriangles:tris(chunk.g),farTriangles:tris(chunk.far),collisionBoxes:boxes.length,
  connectedTargets:places,visitableSamples:pending.length,entranceWest:pathInfo(HOME.x-110,HOME.z+25)?.d,entranceEast:pathInfo(HOME.x+117,HOME.z-37)?.d},null,2));
if(process.argv[2]){
  const objects={};
  for(let z=cz-1;z<=cz+1;z++)for(let x=cx-1;x<=cx+1;x++){
    const c=generateChunk(x,z);
    for(const [key,b] of Object.entries(c.g)){
      if(key==="shadow"||key.startsWith("pioneer-npc:")||key.startsWith("town-building:"))continue; // Blender creates lighting shadows itself.
      const cut=b.filter(v=>Math.abs(v.m[12]-HOME.x)<154&&Math.abs(v.m[14]-HOME.z)<122);
      if(cut.length)(objects[townFallbackShape(key)]??=[]).push(...cut);
    }
  }
  const grid=2,range=[-148,-120,148,120],height=[];
  for(let z=range[1];z<=range[3];z+=grid)for(let x=range[0];x<=range[2];x+=grid)height.push(heightAt(HOME.x+x,HOME.z+z));
  writeFileSync(process.argv[2],JSON.stringify({home:HOME,objects,grid,range,height,
     geo:Object.fromEntries(Object.keys(objects).map(k=>[k,Array.from(GEO[k])]))}));
}
