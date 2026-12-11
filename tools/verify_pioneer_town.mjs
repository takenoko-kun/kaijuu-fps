import assert from "node:assert/strict";
import {readFileSync,writeFileSync} from "node:fs";
import {compileFunction} from "node:vm";
import ts from "typescript";
import {source,world} from "./read_world_geometry.mjs";
import {pioneerBuildings,pioneerMonument,pioneerResidents,pioneerGrade,townFallbackShape} from "../src/world/pioneer-town.js";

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
assert(!boxes.some(b=>b.structure==="radio-mast"||b.structure==="supply"),"No obsolete mast or kiosk blockers");
const monKey="town-building:"+pioneerMonument.id,monPrefix="town-fallback:"+pioneerMonument.id+":";
const monG=chunk.g[monKey],monF=chunk.far[monKey];
assert.equal(monG?.length,1);assert.equal(monF?.length,1);
assert.deepEqual(Array.from(monG[0].m),Array.from(monF[0].m));
const monX=HOME.x+pioneerMonument.x,monZ=HOME.z+pioneerMonument.z;
assert.deepEqual(Array.from(monG[0].m.slice(12,15)),[monX,heightAt(monX,monZ)+.11,monZ]);
for(const k of ["pioneerHornBase","pioneerHornArch","pioneerHornSculpture"])
  assert.equal(chunk.far[monPrefix+k]?.length,1,"Visible substitute shape during load");
for(const [x,z] of [[0,0],[2.2,0],[-2.2,0],[0,3.11],[0,-3.11]])
  assert(!open(x+pioneerMonument.x,z+pioneerMonument.z),"Sculpture base must be solid");
assert(open(0,-7),"The former mast footprint reopens for foot traffic");
for(const x of [-4.35,4.35])for(let z=-8;z<=4;z+=.20)
  assert(open(x,z,.32),"Walk both sides of the monument: "+[x,z]);
// Test the actual load/recovery routine with old saved positions, without writing a save.
const recoverSrc=ast.statements.find(s=>ts.isFunctionDeclaration(s)&&s.name?.text==="recoverBlockedStart").getText(ast);
function recoverAt(x,z){
  const P={x:HOME.x+x,z:HOME.z+z,y:heightAt(HOME.x+x,HOME.z+z),vx:1,vz:1,vy:0};
  let refreshes=0;
  const run=compileFunction(recoverSrc+";return recoverBlockedStart;",
    ["P","collision","obstacles","pioneerMonument","HOME","zoneAt","heightAt","updateWorld"])(
      P,collide,boxes,pioneerMonument,HOME,()=>({x:448,z:448}),heightAt,()=>refreshes++);
  run();return [P.x,P.z,refreshes];
}
assert.deepEqual(recoverAt(0,-4.2),[HOME.x,HOME.z+4,1]);
assert.deepEqual(recoverAt(0,4),[HOME.x,HOME.z+4,0]);
assert.deepEqual(recoverAt(0,-7),[HOME.x,HOME.z-7,0]);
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
const grain=pioneerBuildings.find(([id])=>id==="grain");
const grainMarker=chunk.g["town-building:grain"];
assert.equal(grainMarker?.length,1);
assert.equal(chunk.far["town-building:grain"]?.length,1);
assert.equal(chunk.g["town-fallback:grain:townTin"]?.length,2,"Raised roof ventilation is visible");
const gx=HOME.x+grain[2],gz=HOME.z+grain[3],gy=heightAt(gx,gz);
assert.deepEqual(Array.from(grainMarker[0].m.slice(12,15)),[gx,gy,gz]);
const floorSrc=ast.statements.find(s=>ts.isFunctionDeclaration(s)&&s.name?.text==="floorAt").getText(ast);
const floor=compileFunction(floorSrc+"\nreturn floorAt;",["obstacles","heightAt"])(boxes,heightAt);
for(const u of [-.62,.23,1.05]){
  let y=heightAt(gx+u,gz+9.15), before=y;
  for(let v=9.15;v>=-.20;v-=.055){
    assert(!collide(gx+u,gz+v,y,.30),"Grain ramp traversal dead end "+[u,v,y-gy]);
    const next=floor(gx+u,gz+v,y+.22);
    assert(Math.abs(next-y)<.24,"Grain ramp forms abrupt climb "+[u,v,y-gy,next-gy]);y=next;
  }
  assert(y-before>.80&&Math.abs(y-gy-.92)<1e-5,"Player stands on elevated floor");
  for(let v=-.10;v<=9.10;v+=.052){
    assert(!collide(gx+u,gz+v,y,.30),"Grain ramp exit blocked "+[u,v,y-gy]);
    y=floor(gx+u,gz+v,y+.22);
  }
  assert(Math.abs(y-heightAt(gx+u,gz+9.10))<.01,"Return to terrain");
}
for(const [u,v,b] of [[-5.26,-3.92,0],[5.47,0,.92],[-3.09,2.48,.92],[3.5,4.4,.92],[.23,-4.38,.92]])
  assert(collide(gx+u,gz+v,gy+b,.31),"Solid grain structure or sacks must block movement "+[u,v]);
