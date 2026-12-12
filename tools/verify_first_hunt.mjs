import assert from "node:assert/strict";
import { test } from "node:test";
import { readFile } from "node:fs/promises";
import vm from "node:vm";
import ts from "typescript";
import { firstHuntGuide, readFirstHuntDone, FIRST_HUNT_WEAPON } from "../src/game/first-hunt.ts";
import { WEAPON_CATEGORIES } from "../src/game/weapon-categories.ts";
import { buildWeaponCatalog, migrateArsenal } from "../src/game/weapon-workshop.ts";
import { ABILITY_POINTS_PER_LEVEL } from "../src/game/hunter-balance.ts";

const runtime = await readFile(new URL("../src/legacy/runtime.js",import.meta.url),"utf8");
const ast=ts.createSourceFile("runtime.js",runtime,ts.ScriptTarget.Latest,true,ts.ScriptKind.JS);
const codeNames=["loot","gainXP","addMat","afford","spend","weaponForgeRecipe","menuAction","selectWeapon","save","renderFirstHuntGuide"];
const functions=codeNames.map(name=>{
 const code=ast.statements.find(s=>ts.isFunctionDeclaration(s)&&s.name?.text===name);
 assert.ok(code,"runtime "+name);return code.getText(ast);
}).join("\n");
const ARSENAL=buildWeaponCatalog(WEAPON_CATEGORIES);
const recipe=ARSENAL.find(w=>w.id===FIRST_HUNT_WEAPON);
const names={shell:"甲殻",fang:"牙",z0:"草原の甲殻"};
const textName=id=>names[id]??id;
const town={playing:true,zone:0,nearTown:true,nearForge:false};
const inField={...town,nearTown:false};
const get=(s,f=town)=>firstHuntGuide(s,f,recipe,textName);
const old={lv:1,mat:{},clears:[0],discovered:[0],weaponId:"standard-0",ownedWeapons:{"standard-0":1}};

test("first-hunt hints come from the existing first SMG recipe and remain optional",()=>{
 assert.equal(recipe.lv,2);
 assert.deepEqual(recipe.cost,{shell:3,fang:2,z0:2});
 const a=get(old);
 assert.equal(a.stage,"hunt");
 assert.match(a.text,/甲殻 3個.*牙 2個.*草原の甲殻 2個.*Lv\.2/);
 const ready={...old,lv:2,mat:{shell:3,fang:2,z0:2}};
 assert.equal(get(ready,inField).stage,"forge");
 assert.match(get(ready,inField).text,/帰還/);
 assert.match(get(ready,{...town,nearForge:true}).text,/鍛冶屋/);
 assert.equal(get(ready,{...town,playing:false}),null);
 assert.equal(get(ready,{...town,isDead:true}),null);
});

test("do not force experienced saves to replay the tutorial",()=>{
 for (const s of [{lv:7},{clears:[1]},{discovered:[0,1]},{firstHuntDone:true}]) {
   assert.equal(readFirstHuntDone(s),true);assert.equal(get({...old,...s}),null);
 }
 assert.equal(readFirstHuntDone(old),false);
 const crafted={...old,ownedWeapons:{"standard-0":1,"standard-1":1}};
 assert.equal(get(crafted).stage,"equip");
 const equipped={...crafted,weaponId:"standard-1"};
 assert.equal(get(equipped).stage,"redeploy");
 assert.equal(get(equipped,inField).stage,"complete");
 assert.equal(get({...equipped,firstHuntDone:true},inField),null);
});

