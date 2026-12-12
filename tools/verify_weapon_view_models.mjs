import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { test } from "node:test";
import vm from "node:vm";
import { Matrix, Quaternion, Vector3 } from "@babylonjs/core/Maths/math.vector.js";
import { NullEngine } from "@babylonjs/core/Engines/nullEngine.js";
import { Scene } from "@babylonjs/core/scene.js";
import { TransformNode } from "@babylonjs/core/Meshes/transformNode.js";
import { AssetContainer } from "@babylonjs/core/assetContainer.js";
import { WeaponViewModels } from "../src/rendering/WeaponViewModels.ts";
import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader.js";
import "@babylonjs/loaders/glTF/index.js";
// NullEngine uses no physical GPU: validates Babylon parsing and transforms, not pixels or performance.
const src = (await readFile(new URL("../src/legacy/runtime.js",import.meta.url),"utf8")).split("const FOREARM_VIEW_MODELS=")[1].split("\nfunction renderDynamic(cam)")[0];
const norm = a=>{const h=Math.hypot(...a)||1;return a.map(x=>x/h)};
const cross = ([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x];
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const lerp=(a,b,x)=>a+(b-a)*x;
function run(options={}) {
  const calls=[];
  const env={calls, renderer:{setWeaponModel:(...a)=>(calls.push(a),Boolean(options.ready))},
    deadTimer:0, scoped:()=>Boolean(options.scoped), reloading:0,reloadTotal:1, gunAimBlend:0,gunSpin:0,
    gunSwayX:0, recoil:0, shootTimer:0,rate:()=>1, mount: -1, BICYCLE:0, muzzle:0,sim:0, TAU:Math.PI*2,
    cross,clamp,lerp,norm, P:{speed:0,ground:true,phase:0},S:{weapon:9},
    activeWeapon:()=>({id:options.id??"bio-flare",color:0xaa5d55}),rgb:()=>[1,1,1],
    cam:{eye:[2,3,4],target:[2,3,5]}, ...options.env};
  const group=vm.runInNewContext(`const FOREARM_VIEW_MODELS=${src};viewWeapon(cam)`,env);
  return {calls,group};
}
test("first-person renderer keeps original until actual model is ready, then swaps only the prop",()=>{
  const old=run();
  assert.equal(old.calls[0][0],"bio-flare");
  assert.ok(old.group.wBio.length>8);
  assert.ok(old.group.wGlove.length>0);
  const next=run({ready:true});
  assert.ok(next.group.wGlove.length>0);
  assert.equal(next.group.wBio,undefined);
  const m=Matrix.FromArray(next.calls[0][1]);
  assert.ok(m.determinant()>0);
  assert.ok(Math.abs(m.determinant()-1.18**3)<1e-4);
  const scaling=new Vector3(), rotation=Quaternion.Identity(), position=new Vector3();
  assert.equal(m.decompose(scaling,rotation,position),true);
  assert.ok(position.z>4.60&&position.z<4.63);
  const night=run({ready:true,id:"bio-night"});
  assert.equal(night.calls[0][0],"bio-night");
  assert.equal(night.group.wBio,undefined);
  assert.notDeepEqual([...night.calls[0][1]],[...next.calls[0][1]]);
  const aim=run({ready:true,env:{gunAimBlend:1,recoil:.08,muzzle:.08}});
  assert.ok(aim.group.wFlash.length>0);
  assert.notDeepEqual([...aim.calls[0][1]],[...next.calls[0][1]]);
});
test("issued sidearm and Dawnlight have separate fits, two-hand poses and safe fallback",()=>{
  for(const [id,category,fallback] of [["standard-0",0,"wBore"],["laser-dawn",7,"wLens"]]) {
    const legacy=run({id,env:{S:{weapon:category}}});
    assert.equal(legacy.calls[0][0],id);
    assert.ok(legacy.group[fallback].length>0);
    const custom=run({ready:true,id,env:{S:{weapon:category}}});
    assert.equal(custom.calls[0][0],id);
    assert.equal(custom.group[fallback],undefined);
    assert.equal(custom.group.wGlove.length,12);
    const aiming=run({ready:true,id,env:{S:{weapon:category},gunAimBlend:1,muzzle:.08}});
    assert.notDeepEqual([...aiming.calls[0][1]],[...custom.calls[0][1]]);
    assert.ok(aiming.group.wFlash.length>0);
  }
});
test("Mist and Afterglow each use their own pose with two arms and a procedural fallback",()=>{
  const configs=[["laser-mist",7,"wLens"],["rail-dusk",8,"wGlow"]];
  const poses=configs.map(([id,category,fallback])=>{
    const env={S:{weapon:category}};
    const original=run({id,env});
    assert.ok(original.group[fallback].length>0);
    const mounted=run({id,env,ready:true});
    assert.equal(mounted.calls[0][0],id);
    assert.equal(mounted.group[fallback],undefined);
    assert.equal(mounted.group.wGlove.length,12);
    const aimed=run({id,ready:true,env:{...env,gunAimBlend:1,muzzle:.07}});
    assert.ok(aimed.group.wFlash.length>0);
    assert.notDeepEqual([...aimed.calls[0][1]],[...mounted.calls[0][1]]);
    return [...mounted.calls[0][1]];
  });
  assert.notDeepEqual(...poses);
});
test("Storm Crescent and Jade Nacre keep separate arm fits and original loading fallbacks",()=>{
  const poses=[];
  for (const [id,category,fallback,gloves] of [["rail-thunder",8,"wGlow",12],["standard-9",9,"wBio",6]]) {
    const env={S:{weapon:category}};
    assert.ok(run({id,env}).group[fallback]?.length>0);
    const model=run({id,env,ready:true});
    assert.equal(model.calls[0][0],id);
    assert.equal(model.group[fallback],undefined);
    assert.equal(model.group.wGlove.length,gloves);
    const aimed=run({id,ready:true,env:{...env,gunAimBlend:1,muzzle:.07}});
    assert.ok(aimed.group.wFlash.length>0);
    assert.notDeepEqual([...aimed.calls[0][1]],[...model.calls[0][1]]);
    poses.push([...model.calls[0][1]]);
  }
  assert.notDeepEqual(...poses);
});
test("Lantern, Spine and Trefoil have distinct visual anchors and keep legacy props until loaded",()=>{
  const poses=[];
  for(const [id,category,fallback] of [["standard-7",7,"wLens"],["standard-8",8,"wGlow"],["rotor-hail",5,"wBore"]]){
    const env={S:{weapon:category}};
    const legacy=run({id,env});
    assert.ok(legacy.group[fallback]?.length>0,id);
    const display=run({id,env,ready:true});
    assert.equal(display.calls[0][0],id);
    assert.equal(display.group[fallback],undefined,id);
    assert.equal(display.group.wGlove.length,12);
    const matrix=Matrix.FromArray(display.calls[0][1]);
    assert.ok(matrix.determinant()>0);
    const aim=run({id,ready:true,env:{...env,gunAimBlend:1,muzzle:.06}});
    assert.notDeepEqual(aim.calls[0][1],display.calls[0][1]);
    assert.ok(aim.group.wFlash.length>0);
    poses.push(JSON.stringify(display.calls[0][1]));
  }
  assert.equal(new Set(poses).size,3);
});
test("new decorative profiles leave the center sightline clear in the static aimed pose",async()=>{
  const path=process.env.CH_WEAPON_ASSETS;
  assert.ok(path);
  for(const [id,k,category] of [["ak","field-v75-ak",2],["m1911","field-v75-m1911",0],["m4","field-v75-m4",2],["m24","field-v75-m24",4],["glock17","field-v75-glock17",0],["revolver","field-v75-revolver",0],["vector","field-v75-vector",1],["m870","field-v75-m870",3],["m1014","field-v75-m1014",3],["l96","field-v75-l96",4],["p90","field-v75-p90",1],["mp5","field-v75-mp5",1],["standard-3","citadel-ward",3],["standard-4","azure-navigator",4],["standard-1","cicada-lantern",1],["standard-2","dawn-reliquary",2],["standard-7","verdant-lantern",7],["standard-8","cinnabar-spine",8],["rotor-hail","frost-trefoil",5],["rotor-crag","quarry-keystone",5],["rocket-ember","ember-bloom",6],["rocket-echo","moon-gong",6],["standard-5","bronze-rosette",5],["standard-6","lilac-lantern",6]]){
    const blob=await readFile(path+"/"+k+"-game.glb");
    const gltf=JSON.parse(blob.toString("utf8",20,20+blob.readUInt32LE(12)));
    const top=Math.max(...gltf.meshes.flatMap(m=>m.primitives.map(x=>gltf.accessors[x.attributes.POSITION].max[1])));
    const display=run({id,ready:true,env:{S:{weapon:category},gunAimBlend:1}});
    const matrix=Matrix.FromArray(display.calls[0][1]);
    const tip=Vector3.TransformCoordinates(new Vector3(0,top,0),matrix);
    assert.ok(tip.y<2.99,id+': top obscures the horizontal central sightline');
  }
});
test("Crag, Ember and Echo preserve procedural fallbacks and select independent cosmetic poses",()=>{
  const poses=[];
  for(const [id,category] of [["rotor-crag",5],["rocket-ember",6],["rocket-echo",6]]){
    const env={S:{weapon:category}};
    const legacy=run({id,env});
    assert.ok(legacy.group.wBore?.length>0,id);
    const display=run({id,env,ready:true});
    assert.equal(display.calls[0][0],id);
    assert.equal(display.group.wBore,undefined,id);
    assert.equal(display.group.wGlove.length,12);
    const aim=run({id,ready:true,env:{...env,gunAimBlend:1,muzzle:.06}});
    assert.notDeepEqual(aim.calls[0][1],display.calls[0][1]);
    poses.push(JSON.stringify(display.calls[0][1]));
  }
  assert.equal(new Set(poses).size,3);
});
test("standard issue Rosette and Lilac Lantern keep a fallback and distinct closeup positions",()=>{
  const poses=[];
  for(const [id,category] of [["standard-5",5],["standard-6",6]]){
    const env={S:{weapon:category}};
    const legacy=run({id,env});
    assert.ok(legacy.group.wBore?.length>0,id);
    const display=run({id,env,ready:true});
    assert.equal(display.calls[0][0],id);
    assert.equal(display.group.wBore,undefined,id);
    assert.equal(display.group.wGlove.length,12);
    const aim=run({id,ready:true,env:{...env,gunAimBlend:1,muzzle:.06}});
    assert.notDeepEqual(aim.calls[0][1],display.calls[0][1]);
    poses.push(JSON.stringify(display.calls[0][1]));
  }
  assert.equal(new Set(poses).size,2);
});
test("Cicada Lantern and Dawn Reliquary swap in only when the selected model is ready",()=>{
  const poses=[];
  for(const [id,category] of [["standard-1",1],["standard-2",2]]){
    const env={S:{weapon:category}};
    const legacy=run({id,env});
    assert.ok(legacy.group.wBore?.length>0,id);
    const display=run({id,env,ready:true});
    assert.equal(display.calls[0][0],id);
    assert.equal(display.group.wBore,undefined,id);
    assert.equal(display.group.wGlove.length,12);
    const aim=run({id,ready:true,env:{...env,gunAimBlend:1,muzzle:.06}});
    assert.notDeepEqual(aim.calls[0][1],display.calls[0][1]);
    assert.ok(aim.group.wFlash.length>0);
    poses.push(JSON.stringify(display.calls[0][1]));
  }
  assert.equal(new Set(poses).size,2);
});
test("P90, MP5, Citadel Ward and Azure Navigator retain old display until the new prop is ready",()=>{
  const poses=[];
  for(const [id,category] of [["p90",1],["mp5",1],["standard-3",3],["standard-4",4]]){
    const env={S:{weapon:category}};
    assert.ok(run({id,env}).group.wBore?.length>0,id);
    const display=run({id,env,ready:true});
    assert.equal(display.calls[0][0],id);
    assert.equal(display.group.wBore,undefined,id);
    assert.equal(display.group.wGlove.length,12);
    const aim=run({id,ready:true,env:{...env,gunAimBlend:1,muzzle:.06}});
    assert.notDeepEqual(aim.calls[0][1],display.calls[0][1]);
    assert.ok(aim.group.wFlash.length>0);
    poses.push(JSON.stringify(display.calls[0][1]));
  }
  assert.equal(new Set(poses).size,4);
});
test("switching, scopes, death and vehicles hide the dedicated prop without modifying other views",()=>{
  for(const opts of [{scoped:true},{env:{deadTimer:2}},{env:{mount:1}},{id:"unknown-weapon-fixture"}]){
    const result=run({...opts,ready:true});
    assert.equal(result.calls.length,1);
    assert.equal(result.calls[0][0],null);
  }
  assert.ok(run({id:"standard-9"}).group.wBio.length>8);
  assert.ok(run({env:{mount:1},ready:true}).group.wPaint.length>0);
});
test("Babylon loads every shipped dedicated GLB as a non-interactive asset with its original surface groups",async ()=>{
  const path = process.env.CH_WEAPON_ASSETS;
  assert.ok(path,"set CH_WEAPON_ASSETS to the actual staged weapon-models directory");
  const names = ["field-v75-ak-game.glb", "field-v75-m1911-game.glb", "field-v75-m4-game.glb", "field-v75-m24-game.glb", "field-v75-glock17-game.glb", "field-v75-revolver-game.glb", "field-v75-vector-game.glb", "field-v75-m870-game.glb", "field-v75-m1014-game.glb", "field-v75-l96-game.glb", "field-v75-p90-game.glb", "field-v75-mp5-game.glb", "citadel-ward-game.glb", "azure-navigator-game.glb", "cicada-lantern-game.glb", "dawn-reliquary-game.glb", "ember-heart-game.glb", "voidnight-game.glb", "frontier-issued-game.glb", "laser-dawn-game.glb", "twilight-mist-game.glb", "afterglow-game.glb", "storm-crescent-game.glb", "jade-nacre-game.glb", "verdant-lantern-game.glb", "cinnabar-spine-game.glb", "frost-trefoil-game.glb", "quarry-keystone-game.glb", "ember-bloom-game.glb", "moon-gong-game.glb", "bronze-rosette-game.glb", "lilac-lantern-game.glb"];
  const engine=new NullEngine();
  // NullEngine has no image decoder in Node. Read real geometry/material manifest
  // and let Babylon decode the same embedded mesh data without creating bitmap textures.
  try {
    for(const name of names) {
      const raw=await readFile(path+"/"+name);
      assert.equal(raw.toString("ascii",0,4),"glTF");
      const jsonEnd=20+raw.readUInt32LE(12);
      const model=JSON.parse(raw.toString("utf8",20,jsonEnd));
      assert.ok(model.images.length>0&&model.images.every(i=>Number.isInteger(i.bufferView)&&!i.uri));
      const expected=model.meshes.reduce((sum,m)=>sum+m.primitives.reduce((n,p)=>n+model.accessors[p.indices].count/3,0),0);
      assert.ok(expected>300&&expected<=12000);
      const positions=model.meshes.flatMap(m=>m.primitives.map(p=>model.accessors[p.attributes.POSITION]));
      assert.ok(Math.min(...positions.map(p=>p.min[2]))<0&&Math.max(...positions.map(p=>p.max[2]))>0.15);
      delete model.textures; delete model.images; delete model.samplers;
      for(const m of model.materials) {
        delete m.normalTexture; delete m.occlusionTexture;delete m.emissiveTexture;
        delete m.pbrMetallicRoughness?.baseColorTexture;
        delete m.pbrMetallicRoughness?.metallicRoughnessTexture;
      }
      const json=Buffer.from(JSON.stringify(model));
      const num=json.length+(4-json.length%4)%4;
      const header=Buffer.alloc(20);
      raw.copy(header,0,0,20);
      header.writeUInt32LE(20+num+raw.length-jsonEnd,8);
      header.writeUInt32LE(num,12);
      const glb=Buffer.concat([header,json,Buffer.alloc(num-json.length,32),raw.subarray(jsonEnd)]);
      const scene=new Scene(engine);scene.useRightHandedSystem=true;
      const loaded=await LoadAssetContainerAsync(new Uint8Array(glb),scene,{pluginExtension:".glb"});
      assert.equal(loaded.meshes.reduce((n,m)=>n+m.getTotalIndices()/3,0),expected);
      assert.ok(loaded.rootNodes.length>=1);
      loaded.dispose();scene.dispose();
    }
  } finally {engine.dispose();}
});
test("late load cannot ghost into a different slot or show a model at the origin",async ()=>{
  const old=Object.getOwnPropertyDescriptor(globalThis,"location");
  Object.defineProperty(globalThis,"location",{value:{href:"https://example.invalid/babylon.html"},configurable:true});
  const engine=new NullEngine();
  const scene=new Scene(engine);
  const queue=[];
  const manager=new WeaponViewModels(scene,(url)=>new Promise((resolve,reject)=>queue.push({url,resolve,reject})));
  try {
    const pose=Matrix.Translation(2,3,4).asArray();
    assert.equal(manager.update("bio-flare",pose),false);
    assert.equal(manager.update("bio-flare",pose),false);
    assert.equal(queue.length,1);
    assert.match(queue[0].url,/\/weapon-models\/ember-heart-game\.glb$/);
    manager.update(null);
    const box=new AssetContainer(scene);
    const root=new TransformNode("fixture-property",scene);
    box.transformNodes.push(root);
    box.rootNodes.push(root);
    // The relevant geometry count was checked on the actual GLB above.
    box.meshes.push({getTotalIndices:()=>3000,alwaysSelectAsActiveMesh:false,isPickable:true});
    box.addAllToScene=()=>{};
    box.dispose=()=>root.dispose();
    queue[0].resolve(box);
    await new Promise(resolve=>setImmediate(resolve));
    const frame=scene.getTransformNodeByName("weapon-display:bio-flare");
    assert.ok(frame);
    assert.equal(frame.isEnabled(),false);
    assert.equal(root.isEnabled(),false);
    assert.equal(manager.update("bio-flare",pose),true);
    assert.deepEqual(frame.position.asArray(),[2,3,4]);
    assert.equal(frame.isEnabled(),true);
    manager.update("unknown-weapon-fixture",pose);
    assert.equal(frame.isEnabled(),false);
    manager.update("bio-flare",pose);
    assert.equal(queue.length,1);
  } finally {
    manager.dispose();scene.dispose();engine.dispose();
    if(old)Object.defineProperty(globalThis,"location",old);else delete globalThis.location;
  }
});

test("the first-person display requests only the new version for each of the twelve changed slots", () => {
  const old=Object.getOwnPropertyDescriptor(globalThis,"location");
  Object.defineProperty(globalThis,"location",{value:{href:"https://example.invalid/babylon.html"},configurable:true});
  const engine=new NullEngine(), scene=new Scene(engine), requested=[];
  const part=new WeaponViewModels(scene,(url)=>{requested.push(url);return new Promise(()=>{});});
  try{
    const ids=['glock17','revolver','m1911','mp5','p90','vector','m4','ak','m870','m1014','m24','l96'];
    for(const id of ids)assert.equal(part.update(id,Matrix.Identity().asArray()),false);
    assert.deepEqual(requested,ids.map(id=>"https://example.invalid/weapon-models/field-v75-"+id+"-game.glb"));
  }finally{
    part.dispose();scene.dispose();engine.dispose();
    if(old)Object.defineProperty(globalThis,"location",old);else Reflect.deleteProperty(globalThis,"location");
  }
});
