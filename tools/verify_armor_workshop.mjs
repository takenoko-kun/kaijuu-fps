import assert from "node:assert/strict";
import { test } from "node:test";
import { readFile } from "node:fs/promises";
import { build } from "esbuild";
import {
  ARMOR_SLOTS, STARTER_ARMOR, readArmorKit, makeArmorCatalog,
  setArmorSlot, equippedArmorDefense, armorRecipe, forgeArmorItem,
} from "../src/game/armor-kit.ts";

const runtime = await readFile(new URL("../src/legacy/runtime.js", import.meta.url), "utf8");
const uiBundle = await build({entryPoints:[new URL("../src/game/armor-workshop.ts",import.meta.url).pathname],
  bundle:true, format:"esm", write:false});
const { renderArmorWorkshop } = await import("data:text/javascript;base64," +
  Buffer.from(uiBundle.outputFiles[0].contents).toString("base64"));
const levels=[1,10,25,50,100,200,350,500,750,1000];
const names=["草原","森林","廃墟住宅街","都心","砂漠","雪原","火山","深淵","災厄","未知の領域"];
const legacy=[{name:"ハンター服",def:0,lv:1,cost:{}}, ...names.map((name,i)=>
  ({name:name+"の装甲",def:Math.round(3+levels[i]*.75),lv:levels[i],
    cost:{["z"+i]:i?8:4,shell:3+i*3,...(i>2?{core:i-1}:{})}}))];
const catalog=makeArmorCatalog(legacy,names.map(name=>({name,mat:name+"の甲殻"})));
const eq=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,`${a} != ${b}`);
const empty=()=>readArmorKit(catalog,{});