test("runtime progression: real loot → craft → equip → leave town → restart from saved state",()=>{
 const data=new Map(), notices=[];
 const nodes=Object.fromEntries(["firstHuntGuide","firstHuntTitle","firstHuntText"].map(k=>[k,{textContent:"",hidden:true}]));
 const r=vm.runInNewContext(`
 const SAVE='isolated-test', debugResetPending=false;
 const nearBase=()=>P.x===0,inTown=nearBase,nearForge=nearBase;
 const Z=[{mat:'草原の甲殻'}], matName=materialName;
 let state='play', tab='gear', forgeSelection={weapon:'standard-1',category:1};
 let P={x:12,z:4,hp:100};
 let ammo=12,reloading=0,shootTimer=0,deadTimer=0;
 let S={...makeSave(), weapons:[1,0,0,0,0,0,0,0,0,0],kills:[0],quests:[0],species:{},best:{},
   xp:0,sp:0,kp:0,firstHuntDone:false};
 const sim=120,storedAmmo=new Map(),WEAPON_BY_ID=new Map(ARSENAL.map(w=>[w.id,w]));
 const localStorage={getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,v)};
 const sound={bossKill(){},level(){}},notice=s=>notices.push(s),menuRender=()=>{},hud=()=>renderFirstHuntGuide({i:0}),$=id=>nodes[id];
 const maxHP=()=>100,luckChance=()=>.06,effect=()=>0,xpNeed=()=>Math.ceil(28+S.lv*8+Math.pow(S.lv,1.25)*.8);
 const costUp=()=>{throw Error('not a first craft');};
 ${functions}
 // Lock at Lv.1, then require actually earned inventory near the forge.
 P.x=0;menuAction('forge-weapon:standard-1');
 const deniedAtStart=!S.ownedWeapons['standard-1'];
 P.x=12;
 for(let i=0;i<3;i++)loot({zone:0,name:'草原甲虫',lv:1,index:0,type:'beetle',boss:false});
 const readyLv=S.lv, earned={...S.mat}, kills=S.kills[0];
 menuAction('forge-weapon:standard-1');
 const awayDenied=!S.ownedWeapons['standard-1'];
 P.x=0;hud();
 const titleBefore=nodes.firstHuntTitle.textContent;
 menuAction('forge-weapon:standard-1');
 const costsPaid={...S.mat};hud();
 const titleCrafted=nodes.firstHuntTitle.textContent;
 tab='inventory';menuAction('equip-weapon:standard-1');
 const titleEquipped=nodes.firstHuntTitle.textContent;
 const notPremature=S.firstHuntDone===false;
 P.x=12;hud();const hidden=nodes.firstHuntGuide.hidden;
 const reloaded=JSON.parse(localStorage.getItem(SAVE));
 ({deniedAtStart,awayDenied,earned,costsPaid,kills,readyLv,titleBefore,titleCrafted,titleEquipped,notPremature,hidden,reloaded});
 `,{data,notices,nodes,ARSENAL,firstHuntGuide,FIRST_HUNT_WEAPON,materialName:textName,ABILITY_POINTS_PER_LEVEL,
   Math:Object.assign(Object.create(Math),{random:()=>.5}),makeSave:()=>({...structuredClone(old),...migrateArsenal(old,ARSENAL)})});
 assert.ok(r.deniedAtStart&&r.awayDenied&&r.notPremature);
 assert.equal(r.kills,3);assert.equal(r.readyLv,2);
 assert.equal(r.earned.shell,3);assert.equal(r.earned.fang,3);assert.equal(r.earned.z0,3);
 assert.equal(r.costsPaid.shell,0);assert.equal(r.costsPaid.fang,1);assert.equal(r.costsPaid.z0,1);
 assert.match(r.titleBefore,/開拓者SMGを製造/);
 assert.match(r.titleCrafted,/作った武器を装備/);
 assert.match(r.titleEquipped,/再出撃/);
 assert.equal(r.reloaded.weaponId,"standard-1");
 assert.ok(r.hidden&&r.reloaded.firstHuntDone&&r.reloaded.ownedWeapons["standard-1"]===1);
 assert.equal(get(r.reloaded,inField),null);
 assert.match(runtime,/firstHuntDone:readFirstHuntDone\(d\)/);
});
