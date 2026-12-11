import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { test } from "node:test";
import { BICYCLE, MOUNT_SECONDS, VEHICLES, VEHICLE_ORDER, readVehicles, startMountAttempt, advanceMountAttempt } from "../src/game/vehicles.ts";
import { parseSlot } from "../src/game/weapon-workshop.ts";

const runtime=await readFile(new URL("../src/legacy/runtime.js",import.meta.url),"utf8");
const still={active:true,accessible:true,available:true,movingInput:false,ground:true,x:10,y:1,z:8,vx:0,vy:0,vz:0};
const overrides=(args={})=>({...still,...args});
const start=()=>startMountAttempt(null,BICYCLE,still).attempt;

test("bicycle appends to the saved indices without disrupting vehicle order, speeds and durability",()=>{
 assert.deepEqual(VEHICLES.map(v=>v.speed),[45,65,80,100,30]);
 assert.equal(VEHICLE_ORDER[0],BICYCLE);
 assert.equal(VEHICLES[BICYCLE].kind,"land");
 const old=readVehicles({vehicles:[true,true,false,true],vehicleHPs:[0,341,800,1000],veh:3});
 assert.deepEqual(old.vehicles,[true,true,false,true,false]);
 assert.deepEqual(old.vehicleHPs,[0,341,800,1000,85]);
 assert.equal(old.veh,3);
 const newSave=readVehicles({vehicles:[false,true,false,false,true],vehicleHPs:[170,499,800,1400,21],veh:4});
 assert.equal(newSave.veh,BICYCLE);assert.equal(newSave.vehicleHPs[BICYCLE],21);
 assert.deepEqual(readVehicles(JSON.parse(JSON.stringify(newSave))),newSave);
 assert.equal(parseSlot("vehicle/4",{},newSave.vehicles),"vehicle/4");
 assert.equal(parseSlot("vehicle/4",{},old.vehicles),null);
 assert.equal(parseSlot("vehicle/5",{},[true,true,true,true,true]),null);
 assert.equal(parseSlot("vehicle/04",{},[true,true,true,true,true]),null);
});
test("can only start stationary, grounded, healthy and in active gameplay",()=>{
 for(const [o,reason] of [
  [{movingInput:true},"movement"], [{ground:false},"movement"], [{vz:.4},"movement"],
  [{vy:.19},"movement"], [{active:false},"inactive"],[{available:false},"unavailable"],[{accessible:false},"location"],
 ])assert.deepEqual(startMountAttempt(null,BICYCLE,overrides(o)),{phase:"cancel",reason});
 assert.equal(start().remaining,MOUNT_SECONDS);
});
test("requires all 180 fixed ticks; a repeated request neither resets the timer nor changes its vehicle",()=>{
 let attempt=start();
 for(let i=0;i<179;i++){
  const result=advanceMountAttempt(attempt,1/60,still);
  assert.equal(result.phase,"pending");
  attempt=result.attempt;
 }
 assert.strictEqual(startMountAttempt(attempt,0,still).attempt,attempt);
 assert.equal(attempt.id,BICYCLE);
 assert.deepEqual(advanceMountAttempt(attempt,1/60,still),{phase:"mount",id:BICYCLE});
});
test("movement, damage and interruption take priority over completion even on the final frame",()=>{
 const last=advanceMountAttempt(start(),2.99,still).attempt;
 for(const [o,reason] of [[{movingInput:true},"movement"],[{x:10.2},"movement"],[{active:false},"inactive"],[{available:false},"unavailable"],[{accessible:false},"location"]]){
  assert.deepEqual(advanceMountAttempt(last,.02,overrides(o)),{phase:"cancel",reason});
 }
 assert.deepEqual(advanceMountAttempt(last,.02,still,true),{phase:"cancel",reason:"damage"});
});
test("runtime uses one mount handler for V, touch and quickslots and resolves it after enemy damage",()=>{
 assert.match(runtime,/e\.code==='KeyV'\)tryMount\(\)/);
 assert.match(runtime,/\['vehicleT',tryMount,/);
 assert.match(runtime,/kind==='vehicle'\)tryMount\(Number\(id\)\)/);
 assert.match(runtime,/function hurtPlayer\(n\).*cancelMount\('damage'\)/);
 assert.match(runtime,/updateEnemies\(dt\);tickMountAttempt\(dt\)/);
 assert.match(runtime,/function clearInput\(\)\{cancelMount\('inactive'\)/);
 assert.match(runtime,/function beginRecall\(\).*cancelMount\('inactive'\)/);
 assert.match(runtime,/landVehicle=VEH\[mount\]\?\.kind==='land'/);
 assert.equal((runtime.match(/landVehicle&&waterAt/g)||[]).length,2);
 assert.match(runtime,/function activateQuick\(i,use\)[\s\S]{0,500}use&&kind==='vehicle'/);
});
test("actual runtime countdown can mount or dismount, but movement/damage aborts",()=>{
 const startAt=runtime.indexOf("let mountAttempt=null;"),endAt=runtime.indexOf("function repair()",startAt);
 const source=runtime.slice(startAt,endAt);
 assert.ok(startAt>=0&&endAt>startAt);
 const harness= new Function("VEH","VEHICLE_ORDER","MOUNT_SECONDS","startMountAttempt","advanceMountAttempt","opts",`
 const nodes={};const $=id=>nodes[id]??=( {hidden:true,textContent:"",style:{}} );
 const S={veh:4,vehicles:[true,false,false,false,true],vehicleHPs:[170,0,0,0,78]};
 const P={x:0,y:0,z:0,vx:0,vy:0,vz:0,hp:100,ground:true};
 let mount=-1,recall=0,deadTimer=0,jumpPending=false,dashTime=0,joyX=0,joyY=0;
 let state='play',workspaceActive=true,residentPartner=null,keys={},vehicleHP=0,reloading=0,fire=false;
 const messages=[],notice=s=>messages.push(s),sound={beep(){}},save=()=>{};
 const nearBase=()=>false,heightAt=()=>0,waterAt=()=>null,onDeck=()=>false,waitingForMouse=()=>false,lock=()=>{};
 ${source}
 tryMount(4);const first={mount,pending:mountAttempt?.remaining,visible:!mountStatus.hidden};
 tickMountAttempt(2.99);tryMount(0);
 if(opts.hit)cancelMount('damage');
 if(opts.move)keys.KeyW=true;
 if(opts.menu)state='menu';
 tickMountAttempt(.02);
 const ending={first,mount,pending:mountAttempt?.remaining??null,vehicleHP,messages:[...messages]};
 if(mount>=0)tryMount();
 ending.disembarked=mount;
 return ending;
 `);
 const run=o=>harness(VEHICLES,VEHICLE_ORDER,MOUNT_SECONDS,startMountAttempt,advanceMountAttempt,o);
 const settled=run({});
 assert.deepEqual(settled.first,{mount:-1,pending:3,visible:true});
 assert.equal(settled.mount,4);assert.equal(settled.vehicleHP,78);assert.equal(settled.disembarked,-1);
 for(const [opts,message] of [[{move:true},"動いたため"],[{hit:true},"被弾したため"],[{menu:true},"操作を中断"]]){
  const r=run(opts);
  assert.equal(r.mount,-1);assert.equal(r.pending,null);assert.ok(r.messages.some(x=>x.includes(message)));
 }
});
