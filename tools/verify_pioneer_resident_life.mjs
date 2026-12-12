import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {compileFunction} from "node:vm";
import ts from "typescript";
import {source,world} from "./read_world_geometry.mjs";
import {pioneerResidents} from "../src/world/pioneer-town.js";
import {createResidentLife,residentProfiles} from "../src/world/pioneer-resident-life.js";

const {HOME,CHUNK,heightAt,generateChunk}=world;
const boxes=generateChunk(Math.floor(HOME.x/CHUNK),Math.floor(HOME.z/CHUNK)).boxes;
const ast=ts.createSourceFile("runtime.js",source,ts.ScriptTarget.Latest,true,ts.ScriptKind.JS);
const collisionSrc=ast.statements.find(s=>ts.isFunctionDeclaration(s)&&s.name?.text==="collision").getText(ast);
const blocked=compileFunction(collisionSrc+"\nreturn collision;",["obstacles"])(boxes);
let state=4025;
const life=createResidentLife(HOME,pioneerResidents,heightAt,blocked,()=>((state=Math.imul(1664525,state)+1013904223|0)>>>0)/4294967296);
const stats=[];
const at=life.agents.map(a=>({x:a.x,z:a.z,max:0,track:0,rx:[a.x,a.x],rz:[a.z,a.z],stops:new Set()}));
for(const a of life.agents){
 const starts=a.profile.stops.map(([x,z])=>life.route(a.x,a.z,HOME.x+x,HOME.z+z));
 assert(starts.filter(x=>x.length).length>=4,{id:a.id,starts});
 stats.push({id:a.id,reachable:starts.filter(x=>x.length).length});
}
const player={x:HOME.x,z:HOME.z+4};
for(let i=0;i<60*200;i++){
 life.update(1/60,player,null);
 life.agents.forEach((a,j)=>{
   assert(life.valid(a.x,a.z),"Outside path or into geometry "+a.id);
   assert.equal(a.y,heightAt(a.x,a.z));
   const q=at[j];
   const delta=Math.hypot(a.x-q.x,a.z-q.z);
   q.track+=delta;q.max=Math.max(q.max,delta);
   assert(q.max<=a.profile.speed/60+.0001);
   q.rx=[Math.min(a.x,q.rx[0]),Math.max(a.x,q.rx[1])];q.rz=[Math.min(a.z,q.rz[0]),Math.max(a.z,q.rz[1])];
   if(a.stop>=0)q.stops.add(a.stop);
   q.x=a.x;q.z=a.z;
 });
}
for(const [i,q] of at.entries()){
 assert(q.track>90,JSON.stringify(q));
 assert(q.stops.size>=4);
 assert(q.rx[1]-q.rx[0]>18&&q.rz[1]-q.rz[0]>13);
 stats[i].walked=Math.round(q.track);stats[i].destinations=q.stops.size;
}
for(const a of life.agents){
 const y=a.y+a.profile.height*.79,who=[a.x,y,a.z-2.3],dir=[0,0,1];
 assert.equal(life.target(who,dir,()=>false)?.id,a.id);
 assert.equal(life.target(who,[0,0,-1],()=>false),undefined);
 assert.equal(life.target(who,dir,()=>true),undefined);
 assert.equal(life.target([a.x,y,a.z-4.5],dir,()=>false),undefined);
 const old={x:a.x,z:a.z};
 for(let i=0;i<60;i++)life.update(1/60,{x:a.x,z:a.z-2.3},a.id);
 assert.equal(a.x,old.x);assert.equal(a.z,old.z);
 assert(Math.abs(Math.abs(a.yaw)-Math.PI)<.04);
 const lines=Array.from({length:4},()=>life.speak(a));
 assert.equal(new Set(lines.slice(0,3)).size,3);assert.equal(lines[0],lines[3]);
}
assert.equal(new Set(Object.values(residentProfiles).flatMap(x=>x.lines)).size,18);
// Exercise the real game's DOM and F-key handlers against small UI fixtures;
// the geometric target picking has already been checked against the real town.
const parts=["residentTarget","closeResidentTalk","openResidentTalk","refreshResidentTalk"];
const uiCode=ast.statements.filter(s=>ts.isFunctionDeclaration(s)&&parts.includes(s.name?.text)).map(s=>s.getText(ast)).join("\n");
const keyCode=source.slice(source.indexOf("const menuKeys="),source.indexOf("document.addEventListener('keyup'"));
const html=readFileSync(new URL("../babylon.html",import.meta.url),"utf8");
const makeEl=()=>({hidden:true,textContent:"",dataset:{}});
const fixture=Object.fromEntries(["residentTalkHint","residentDialogue","residentName","residentLine","residentDismiss","residentClose"].map(id=>{
 assert(html.includes('id="'+id+'"'),"Missing game DOM: "+id);return [id,makeEl()];
}));
const bind=compileFunction(`
let residentPartner=null,residentFocus=null,residentHint=elements.residentTalkHint,residentDialog=elements.residentDialogue;
let state='play',workspaceActive=true,mount=-1,deadTimer=0,recall=0,aim=false,tab='',inWorkspace=true, keys={};
const debugResetDialog={open:false},skillDialog={open:false};
const workspaceDebugReturn=false,nearForge=()=>false,openGrasslandFind=()=>false,hotkeySlot=()=>-1,mountMotionKey=()=>false;
let clearCount=0,heals=0,keyDown;
const $=id=>elements[id],P={x:HOME.x,z:HOME.z+4,ground:true,vx:1,vz:1,speed:1};
const eye=()=>[P.x,1,P.z],direction=()=>[0,0,1],dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
const residentLife={target:()=>controls.target,speak:(a)=>a.profile.lines[0]},residentBlocked=()=>false;
const renderer={isResidentReady:()=>controls.ready},usesMouse=()=>controls.mouse,waitingForMouse=()=>controls.waiting,abilityHeal=()=>heals++;
const clearInput=()=>{clearCount++;keys={}};
const C={},document={pointerLockElement:C,exitPointerLock:()=>{document.pointerLockElement=null},addEventListener:(_,fn)=>keyDown=fn};
${uiCode}
${keyCode}
residentHint.onclick=()=>{if(!usesMouse())openResidentTalk()};
elements.residentClose.onclick=()=>closeResidentTalk();
return {refreshResidentTalk,f:(code,repeat=false)=>keyDown({code,repeat,preventDefault(){}}),state:()=>({residentPartner,clearCount,heals,speed:P.speed})}
`,["elements","controls","HOME"]);
const controls={target:life.agents[0],ready:true,mouse:true,waiting:false};
const keys=bind(fixture,controls,HOME);
keys.refreshResidentTalk();
assert.equal(fixture.residentTalkHint.hidden,false);
assert(fixture.residentTalkHint.textContent.startsWith("F"));
keys.f("KeyF");
assert.equal(fixture.residentTalkHint.hidden,true);
assert.equal(fixture.residentDialogue.hidden,false);
assert.equal(fixture.residentLine.textContent,life.agents[0].profile.lines[0]);
assert.equal(keys.state().speed,0);
keys.f("KeyE");assert.equal(keys.state().heals,0);
keys.f("KeyF",true);assert.equal(fixture.residentDialogue.hidden,false);
keys.f("KeyF");assert.equal(fixture.residentDialogue.hidden,true);
keys.f("KeyE");assert.equal(keys.state().heals,1);
controls.ready=false;keys.f("KeyF");assert.equal(fixture.residentDialogue.hidden,true);
controls.ready=true;controls.waiting=true;keys.refreshResidentTalk();assert.equal(fixture.residentTalkHint.hidden,true);
controls.waiting=false;keys.f("KeyF");keys.f("Escape");
assert.equal(fixture.residentDialogue.hidden,true);
controls.mouse=false;keys.refreshResidentTalk();assert.equal(fixture.residentTalkHint.dataset.touch,true);
assert(fixture.residentTalkHint.textContent.startsWith("話す"));
fixture.residentTalkHint.onclick();assert.equal(fixture.residentDialogue.hidden,false);
fixture.residentClose.onclick();assert.equal(fixture.residentDialogue.hidden,true);
console.log(JSON.stringify({testedSeconds:200,stats,solidCollisions:0,grounded:true,conversation:{lines:18,occlusion:true,range:true,facing:true,speakerPauses:true,desktopOpenAndClose:true,mobileOpenAndClose:true,healKeyRetained:true}},null,2));
