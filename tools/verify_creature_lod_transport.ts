/** Data and lifecycle assertions with the Babylon null driver, not a GPU benchmark. */
import assert from "node:assert/strict";
import {readFile,access} from "node:fs/promises";
import {resolve, dirname} from "node:path";
import {gzipSync,gunzipSync} from "node:zlib";
import {NullEngine} from "@babylonjs/core/Engines/nullEngine";
import {Scene} from "@babylonjs/core/scene";
import models from "../data/creature-models.json";
import {creatureLodTransport} from "../src/rendering/creature-lod-transport";
import {CreatureVisuals,chooseTier,type CreatureView} from "../src/rendering/CreatureVisuals";

const root=resolve(process.argv[2]),original=resolve(process.argv[3]);
const baseClips=["Idle","Walk","Run","Attack","Hit","Death"];
const jsonOf=(b:Buffer)=>JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
let verified=0, refs=0;
const bytes=new Map<string,Buffer>();
for(const m of Object.values(models))for(const [tier,variant] of m.lods.entries()){
  const name=m.stem+"/"+variant+".glb";
  const packed=await readFile(resolve(root,name+".gz"));
  const data=gunzipSync(packed);
  assert.deepEqual(data,await readFile(resolve(original,name)), name);
  const json=jsonOf(data);
  const triangles=json.meshes.flatMap((x:any)=>x.primitives).reduce((a:number,p:any)=>a+json.accessors[p.indices].count/3,0);
  assert.equal(triangles,m.counts[tier+1],name);
  for(const clip of [...baseClips,...m.extraClips]) assert.equal(json.animations.find((x:any)=>x.name===clip)?.channels.length,m.tracks,name);
  for(const i of (json.images??[])){
    if(!i.uri)continue;
    assert.match(i.uri,/^pbr-[0-9a-f]+\.png$/);
    const p=resolve(root,m.stem,i.uri);
    const latest=await readFile(p);
    assert.deepEqual([...latest.subarray(0,8)],[137,80,78,71,13,10,26,10],p);
    if(m.no<3||m.no>=21)bytes.set(name,data);
    refs++;
  }
  verified++;
}
assert.equal(verified,90);
assert.ok(refs>240);
const base=new URL("https://creature-lod-test.invalid/");
Object.defineProperty(globalThis,"location",{value:new URL("babylon.html",base)});
const first=models.boss;
const url=new URL("creatures/"+first.stem+"/"+first.lods[0]+".glb",base);
assert.equal((await creatureLodTransport(url,undefined,false)).input,url.href);
const requests=new Map<string,number>();
let mode="transport";
let waiting=Promise.resolve();
function withoutBitmaps(data:Buffer){
  const json=jsonOf(data);
  delete json.textures;delete json.samplers;delete json.images;
  for(const m of json.materials??[]){
    delete m.normalTexture;delete m.occlusionTexture;delete m.emissiveTexture;
    delete m.pbrMetallicRoughness?.baseColorTexture;
    delete m.pbrMetallicRoughness?.metallicRoughnessTexture;
  }
  const content=Buffer.from(JSON.stringify(json));
  const pad=(4-content.length%4)%4,header=Buffer.from(data.subarray(0,20));
  const binary=data.subarray(20+data.readUInt32LE(12));header.writeUInt32LE(content.length+pad,12);
  header.writeUInt32LE(20+content.length+pad+binary.length,8);
  return Buffer.concat([header,content,Buffer.alloc(pad,32),binary]);
}
globalThis.fetch=async(input,opts)=>{
  const address=new URL(String(input));
  assert.equal(address.origin,base.origin);
  assert.equal(opts?.credentials,"same-origin");
  assert.match(address.pathname,/^\/creatures\/[a-z0-9_]+\/\d+\.glb\.gz$/);
  requests.set(address.pathname,(requests.get(address.pathname)??0)+1);
  await waiting;
  opts?.signal?.throwIfAborted();
  const file=address.pathname.slice("/creatures/".length,-3);
  if(mode==="missing")return new Response(null,{status:404});
  const raw=bytes.get(file)??await readFile(resolve(original,file));
  return new Response(new Uint8Array(gzipSync(mode==="null-driver"?withoutBitmaps(raw):raw)));
};
const real=await creatureLodTransport(url,undefined,true);
assert.equal(real.options.rootUrl,new URL(".",url).href);
assert.equal(real.options.name,first.lods[0]+".glb");
assert.deepEqual(Buffer.from(real.input as Uint8Array),await readFile(resolve(original,first.stem,first.lods[0]+".glb")));
mode="null-driver";
requests.clear();
const engine=new NullEngine(),scene=new Scene(engine);
scene.useRightHandedSystem=true;
const c=new CreatureVisuals(scene);
const boss:CreatureView={id:91,zone:0,boss:true,index:2,size:14,x:0,y:0,z:0,yaw:0,flight:0,speed:0,aggro:false,phase:0,stage:0,wind:0,parts:{}};
function draw(e:CreatureView,distance:number){c.begin();const r=c.draw(e,distance,0,false);c.end();return r;}
const attempt=async(distance:number,tier:number)=>{
  for(let i=0;i<160;i++){
    draw(boss,distance);
    const snapshot=c.snapshot()[0];
    if(snapshot?.lod===tier){
      assert.equal(snapshot.species,"boss");assert.equal(snapshot.pose,"Idle");
      assert.equal(snapshot.treatedTriangles,first.counts[tier+1]);return;
    }
    await new Promise(r=>setTimeout(r,15));
  }
  assert.fail("Boss tier not installed: "+tier);
};
let go=()=>{};waiting=new Promise<void>(r=>{go=r;});
assert.equal(draw(boss,first.far*1.5),false,"procedural fallback before the real far LOD is ready");
go();await attempt(first.far*1.5,2);
waiting=new Promise<void>(r=>{go=r;});
assert.equal(draw(boss,2),true,"far model remains visible while the near model loads");
assert.equal(c.snapshot()[0].lod,2);
go();await attempt(2,0);await attempt((first.near+first.far)*.5,1);await attempt(first.far*1.5,2);
for(const variant of first.lods)assert.equal(requests.get("/creatures/"+first.stem+"/"+variant+".glb.gz"),1,"cached and not duplicated: "+variant);
mode="missing";
const sample={...boss,zone:1,id:302,index:0,boss:false};
assert.equal(draw(sample,2),false);
await new Promise(r=>setTimeout(r,25));
assert.equal(draw(sample,2),false,"missing pack preserves procedural fallback");
const cancelled=new AbortController();cancelled.abort();
await assert.rejects(creatureLodTransport(url,cancelled.signal,true),{name:"AbortError"});
c.dispose();scene.dispose();engine.dispose();
console.log("PASS:",verified,"byte-exact LODs,",refs,"texture references, actual boss low/high/mid/cache/fallback and abort.");