const westStore=pioneerBuildings.find(([id])=>id==="storewest");
const wsKey="town-building:storewest",wsPrefix="town-fallback:storewest:";
assert.equal(westStore[7],Math.PI/2);
assert.equal(chunk.g[wsKey]?.length,1);
assert.equal(chunk.far[wsKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[wsKey][0].m),Array.from(chunk.far[wsKey][0].m));
const wsX=HOME.x+westStore[2],wsZ=HOME.z+westStore[3],wsY=heightAt(wsX,wsZ);
assert.deepEqual(Array.from(chunk.g[wsKey][0].m.slice(12,15)),[wsX,wsY,wsZ]);
assert.equal(chunk.far[wsPrefix+"townTin"]?.length,1,"Keep the main slate roof at distance");
assert.equal(chunk.far[wsPrefix+"townTank"],undefined,"Do not show individual shelf props at distance");
assert(chunk.g[wsPrefix+"townTank"]?.length>=6,"Stock is visible close up");
const westStoreFar=Object.entries(chunk.far).filter(([k])=>k===wsKey||k.startsWith(wsPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(westStoreFar<=29,"West shop must not exceed its predecessor's distant instance count: "+westStoreFar);
for(const u of [2.94,3.73,4.52]){
  let y=heightAt(wsX+9.10,wsZ-u);
  for(let v=9.10;v>=1.95;v-=.06){
    assert(!collide(wsX+v,wsZ-u,y,.30),"West shop doorway is blocked "+[u,v,y-wsY]);
    const next=floor(wsX+v,wsZ-u,y+.22);
    assert(Math.abs(next-y)<=.14,"Unnatural step at doorstep "+[u,v,y-wsY,next-wsY]);
    y=next;
  }
  assert(Math.abs(y-wsY-.073)<1e-5,"Player stands on the shop floor");
  for(let v=1.96;v<=9.10;v+=.07){
    assert(!collide(wsX+v,wsZ-u,y,.30),"West shop exit is blocked "+[u,v,y-wsY]);
    y=floor(wsX+v,wsZ-u,y+.22);
  }
}
for(const [u,v] of [[3.73,1.38],[-2.27,5.36],[-2.31,3.62],[6.78,-.40],[-6.78,-1],[.60,-5.65],[1.71,2.46]])
  assert(collide(wsX+v,wsZ-u,wsY+.073,.31),"Shop wall or display props must stay solid "+[u,v]);
const worker=pioneerBuildings.find(([id])=>id==="westworker");
const workKey="town-building:westworker",workPrefix="town-fallback:westworker:";
const wX=HOME.x+worker[2],wZ=HOME.z+worker[3],wY=heightAt(wX,wZ);
assert.equal(worker[7],Math.PI/2);
assert.equal(chunk.g[workKey]?.length,1);
assert.equal(chunk.far[workKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[workKey][0].m),Array.from(chunk.far[workKey][0].m));
assert.deepEqual(Array.from(chunk.g[workKey][0].m.slice(12,15)),[wX,wY,wZ]);
assert.equal(chunk.far[workPrefix+"townWorkerRoof"]?.length,1,"Keep the descending roof silhouette");
assert.equal(chunk.far[workPrefix+"bush"],undefined,"Planter foliage is near-only");
const workerFar=Object.entries(chunk.far).filter(([k])=>k===workKey||k.startsWith(workPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(workerFar<=24,"Home must not exceed previous far contributions: "+workerFar);
for(const u of [-3.86,-3.20,-2.54]){
  let y=heightAt(wX+6.77,wZ-u);
  for(let v=6.77;v>=3.90;v-=.06){
    assert(!collide(wX+v,wZ-u,y,.30),"Mechanics' porch is blocked "+[u,v,y-wY]);
    const next=floor(wX+v,wZ-u,y+.22);
    assert(Math.abs(next-y)<=.14,"Mechanics' porch has an unnatural step "+[u,v,y-wY,next-wY]);y=next;
  }
  assert(Math.abs(y-wY-.1075)<1e-5,"Feet must stay on the porch floor");
  for(let v=3.90;v<=6.76;v+=.067){
    assert(!collide(wX+v,wZ-u,y,.30),"Mechanics' porch exit is blocked "+[u,v,y-wY]);
    y=floor(wX+v,wZ-u,y+.22);
  }
}
for(const [u,v] of [[-3.16,3.40],[-5.65,4.44],[-.24,4.44],[-4.94,4.04],[-1.10,3.90],[3.29,4.49],[5.68,2.1],[-5.67,-1.1]])
  assert(collide(wX+v,wZ-u,wY+.1075,.31),"House wall, closed door and large props must stay solid "+[u,v]);
const cottage=pioneerBuildings.find(([id])=>id==="westhouse");
const homeKey="town-building:westhouse",homePrefix="town-fallback:westhouse:";
const cX=HOME.x+cottage[2],cZ=HOME.z+cottage[3],cY=heightAt(cX,cZ);
assert.equal(cottage[7],Math.PI/2);
assert.equal(chunk.g[homeKey]?.length,1);
assert.equal(chunk.far[homeKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[homeKey][0].m),Array.from(chunk.far[homeKey][0].m));
assert.deepEqual(Array.from(chunk.g[homeKey][0].m.slice(12,15)),[cX,cY,cZ]);
assert.equal(chunk.far[homePrefix+"townHip"]?.length,1,"Preserve the four-sided hip roof at distance");
assert.equal(chunk.far[homePrefix+"glass"]?.length,3,"The bay has three visible facets");
assert.equal(chunk.far[homePrefix+"bush"],undefined,"Flowers are a near-only detail");
const cottageFar=Object.entries(chunk.far).filter(([k])=>k===homeKey||k.startsWith(homePrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(cottageFar<=27,"The cottage must not exceed its prior distant budget: "+cottageFar);
for(const u of [1.38,2.14,2.91]){
  let y=heightAt(cX+6.76,cZ-u),steps=new Set();
  for(let v=6.76;v>=3.75;v-=.045){
    assert(!collide(cX+v,cZ-u,y,.30),"West Lane cottage porch is obstructed "+[u,v,y-cY]);
    const next=floor(cX+v,cZ-u,y+.22);
    assert(Math.abs(y-next)<.22,"West Lane cottage tread rises too far "+[u,v,y-cY,next-cY]);
    y=next;steps.add(Math.round((y-cY)*10000));
  }
  assert(steps.has(1820)&&steps.has(3845),"Cross both the real tread and stone porch "+u);
  for(let v=3.75;v<=6.75;v+=.052){
    assert(!collide(cX+v,cZ-u,y,.30),"West Lane cottage porch exit is obstructed "+[u,v,y-cY]);
    const next=floor(cX+v,cZ-u,y+.22);
    assert(Math.abs(y-next)<.22,"West Lane cottage exit drops too far "+[u,v]);y=next;
  }
}
for(const [u,v] of [[2.38,3.22],[.55,4.88],[5.58,4.88],[4.37,3.96],[-3.235,5.17],[-.79,5.00],[5.34,-4.99],[5.78,1.48]])
  assert(collide(cX+v,cZ-u,cY+.3845,.30),"West Lane cottage wall or fixed item must block walking "+[u,v]);
const shed=pioneerBuildings.find(([id])=>id==="weststore");
const shedKey="town-building:weststore",shedPrefix="town-fallback:weststore:";
const sX=HOME.x+shed[2],sZ=HOME.z+shed[3],sY=heightAt(sX,sZ);
assert.equal(shed[7],Math.PI/2);
assert.equal(chunk.g[shedKey]?.length,1);assert.equal(chunk.far[shedKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[shedKey][0].m),Array.from(chunk.far[shedKey][0].m));
assert.deepEqual(Array.from(chunk.g[shedKey][0].m.slice(12,15)),[sX,sY,sZ]);
assert.equal(chunk.far[shedPrefix+"townSupplyRoof"]?.length,1,"Keep the shed’s single sloping roof");
assert.equal(chunk.far[shedPrefix+"townTank"],undefined,"Barrels are near-only");
const shedFar=Object.entries(chunk.far).filter(([k])=>k===shedKey||k.startsWith(shedPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(shedFar<=18,"Shed exceeds its prior distant budget "+shedFar);
for(const u of [-1.25,0,1.25]){
  let y=heightAt(sX+7.06,sZ-u);
  for(let v=7.06;v>=-2.82;v-=.049){
    assert(!collide(sX+v,sZ-u,y,.30),"Shed bay is obstructed "+[u,v,y-sY]);
    const next=floor(sX+v,sZ-u,y+.22);
    assert(Math.abs(y-next)<.22,"Unexpected loading floor step "+[u,v,y-sY,next-sY]);
    y=next;
  }
  assert(Math.abs(y-sY-.10)<1e-5,"Stand on real shed floor "+u);
  for(let v=-2.82;v<=7.08;v+=.055){
    assert(!collide(sX+v,sZ-u,y,.30),"Shed exit is obstructed "+[u,v,y-sY]);
    y=floor(sX+v,sZ-u,y+.22);
  }
  assert(Math.abs(y-heightAt(sX+7.08,sZ-u))<.012,"Exit onto the road");
}
for(const [u,v] of [[0,-4.24],[6.23,0],[-6.23,1.5],[5.03,4.24],[-3.77,4.26],[-4.68,-1.4],[4.68,2.5],[-2.96,3.25],[3.0,3.30],[5.45,4.70],[-5.62,4.76]])
  assert(collide(sX+v,sZ-u,sY+.10,.30),"Shed wall, pallet, barrel or rack must block walking "+[u,v]);
const stock=pioneerBuildings.find(([id])=>id==="weststock");
const stockKey="town-building:weststock",stockPrefix="town-fallback:weststock:";
const rX=HOME.x+stock[2],rZ=HOME.z+stock[3],rY=heightAt(rX,rZ);
assert.equal(stock[7],Math.PI/2);
assert.equal(chunk.g[stockKey]?.length,1);assert.equal(chunk.far[stockKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[stockKey][0].m),Array.from(chunk.far[stockKey][0].m));
assert.deepEqual(Array.from(chunk.g[stockKey][0].m.slice(12,15)),[rX,rY,rZ]);
assert.equal(chunk.far[stockPrefix+"townTin"]?.length,2,"Retain the steep ridge and its vent in the far view");
const stockFar=Object.entries(chunk.far).filter(([k])=>k===stockKey||k.startsWith(stockPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(stockFar<=20,"Receiving hall far proxy budget: "+stockFar);
for(const u of [.82,1.79,2.72]){
  let y=heightAt(rX+7.01,rZ-u),levels=new Set();
  for(let v=7.01;v>=-3.42;v-=.044){
    assert(!collide(rX+v,rZ-u,y,.30),"Stockroom entrance clips "+[u,v,y-rY]);
    const t=floor(rX+v,rZ-u,y+.22);
    assert(Math.abs(y-t)<.22,"Stockroom platform step too tall "+[u,v,y-rY,t-rY]);
    y=t;levels.add(Math.round((y-rY)*1000));
  }
  assert(levels.has(75)&&levels.has(110),"Cross the tread and loading deck "+u);
  for(let v=-3.42;v<=7.06;v+=.049){
    assert(!collide(rX+v,rZ-u,y,.30),"Stockroom exit clips "+[u,v,y-rY]);
    y=floor(rX+v,rZ-u,y+.22);
  }
  assert(Math.abs(y-heightAt(rX+7.06,rZ-u))<.012,"Return to the street");
}
for(const [u,v] of [[-1.02,4.55],[4.79,4.56],[.18,4.32],[3.57,4.32],[-5.18,4.14],[-4.79,3.24],[-3.006,4.66],[6.245,-1.6],[0,-4.37],[5.04,-1.04],[-.62,-3.0]])
  assert(collide(rX+v,rZ-u,rY+.11,.30),"Stockroom solid structure or cargo must block walking "+[u,v]);
const shop=pioneerBuildings.find(([id])=>id==="woodshop");
const shopKey="town-building:woodshop",shopPrefix="town-fallback:woodshop:";
const jX=HOME.x+shop[2],jZ=HOME.z+shop[3],jY=heightAt(jX,jZ);
assert.equal(shop[7],Math.PI);
assert.equal(chunk.g[shopKey]?.length,1);assert.equal(chunk.far[shopKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[shopKey][0].m),Array.from(chunk.far[shopKey][0].m));
assert.deepEqual(Array.from(chunk.g[shopKey][0].m.slice(12,15)),[jX,jY,jZ]);
assert.equal(chunk.far[shopPrefix+"townJoineryRoof"]?.length,1,"Keep the sloping saltbox silhouette");
const joineryFar=Object.entries(chunk.far).filter(([k])=>k===shopKey||k.startsWith(shopPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(joineryFar<=22,"Joinery far budget: "+joineryFar);
for(const u of [.71,1.61,2.62]){
  let y=heightAt(jX-u,jZ-7.22),hasDeck=false;
  for(let v=7.22;v>=-7.19;v-=.041){
    assert(!collide(jX-u,jZ-v,y,.30),"Joinery bay passage obstructed "+[u,v,y-jY]);
    const t=floor(jX-u,jZ-v,y+.22);
    assert(Math.abs(y-t)<.22,"Joinery floor step is too tall "+[u,v,y-jY,t-jY]);
    y=t;if(Math.abs(y-jY-.08)<1e-5)hasDeck=true;
  }
  assert(hasDeck,"Walk across the actual joinery floor");
  for(let v=-7.19;v<=7.22;v+=.050){
    assert(!collide(jX-u,jZ-v,y,.30),"Joinery passage obstructed on return "+[u,v,y-jY]);
    y=floor(jX-u,jZ-v,y+.22);
  }
  assert(Math.abs(y-heightAt(jX-u,jZ-7.22))<.011,"Return to the street");
}
for(const [u,v] of [[-4,1],[-3.86,-4.92],[-1.62,0],[5.689,4.756],[-.963,2.241],[4.279,3.26],[5.804,.22],[-1.06,4.11],[4.87,-2.75]])
  assert(collide(jX-u,jZ-v,jY+.08,.31),"Woodshop building or large prop must block "+[u,v]);
const rent=pioneerBuildings.find(([id])=>id==="rent");
const rentKey="town-building:rent",rentPrefix="town-fallback:rent:";
const hX=HOME.x+rent[2],hZ=HOME.z+rent[3],hY=heightAt(hX,hZ);
assert.equal(rent[7],Math.PI);
assert.equal(chunk.g[rentKey]?.length,1);assert.equal(chunk.far[rentKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[rentKey][0].m),Array.from(chunk.far[rentKey][0].m));
assert.deepEqual(Array.from(chunk.g[rentKey][0].m.slice(12,15)),[hX,hY,hZ]);
assert.equal(chunk.far[rentPrefix+"townRentRoof"]?.length,1,"The red gable and low awning remain visible from a distance");
assert.equal(chunk.far[rentPrefix+"townRentGallery"]?.length,1,"The shared upper gallery remains visible from a distance");
const rentFar=Object.entries(chunk.far).filter(([k])=>k===rentKey||k.startsWith(rentPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(rentFar<=21,"Boarding house far budget: "+rentFar);
for(const u of [-5.15,-1.92,1.75,4.51]){
  let y=heightAt(hX-u,hZ-6.30);
  for(let v=6.30;v>=3.64;v-=.04){
    assert(!collide(hX-u,hZ-v,y,.30),"Boarding house street-to-porch blocked "+[u,v,y-hY]);
    const t=floor(hX-u,hZ-v,y+.22);
    assert(Math.abs(y-t)<.22,"Boarding house porch has an unnatural step "+[u,v,y-hY,t-hY]);y=t;
  }
  assert(Math.abs(y-hY-.16)<1e-5,"The player stands on the porch boards, not below them");
  for(let v=3.65;v<=6.31;v+=.04){
    assert(!collide(hX-u,hZ-v,y,.30),"Returning to the street from the porch blocked "+[u,v,y-hY]);
    y=floor(hX-u,hZ-v,y+.22);
  }
  assert(Math.abs(y-heightAt(hX-u,hZ-6.31))<.012,"Return to the street");
}
for(const v of [3.28,3.75])for(let u=-6.60;u<=5.34;u+=.061)
  assert(!collide(hX-u,hZ-v,hY+.16,.30),"The shared porch is continuous "+[u,v]);
for(const [u,v] of [[-.43,4.55],[0,-1.55],[-5.966,1.99],[6.52,4.99],[6.52,3.20],[-6.56,2.44],[.05,2.27]])
  assert(collide(hX-u,hZ-v,hY+.16,.30),"Rooms, gate, bench and luggage must be solid "+[u,v]);
const tailor=pioneerBuildings.find(([id])=>id==="tailor");
const tailorKey="town-building:tailor",tailorPrefix="town-fallback:tailor:";
const tX=HOME.x+tailor[2],tZ=HOME.z+tailor[3],tY=heightAt(tX,tZ);
assert.equal(tailor[7],Math.PI);
assert.equal(chunk.g[tailorKey]?.length,1);assert.equal(chunk.far[tailorKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[tailorKey][0].m),Array.from(chunk.far[tailorKey][0].m));
assert.deepEqual(Array.from(chunk.g[tailorKey][0].m.slice(12,15)),[tX,tY,tZ]);
for(const k of ["townTailorRoof","townTailorAwning","townTailorBay","townTailorSign"])
  assert.equal(chunk.far[tailorPrefix+k]?.length,1,"Tailor silhouette must retain "+k);
const tailorFar=Object.entries(chunk.far).filter(([k])=>k===tailorKey||k.startsWith(tailorPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(tailorFar<=22,"Tailor far budget: "+tailorFar);
for(const u of [-.73,.04,.72]){
  let y=heightAt(tX-u,tZ-6.55);
  let reachedStep=false;
  for(let v=6.55;v>=1.42;v-=.024){
    assert(!collide(tX-u,tZ-v,y,.30),"Tailor alcove is blocked "+[u,v,y-tY]);
    const next=floor(tX-u,tZ-v,y+.22);
    assert(Math.abs(next-y)<.19,"Tailor threshold step should be small "+[u,v,next-y]);
    y=next;
    if(Math.abs(y-tY-.072)<1e-5)reachedStep=true;
  }
  assert(reachedStep&&Math.abs(y-tY-.134)<1e-5,"The stone step and alcove deck support the player");
  for(let v=1.43;v<=6.55;v+=.038){
    assert(!collide(tX-u,tZ-v,y,.30),"Tailor path back to the street is blocked "+[u,v,y-tY]);
    y=floor(tX-u,tZ-v,y+.22);
  }
  assert(Math.abs(y-heightAt(tX-u,tZ-6.55))<.011);
}
for(const [u,v] of [[0,.72],[-1.429,2.62],[-4.1,4.31],[4.1,3.30],[5.12,3.51],[6.6,.38],[-6.52,-.95]])
  assert(collide(tX-u,tZ-v,tY+.134,.30),"Tailor solid wall, bay, counter or column "+[u,v]);
const hom=pioneerBuildings.find(([id])=>id==="worker");
const homeKey2="town-building:worker",homePrefix2="town-fallback:worker:";
const mhX=HOME.x+hom[2],mhZ=HOME.z+hom[3],mhY=heightAt(mhX,mhZ);
assert.equal(hom[7],Math.PI);
assert.equal(chunk.g[homeKey2]?.length,1);
assert.equal(chunk.far[homeKey2]?.length,1);
assert.deepEqual(Array.from(chunk.g[homeKey2][0].m),Array.from(chunk.far[homeKey2][0].m));
assert.deepEqual(Array.from(chunk.g[homeKey2][0].m.slice(12,15)),[mhX,mhY,mhZ]);
for(const k of ["townMarketHomeRoof","townMarketHomeGables"])
  assert.equal(chunk.far[homePrefix2+k]?.length,1,"Keep the residential cross-gable at a distance");
const marketHomeFar=Object.entries(chunk.far).filter(([k])=>k===homeKey2||k.startsWith(homePrefix2)).reduce((n,[,objects])=>n+objects.length,0);
assert(marketHomeFar<=24,"Market home far budget: "+marketHomeFar);
for(const u of [.21,.72,1.19]){
  let y=heightAt(mhX-u,mhZ-6.82),seen=new Set();
  for(let v=6.82;v>=4.055;v-=.024){
    assert(!collide(mhX-u,mhZ-v,y,.30),"Market Lane Home steps obstructed "+[u,v,y-mhY]);
    const next=floor(mhX-u,mhZ-v,y+.22);
    assert(Math.abs(y-next)<.201,"Unnatural porch rise "+[u,v,next-y]);y=next;
    for(const level of [.1225,.198,.258,.2945])if(Math.abs(y-mhY-level)<1e-5)seen.add(level);
  }
  assert.equal(seen.size,4,"Walk across each stone step");
  assert(Math.abs(y-mhY-.2945)<1e-5,"Stand on the actual covered porch");
  for(let v=4.06;v<=6.85;v+=.037){
    assert(!collide(mhX-u,mhZ-v,y,.30),"The porch works in both directions "+[u,v,y-mhY]);
    y=floor(mhX-u,mhZ-v,y+.22);
  }
  assert(Math.abs(y-heightAt(mhX-u,mhZ-6.85))<.012);
}
for(const [u,v] of [[.85,3.50],[-.645,4.782],[-3.67,3.62],[4.788,4.68],[2.11,4.177],[-6.9,-.98],[6.62,1.30]])
  assert(collide(mhX-u,mhZ-v,mhY+.2945,.30),"Doors, columns, large props and garden keep collision "+[u,v]);
const edge=pioneerBuildings.find(([id])=>id==="eastrow");
const edgeKey="town-building:eastrow",edgePrefix="town-fallback:eastrow:";
const eX=HOME.x+edge[2],eZ=HOME.z+edge[3],eY=heightAt(eX,eZ);
assert.equal(edge[7],-Math.PI/2);
assert.equal(chunk.g[edgeKey]?.length,1);
assert.equal(chunk.far[edgeKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[edgeKey][0].m),Array.from(chunk.far[edgeKey][0].m));
assert.deepEqual(Array.from(chunk.g[edgeKey][0].m.slice(12,15)),[eX,eY,eZ]);
for(const k of ["townEdgeHomeRoof","townEdgeHomeWalls"])
  assert.equal(chunk.far[edgePrefix+k]?.length,1,"Saltbox roof profile retained at distance");
const eastHomeFar=Object.entries(chunk.far).filter(([k])=>k===edgeKey||k.startsWith(edgePrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(eastHomeFar<=24,"East Edge House far budget: "+eastHomeFar);
for(const u of [.67,1.47,2.17]){
  let y=heightAt(eX-7.05,eZ+u),seen=new Set();
  for(let v=7.05;v>=3.87;v-=.024){
    assert(!collide(eX-v,eZ+u,y,.30),"East Edge House approach obstructed "+[u,v,y-eY]);
    const next=floor(eX-v,eZ+u,y+.22);
    assert(Math.abs(y-next)<.195,"Unnatural stoop rise "+[u,v,next-y]);y=next;
    for(const level of [.101,.184,.264,.344])if(Math.abs(y-eY-level)<1e-5)seen.add(level);
  }
  assert.equal(seen.size,4,"Walk across three stone treads and onto the porch");
  assert(Math.abs(y-eY-.344)<1e-5,"Stand on the actual east porch");
  for(let v=3.875;v<=7.075;v+=.035){
    assert(!collide(eX-v,eZ+u,y,.30),"The return to the old street is obstructed "+[u,v,y-eY]);
    y=floor(eX-v,eZ+u,y+.22);
  }
  assert(Math.abs(y-heightAt(eX-7.075,eZ+u))<.012);
}
for(const [u,v] of [[1.54,3.20],[-.84,4.72],[5.98,4.72],[-2.63,3.67],[4.74,3.57],[-.238,3.769],[-5.81,2.56],[-5.75,-1.1],[5.13,-1.72]])
  assert(collide(eX-v,eZ+u,eY+.344,.30),"House, posts, seating and large props are solid "+[u,v]);
const easternShed=pioneerBuildings.find(([id])=>id==="eastwork");
const workKey2="town-building:eastwork",workPrefix2="town-fallback:eastwork:";
const ewX=HOME.x+easternShed[2],ewZ=HOME.z+easternShed[3],ewY=heightAt(ewX,ewZ);
assert.equal(easternShed[7],-Math.PI/2);
assert.equal(chunk.g[workKey2]?.length,1);
assert.equal(chunk.far[workKey2]?.length,1);
assert.deepEqual(Array.from(chunk.g[workKey2][0].m),Array.from(chunk.far[workKey2][0].m));
assert.deepEqual(Array.from(chunk.g[workKey2][0].m.slice(12,15)),[ewX,ewY,ewZ]);
for(const k of ["townEastWorkRoof","townEastWorkClerestory"])
  assert.equal(chunk.far[workPrefix2+k]?.length,1,"Keep workshop roof and clerestory at a distance");
const eastWorkFar=Object.entries(chunk.far).filter(([k])=>k===workKey2||k.startsWith(workPrefix2)).reduce((n,[,objects])=>n+objects.length,0);
assert(eastWorkFar<=24,"Tool shed far budget: "+eastWorkFar);
for(const u of [-1.82,-.59,.80]){
  let y=heightAt(ewX-6.41,ewZ+u),seen=new Set();
  for(let v=6.41;v>=-3.83;v-=.022){
    assert(!collide(ewX-v,ewZ+u,y,.30),"East workshop walking bay blocked "+[u,v,y-ewY]);
    const next=floor(ewX-v,ewZ+u,y+.22);
    assert(Math.abs(y-next)<.192,"Unnatural step on workshop lip "+[u,v,next-y]);y=next;
    for(const level of [.064,.115])if(Math.abs(y-ewY-level)<1e-5)seen.add(level);
  }
  assert.equal(seen.size,2,"Walk over the lip onto the work bay");
  assert(Math.abs(y-ewY-.115)<1e-5,"Stand deep inside the workshop");
  for(let v=-3.82;v<=6.46;v+=.037){
    assert(!collide(ewX-v,ewZ+u,y,.30),"The workshop exit is blocked "+[u,v,y-ewY]);
    y=floor(ewX-v,ewZ+u,y+.22);
  }
  assert(Math.abs(y-heightAt(ewX-6.46,ewZ+u))<.012);
}
for(const [u,v] of [[-.60,-4.57],[-6.25,4.47],[-5.94,4.64],[1.96,4.62],[-4.66,2.12],[-4.66,-2.88],[4.51,-1.25],[5.55,4.82],[3.337,4.907]])
  assert(collide(ewX-v,ewZ+u,ewY+.115,.30),"Solid walls, posts, folded shutters and equipment "+[u,v]);
const cargo=pioneerBuildings.find(([id])=>id==="eastyard");
const cargoKey="town-building:eastyard",cargoPrefix="town-fallback:eastyard:";
const eyX=HOME.x+cargo[2],eyZ=HOME.z+cargo[3],eyY=heightAt(eyX,eyZ);
assert.equal(cargo[7],-Math.PI/2);
assert.equal(chunk.g[cargoKey]?.length,1);
assert.equal(chunk.far[cargoKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[cargoKey][0].m),Array.from(chunk.far[cargoKey][0].m));
assert.deepEqual(Array.from(chunk.g[cargoKey][0].m.slice(12,15)),[eyX,eyY,eyZ]);
for(const [k,count] of [["townTin",3],["townCargoRamp",1],["townCanvas",1],["townTank",1]])
  assert.equal(chunk.far[cargoPrefix+k]?.length,count,"Preserve the cargo roof, canvas, ramp and hoist in the far fallback");
const eastYardFar=Object.entries(chunk.far).filter(([k])=>k===cargoKey||k.startsWith(cargoPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(eastYardFar<32,"Cargo shed far budget: "+eastYardFar);
for(const u of [-1.02,-.30,.60]){
  let y=heightAt(eyX-7.1,eyZ+u);const seen=new Set();
  for(let v=7.10;v>=-3.94;v-=.027){
    assert(!collide(eyX-v,eyZ+u,y,.30),"The cargo aisle is blocked "+[u,v,y-eyY]);
    const next=floor(eyX-v,eyZ+u,y+.22),top=eyY+.017+.308*(6.50-v)/1.84;
    assert(Math.abs(next-y)<.09,"The loading ramp forms a high step "+[u,v,next-y]);
    if(v>4.76&&v<6.35){assert(Math.abs(next-top)<.047,"Ramp profile mismatches the model");seen.add(next);}
    y=next;
  }
  assert(seen.size>=6,"Follow the ramp and not an artificial jump");
  assert(Math.abs(y-eyY-.325)<1e-5,"Stand inside on the deck");
  for(let v=-3.93;v<=7.12;v+=.041){
    assert(!collide(eyX-v,eyZ+u,y,.30),"Return from cargo shed to street "+[u,v,y-eyY]);
    y=floor(eyX-v,eyZ+u,y+.22);
  }
  assert(Math.abs(y-heightAt(eyX-7.12,eyZ+u))<.012);
}
for(const [u,v] of [[-2.16,5.22],[2.16,5.22],[-6.27,0],[0,-4.44],[4.18,0],[3.83,4.6],
                    [-5.42,3.75],[-3.87,3.48],[1.48,1.79],[1.44,-.32],[-5.67,.57]])
  assert(collide(eyX-v,eyZ+u,eyY+.325,.30),"Do not walk through cargo shed fixtures "+[u,v]);
const inn=pioneerBuildings.find(([id])=>id==="eastinn");
const innKey="town-building:eastinn",innPrefix="town-fallback:eastinn:";
const inX=HOME.x+inn[2],inZ=HOME.z+inn[3],inY=heightAt(inX,inZ);
assert.equal(inn[7],-Math.PI/2);
assert.equal(chunk.g[innKey]?.length,1);
assert.equal(chunk.far[innKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[innKey][0].m),Array.from(chunk.far[innKey][0].m));
assert.deepEqual(Array.from(chunk.g[innKey][0].m.slice(12,15)),[inX,inY,inZ]);
for(const k of ["townEastInnRoof","townEastInnGable","townInnBedSign"])
  assert.equal(chunk.far[innPrefix+k]?.length,1,"Inn silhouette and sign remain visible far away");
const eastInnFar=Object.entries(chunk.far).filter(([k])=>k===innKey||k.startsWith(innPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(eastInnFar<=29,"Inn far budget: "+eastInnFar);
for(const u of [-.62,.125,.94,3.07]){
  let y=heightAt(inX-6.42,inZ+u),seen=false;
  for(let v=6.42;v>=2.70;v-=.029){
    assert(!collide(inX-v,inZ+u,y,.30),"Inn west entrance/porch blocked "+[u,v,y-inY]);
    const next=floor(inX-v,inZ+u,y+.22);
    assert(Math.abs(next-y)<.19,"Inn threshold should not need a jump "+[u,v,next-y]);y=next;
    if(Math.abs(y-inY-.1175)<1e-5)seen=true;
  }
  assert(seen,"Walk into the open vestibule or sitting alcove");
  for(let v=2.71;v<=6.46;v+=.032){
    assert(!collide(inX-v,inZ+u,y,.30),"Inn exit obstructed "+[u,v,y-inY]);
    y=floor(inX-v,inZ+u,y+.22);
  }
  assert(Math.abs(y-heightAt(inX-6.46,inZ+u))<.012);
}
for(const [u,v] of [[.194,2.21],[-1.315,4.6],[1.704,4.6],[2.325,5.01],[6.644,5.01],
  [-4.32,4.89],[6.53,3.5],[4.4,3.37],[5.7,3.12],[.19,1.17]])
  assert(collide(inX-v,inZ+u,inY+.12,.29),"Keep doors, posts, seat and wall solid "+[u,v]);
const pantry=pioneerBuildings.find(([id])=>id==="eastpantry");
const epX=HOME.x+pantry[2],epZ=HOME.z+pantry[3],epY=heightAt(epX,epZ);
const epKey="town-building:eastpantry",epPrefix="town-fallback:eastpantry:";
assert.equal(pantry[7],-Math.PI/2);
assert.equal(chunk.g[epKey]?.length,1);
assert.equal(chunk.far[epKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[epKey][0].m),Array.from(chunk.far[epKey][0].m));
assert.deepEqual(Array.from(chunk.g[epKey][0].m.slice(12,15)),[epX,epY,epZ]);
for(const part of ["townPantryRoof","townPantryTeeth","townPantryJar"])
  assert.equal(chunk.far[epPrefix+part]?.length,1,"Readable far grocer silhouette and jar emblem");
const eastPantryFar=Object.entries(chunk.far).filter(([k])=>k===epKey||k.startsWith(epPrefix)).reduce((n,[,objects])=>n+objects.length,0);
assert(eastPantryFar<=33,"Grocer far budget: "+eastPantryFar);
for(const u of [-.95,0,1.04]){
  let y=heightAt(epX-6.65,epZ+u),porch=false,inside=false;
  for(let v=6.65;v>=-1.66;v-=.027){
    assert(!collide(epX-v,epZ+u,y,.3),"Grocer approach and aisle must stay clear "+[u,v,y-epY]);
    const next=floor(epX-v,epZ+u,y+.22);
    assert(Math.abs(next-y)<.19,"Grocer stair must not need a jump "+[u,v,next-y]);y=next;
    if(v>3.1 && v<4.7 && Math.abs(y-epY-.268)<1e-5)porch=true;
    if(v>.5 && v<2.4 && Math.abs(y-epY-.273)<1e-5)inside=true;
  }
  assert(porch&&inside,"Walk from the stone porch into the covered aisle");
  for(let v=-1.65;v<=6.70;v+=.031){
    assert(!collide(epX-v,epZ+u,y,.30),"Return to the street "+[u,v,y-epY]);
    y=floor(epX-v,epZ+u,y+.22);
  }
  assert(Math.abs(y-heightAt(epX-6.68,epZ+u))<.012);
}
for(const [u,v] of [[-.14,-2.22],[0,-4.28],[-4.78,1.11],[4.74,-.66],[-2.411,4.57],
  [2.48,4.57],[6.47,4.57],[4.53,4.18],[-5.60,4.08],[-4.30,4.45],[6.32,4.93]])
  assert(collide(epX-v,epZ+u,epY+.269,.29),"Do not walk through fixtures or closed store-room "+[u,v]);
const nh=pioneerBuildings.find(([id])=>id==="northhome");
const nhX=HOME.x+nh[2],nhZ=HOME.z+nh[3],nhY=heightAt(nhX,nhZ);
const nhKey="town-building:northhome",nhPrefix="town-fallback:northhome:";
assert.equal(nh[7],0);
assert.equal(chunk.g[nhKey]?.length,1);assert.equal(chunk.far[nhKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[nhKey][0].m),Array.from(chunk.far[nhKey][0].m));
assert.deepEqual(Array.from(chunk.g[nhKey][0].m.slice(12,15)),[nhX,nhY,nhZ]);
for(const k of ["townNorthRoof","townNorthWalls","townTank"])
  assert.equal(chunk.far[nhPrefix+k]?.length,1,"North home's far silhouette and barrel remain legible");
const northHomeFar=Object.entries(chunk.far).filter(([k])=>k===nhKey||k.startsWith(nhPrefix)).reduce((n,[,v])=>n+v.length,0);
assert(northHomeFar<=33,"North home far budget: "+northHomeFar);
for(const u of [.55,1.01,1.49]){
  let y=heightAt(nhX+u,nhZ+6.15),seenLow=false,seenHigh=false;
  for(let v=6.15;v>=3.24;v-=.025){
    assert(!collide(nhX+u,nhZ+v,y,.3),"North home stoop is blocked "+[u,v,y-nhY]);
    const next=floor(nhX+u,nhZ+v,y+.22);
    assert(Math.abs(next-y)<.19,"Low steps should not need a jump "+[u,v,next-y]);
    y=next;
    if(v<4.86 && v>4.50 && Math.abs(y-nhY-.138)<1e-5)seenLow=true;
    if(v<4.20 && v>3.20 && Math.abs(y-nhY-.246)<1e-5)seenHigh=true;
  }
  assert(seenLow&&seenHigh,"Both levels support the player");
  for(let v=3.25;v<=6.24;v+=.03){
    assert(!collide(nhX+u,nhZ+v,y,.30),"Return to the North Street lane "+[u,v,y-nhY]);
    y=floor(nhX+u,nhZ+v,y+.22);
  }
  assert(Math.abs(y-heightAt(nhX+u,nhZ+6.23))<.013);
}
for(const [u,v] of [[.92,2.73],[-3.064,0],[-.03,4.12],[2.085,4.12],
  [2.79,3.687],[3.471,3.481],[5.68,3.27],[6.278,2.05]])
  assert(collide(nhX+u,nhZ+v,nhY+.277,.29),"Closed rooms, posts and props must stay solid "+[u,v]);
const ec=pioneerBuildings.find(([id])=>id==="eastcabin");
const ecX=HOME.x+ec[2],ecZ=HOME.z+ec[3],ecY=heightAt(ecX,ecZ);
const ecKey="town-building:eastcabin",ecPrefix="town-fallback:eastcabin:";
assert.equal(ec[7],0);
assert.equal(chunk.g[ecKey]?.length,1);assert.equal(chunk.far[ecKey]?.length,1);
assert.deepEqual(Array.from(chunk.g[ecKey][0].m),Array.from(chunk.far[ecKey][0].m));
assert.deepEqual(Array.from(chunk.g[ecKey][0].m.slice(12,15)),[ecX,ecY,ecZ]);
for(const k of ["townCabinRoof","townCabinCanopy"])
  assert.equal(chunk.far[ecPrefix+k]?.length,1,"Hipped silhouette and porch survive far geometry");
const cabinFar=Object.entries(chunk.far).filter(([k])=>k===ecKey||k.startsWith(ecPrefix)).reduce((n,[,v])=>n+v.length,0);
assert(cabinFar<30,"Compact far model budget");
for(const u of [.53,1.28,1.99]){
  let y=heightAt(ecX+u,ecZ+6.6),low=false,high=false;
  for(let v=6.6;v>=3.88;v-=.025){
    assert(!collide(ecX+u,ecZ+v,y,.3),"East cabin porch blocked "+[u,v,y-ecY]);
    const next=floor(ecX+u,ecZ+v,y+.22);
    assert(Math.abs(next-y)<.207,"A step must not need a jump "+[u,v,next-y]);
    y=next;
    if(v<5.00&&v>4.78&&Math.abs(y-ecY-.181)<1e-5)low=true;
    if(v<4.64&&v>3.87&&Math.abs(y-ecY-.328)<1e-5)high=true;
  }
  assert(low&&high,"Both steps should seat the player");
  for(let v=3.88;v<=6.6;v+=.025){
    assert(!collide(ecX+u,ecZ+v,y,.3),"Return to the northeast street "+[u,v,y-ecY]);
    y=floor(ecX+u,ecZ+v,y+.22);
  }
  assert(Math.abs(y-heightAt(ecX+u,ecZ+6.575))<.015,"Feet return to street height");
}
for(const [u,v] of [[1.28,3.40],[-.122,4.187],[2.651,4.187],[-5.75,0],[0,-4.28],[5.3,3.77],
  [4.409,4.188],[4.866,4.51],[5.261,4.205]])
  assert(collide(ecX+u,ecZ+v,ecY+.328,.28),"Walls, door, posts and pots should be solid "+[u,v]);
const installed=Object.keys(chunk.g).filter(k=>k.startsWith("town-building:")&&k!==monKey).map(k=>k.split(":")[1]).sort();
assert.deepEqual(installed,pioneerBuildings.map(([id])=>id).sort(),"Exactly one dedicated model per existing building");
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
const places=[[0,-104],[0,105],[-123,26],[127,-40],[-74,49],[68,-42],[-27,25],[27,-37],[26,37],[-43,-39],[27,-68],[-82,-55],[-50,-15],[-82,-33],[-87,-14],[-87,14],[-81,38],[-72,61],[-72,75],[-33,62],[-40,62],[27,64],[27,67],[56,64],[56,67],[77,62],[77,68],[83,36],[83,42],[85,13],[85,10],[76,-11],[76,-8],[77,-37],[80,-36],[61,-65],[63,-65],[88,-60],[93,-60]];
for(const [x,z] of places)assert(visited[idx(x,z)],"Route from spawn not connected: "+JSON.stringify([x,z]));
for(let x=-107;x<=107;x++)assert(open(x,4,.55),"Blocked east-west lane beside the monument x="+x);
for(let z=-99;z<=94;z++)if(z<-10||z>5)assert(open(0,z,.55),"Blocked north-south lane z="+z);
for(const b of boxes)assert(b.y> -2&&b.h>0&&Math.abs(b.x-HOME.x)<125&&Math.abs(b.z-HOME.z)<115,"Invalid town collision box");
for(const [cx2,cz2] of [[cx-1,cz],[cx+1,cz],[cx,cz-1],[cx,cz+1]]){
  assert(!generateChunk(cx2,cz2).boxes.some(b=>b.town),"Town duplicated in a neighbor chunk");
}
assert.equal(pioneerGrade(HOME.x+145,HOME.z,29,HOME),29);
console.log(JSON.stringify({buildings:pioneerBuildings.length,nearCount,farCount,westStoreFar,workerFar,cottageFar,shedFar,stockFar,joineryFar,rentFar,tailorFar,marketHomeFar,eastHomeFar,eastWorkFar,eastYardFar,eastInnFar,eastPantryFar,northHomeFar,cabinFar,nearTriangles:tris(chunk.g),farTriangles:tris(chunk.far),collisionBoxes:boxes.length,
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