test("all nine slots validated and 73 unique entries including every armor type",()=>{
  assert.deepEqual(ARMOR_SLOTS.map(x=>x.name), ["頭","服","右手","左手","ズボン","靴","ネックレス","指輪左","指輪右"]);
  assert.equal(catalog.size,73);
  for(const {kind} of ARMOR_SLOTS){
    assert.ok([...catalog.values()].filter(piece=>piece.kind===kind).length>=10);
  }
  const starter=empty();
  assert.deepEqual(starter.owned, { [STARTER_ARMOR]:1 });
  assert.equal(starter.equipped.body,STARTER_ARMOR);
});
test("V49 arrays migrate only into 服 and keep exact equipped defense, ownership and ranks",()=>{
  const kit=readArmorKit(catalog,{armor:[1,4,0,7],armorSel:3});
  assert.deepEqual(kit.owned,{"body-0":1,"body-1":4,"body-3":7});
  assert.equal(kit.equipped.body,"body-3");
  assert.ok(ARMOR_SLOTS.filter(slot=>slot.id!=="body").every(slot=>kit.equipped[slot.id]===null));
  eq(equippedArmorDefense(catalog,kit),legacy[3].def*(1+.18*6));
  assert.deepEqual(readArmorKit(catalog,{armorKit:JSON.parse(JSON.stringify(kit))}),kit);
});
test("all nine equipment slots can hold a compatible piece simultaneously",()=>{
  const kit=empty();
  const loadout={head:"head-1",body:"body-1",rightHand:"hand-1",leftHand:"hand-field",
    legs:"legs-1",feet:"feet-1",neck:"neck-1",leftRing:"ring-1",rightRing:"ring-field"};
  for(const [slot,id] of Object.entries(loadout)){
    assert.ok(forgeArmorItem(catalog.get(id),kit,1,true,()=>true));
    assert.ok(setArmorSlot(catalog,kit,slot,id),slot);
  }
  assert.deepEqual(kit.equipped,loadout);
  eq(equippedArmorDefense(catalog,kit),Object.values(loadout).reduce((def,id)=>def+catalog.get(id).def,0));
});
test("hands/rings use either side, never equip one item twice, and reject wrong/unowned gear",()=>{
  const kit=empty();
  kit.owned["hand-1"]=1;kit.owned["hand-field"]=1;kit.owned["ring-1"]=1;kit.owned["ring-field"]=1;
  assert.ok(setArmorSlot(catalog,kit,"rightHand","hand-1"));
  assert.ok(setArmorSlot(catalog,kit,"leftHand","hand-1"));
  assert.equal(kit.equipped.rightHand,null);
  assert.ok(setArmorSlot(catalog,kit,"rightHand","hand-field"));
  assert.ok(setArmorSlot(catalog,kit,"leftRing","ring-field"));
  assert.ok(setArmorSlot(catalog,kit,"rightRing","ring-field"));
  assert.equal(kit.equipped.leftRing,null);
  assert.ok(setArmorSlot(catalog,kit,"leftRing","ring-1"));
  assert.equal(setArmorSlot(catalog,kit,"leftRing","hand-1"),false);
  assert.equal(setArmorSlot(catalog,kit,"neck","neck-1"),false);
  assert.equal(setArmorSlot(catalog,kit,"__proto__",null),false);
  eq(equippedArmorDefense(catalog,kit),1);
  assert.ok(setArmorSlot(catalog,kit,"body",null));
  assert.equal(readArmorKit(catalog,{armorKit:kit}).equipped.body,null);
  const damaged={...kit,equipped:{...kit.equipped,rightHand:"hand-1",leftHand:"hand-1",neck:"hand-1"}};
  assert.equal(readArmorKit(catalog,{armorKit:damaged}).equipped.leftHand,null);
  assert.equal(readArmorKit(catalog,{armorKit:damaged}).equipped.neck,null);
});
test("crafting requires recipe, level, and town and upgrades existing pieces",()=>{
  const kit=empty(), item=catalog.get("body-1");
  const funds={shell:30,z0:20,bone:20};
  let spent=0;
  const spend=cost=>{
    if(!Object.entries(cost).every(([k,v])=>funds[k]>=v))return false;
    spent++;
    for(const [k,v] of Object.entries(cost))funds[k]-=v;
    return true;
  };
  assert.equal(forgeArmorItem(item,kit,1,false,spend),false);
  assert.equal(forgeArmorItem(catalog.get("body-2"),kit,1,true,spend),false);
  assert.equal(forgeArmorItem(catalog.get(STARTER_ARMOR),kit,1,true,spend),false);
  assert.equal(spent,0);
  assert.ok(forgeArmorItem(item,kit,1,true,spend));
  assert.equal(kit.owned[item.id],1);
  assert.deepEqual(armorRecipe(item,1),{shell:5,bone:2,z0:4});
  assert.ok(forgeArmorItem(item,kit,1,true,spend));
  assert.equal(kit.owned[item.id],2);
  eq(equippedArmorDefense(catalog,kit),0);
  assert.ok(setArmorSlot(catalog,kit,"body",item.id));
  eq(equippedArmorDefense(catalog,kit),item.def*1.18);
  assert.equal(spent,2);
  assert.deepEqual(funds,{shell:22,z0:12,bone:18});
  assert.equal(forgeArmorItem(item,kit,1,true,()=>false),false);
  assert.equal(kit.owned[item.id],2);
});
test("inventory and forge render separate, slot filter provides left/right-specific actions",()=>{
  const kit=empty();
  kit.owned["hand-1"]=1;
  const screen=(mode,target="all",atBase=true)=>renderArmorWorkshop({
    catalog,kit,mode,target,atBase,lv:1,afford:()=>true,costHtml:()=>"",
    button:(label,action,disabled)=>`<button data-action="${action}"${disabled?" disabled":""}>${label}</button>`,
  });
  const all=screen("inventory");
  assert.equal((all.match(/armor-slot-pick/g)||[]).length,9);
  assert.match(all,/data-action="armor-equip:leftHand:hand-1"/);
  assert.match(all,/data-action="armor-equip:rightHand:hand-1"/);
  assert.doesNotMatch(all,/data-armor-id="head-1"/);
  const left=screen("inventory","leftHand");
  assert.match(left,/data-action="armor-equip:leftHand:hand-1"/);
  assert.doesNotMatch(left,/armor-equip:rightHand|data-armor-id="body-0"/);
  const forge=screen("forge","rightRing",false);
  assert.match(forge,/armor-forge:ring-1" disabled/);
  assert.doesNotMatch(forge,/data-armor-id="body-0"|armor-equip/);
  assert.match(screen("inventory","neck"),/この部位の所持防具はありません/);
});
test("runtime receives new workshop actions and computes defense from the armor kit",()=>{
  assert.match(runtime,/if\(t\.startsWith\('armor-'\)\)\{armorWorkshopAction/);
  assert.match(runtime,/if\(t==='armor'\|\|\(t==='craft'&&k==='armor'\)\)return/);
  assert.match(runtime,/body\.innerHTML=renderArmorWorkshop\(\{/);
  const kit=readArmorKit(catalog,{armor:[1,4],armorSel:1});
  const formula=runtime.match(/const armorDef=\(\)=>([^;]+);/)?.[1];
  assert.ok(formula);
  const run=new Function("armorCatalog","armorLoadout","equippedArmorDefense","S","STAT_GAIN",`return ${formula};`);
  eq(run(catalog,()=>kit,equippedArmorDefense,{stats:{def:2}},{def:.2}),legacy[1].def*(1+.18*3)+.4);
});
