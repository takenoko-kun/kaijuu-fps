import assert from 'node:assert/strict';
import {compileFunction} from 'node:vm';
import {source,world} from './read_world_geometry.mjs';
import * as v from '../src/world/grassland-valley.ts';
import {resolveGrasslandFinds} from '../src/world/grassland-discoveries.ts';
const {CELL,W,H,CHUNK,HOME,Z,bossZ,PATHS,WORLD_DESIGN,heightAt,waterAt,pathInfo,generateChunk,paintValleyWater,MeshData}=world;
const b=v.VALLEY_BRIDGE;
assert.equal(W,4480);assert.equal(H,1792);assert.equal(HOME.x,161.28);assert.equal(HOME.z,448);
assert.equal(bossZ(Z[0]),342.1);
const collection=[];
let chunks=0, closeInstances=0;
for(let cz=2;cz<=4;cz++)for(let cx=1;cx<=4;cx++){
  const chunk=generateChunk(cx,cz);
  collection.push(...chunk.boxes);
  chunks++;
  closeInstances+=Object.values(chunk.g).reduce((n,a)=>n+a.length,0);
}
assert(closeInstances<9000,closeInstances);
const defs=source.split('\n').filter(l=>/^function (collision|onDeck|floorAt)\(/.test(l));
assert.equal(defs.length,3);
const {floorAt,collision,onDeck}=compileFunction(defs.join('\n')+';return {collision,onDeck,floorAt}', ['heightAt','obstacles'])(heightAt,collection);
const decks=collection.filter(p=>p.deck&&Math.abs(p.x-b.x)<1&&Math.abs(p.z-b.z)<1);
assert.equal(decks.length,1);assert.equal(decks[0].y+decks[0].h,b.deckY);
assert(waterAt(b.x,b.z));assert(heightAt(b.x,b.z)<waterAt(b.x,b.z).y-.8);
assert(!onDeck(b.x,b.z,waterAt(b.x,b.z).y));
assert(collision(b.x,b.z+b.halfWidth-.25,b.deckY,.29),'south parapet');
assert(collision(b.x,b.z-b.halfWidth+.25,b.deckY,.29),'north parapet');

function walk(points,offset=0){
  let [x,z]=points[0],y=floorAt(x,z),prev=[x,z,y],steepest=0,length=0;
  for(let j=1;j<points.length;j++){
    const [a,c]=points[j-1],[d,e]=points[j],span=Math.hypot(d-a,e-c);
    const n=Math.ceil(span/.30);
    for(let i=1;i<=n;i++){
      let f=i/n;
      x=a+(d-a)*f;z=c+(e-c)*f+offset;
      // Same solids and floor comparisons as the game movement. No jumping.
      assert(!collision(x,z,y,.29),'blocked at '+[x,z,y].map(v=>v.toFixed(2)));
      const yn=floorAt(x,z,y);
      steepest=Math.max(steepest,Math.abs(yn-y)/(span/n));
      assert(Math.abs(yn-y)<=.31,'step at '+[x,z,y,yn].map(v=>v.toFixed(2)));
      if(waterAt(x,z)) assert(onDeck(x,z,yn),'wading on the intended road');
      y=yn;
      length+=Math.hypot(x-prev[0],z-prev[1]);prev=[x,z,y];
    }
  }
  return {steepest,length};
}
const main=PATHS.filter(r=>r.zone===0);
const east=main[1].points.map(({x,z})=>[x,z]);
assert.deepEqual(Array.from(east.at(-1)),[896,448]);
const toCamp=main[3].points.slice(main[3].points.findIndex(p=>p.x>257)).map(({x,z})=>[x,z]);
const westBridge=toCamp.filter(([x])=>x>=b.left-11&&x<=b.right+12);
assert(westBridge[0][0]<b.left&&westBridge.at(-1)[0]>b.right);
const grades=[...[-.8,0,.8].flatMap(offset=>[walk(westBridge,offset),walk(westBridge.slice().reverse(),offset)]),
  walk(toCamp),walk(east),walk(main[4].points.map(({x,z})=>[x,z])),walk(main[5].points.map(({x,z})=>[x,z]))];
const finds=resolveGrasslandFinds(Z[0],WORLD_DESIGN[0].poi);
assert.deepEqual(finds.map(({id,x,z})=>[id,x,z]),[['ruinCache',407,387],['lookout',412,503]]);
for(const p of [...finds,{x:666,z:590},{x:266,z:320},{x:224,z:646}]){
  const y=floorAt(p.x,p.z);
  assert(!waterAt(p.x,p.z)&&!collision(p.x,p.z,y,.29),'spawn/find clear '+JSON.stringify(p));
}
for(let z=v.VALLEY_WATER_START+1;z<v.VALLEY_WATER_END-1;z++){
  const a=v.valleyWaterRow(z),q=v.valleyWaterRow(z+1);
  assert(a.halfW>0&&q.halfW>0&&a.y>q.y&&a.y-q.y<.004);
  if(a.fade>.94)assert(heightAt(a.x,z)<a.y||v.valleyOnBridge(a.x,z),'channel discontinuity '+z);
}
let triangles=0;
for(let j=1;j<=Math.ceil(v.VALLEY_WATER_END/CHUNK);j++)for(let i=1;i<=3;i++){
  const m=new MeshData();paintValleyWater(m,i,j);const data=m.finish();
  assert(data.every(Number.isFinite));triangles+=data.length/33;
}
assert(triangles>=290&&triangles<=310,triangles);
console.log(JSON.stringify({chunks,closeInstances,waterTriangles:triangles,bridgeCrossings:6,
  routeLengths:grades.slice(6).map(g=>Math.round(g.length)),grades:grades.map(g=>+g.steepest.toFixed(3))}));
