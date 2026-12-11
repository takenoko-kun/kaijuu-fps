import assert from 'node:assert/strict';
import { test } from 'node:test';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';
import {
  ABILITY_POINTS_PER_LEVEL, availableStatPoints, fieldHealRate,
  FOOT_SPEED_KMH, footSpeedWithModifiersKmh, JUMP_LIMIT, normalizeAbilities, STAT_GAIN, travelMaxKmh, weaponInterval, weaponReloadSeconds,
} from '../src/game/hunter-balance.ts';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const compiled=await build({entryPoints:[path.join(root,'src/game/skill-grid.ts')],bundle:true,format:'esm',write:false});
const { GRID_ROOT, GRID_COLUMNS, GRID_ROWS, SKILL_NODES, SKILL_BY_ID, rankOf, migrateSkillRanks, skillAmount, skillGate, skillEffect }=
  await import('data:text/javascript;base64,'+Buffer.from(compiled.outputFiles[0].contents).toString('base64'));
const runtime=fs.readFileSync(path.join(root,'src/legacy/runtime.js'),'utf8');
const block = (start,end) => runtime.slice(runtime.indexOf(start),runtime.indexOf(end));
const check=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,`${a} != ${b}`);
const fresh=normalizeAbilities({},0).stats;
const screenshot={atk:0,def:0,hp:0,speed:25,jump:0,rate:80,reload:67,crit:0,regen:0,luck:0};

test('every remaining per-point value is one tenth, not a second reduction of points earned',()=>{
  const old={atk:.035,def:2,hp:12,jump:.24,crit:.004,luck:.009};
  for(const k of Object.keys(old)) check(STAT_GAIN[k]*10,old[k]);
  assert.equal(ABILITY_POINTS_PER_LEVEL,5);
});
test('preserve retained allocations and refund only removed abilities, once',()=>{
  assert.deepEqual(normalizeAbilities(screenshot,128),{stats:fresh,sp:300});
  const migrated=normalizeAbilities({...screenshot,atk:17,hp:11,regen:6},128);
  assert.equal(migrated.sp,306);
  assert.deepEqual(migrated.stats,{...fresh,atk:17,hp:11});
  const reloaded=JSON.parse(JSON.stringify(migrated));
  assert.deepEqual(normalizeAbilities(reloaded.stats,reloaded.sp),migrated);
});
test('retired or malformed indices cannot receive points; caps still work after the growth change',()=>{
  for(const k of ['speed','rate','reload','regen','__proto__','constructor']) assert.equal(availableStatPoints(k,fresh,5),0);
  assert.equal(availableStatPoints('atk',fresh,31),31);
  assert.equal(availableStatPoints('jump',fresh,999999),80);
  assert.equal(availableStatPoints('jump',{...fresh,jump:1000},999999),0);
  assert.equal(normalizeAbilities({jump:1000},0).stats.jump,1000);
  assert.equal(availableStatPoints('crit',{...fresh,crit:1649},20),1);
  assert.equal(availableStatPoints('luck',{...fresh,luck:823},50),0);
  assert.deepEqual(normalizeAbilities({hp:-5,speed:null,atk:6.7,rate:'20',regen:2},-1),{stats:{...fresh,atk:6},sp:2});
});
test('only vehicles use the speed setting; zero or old pace cannot alter base foot speed',()=>{
  for(const pace of [0,40,65,100,200]) assert.equal(travelMaxKmh(undefined,pace),20);
  check(travelMaxKmh(45,65),29.25);
  check(travelMaxKmh(120,100),120);
});
test('actual game formulas use removed-stat-independent weapon timing and base walking speed',()=>{
  const keys=['FOOT_SPEED_KMH','STAT_GAIN','CRIT_LIMIT','LUCK_LIMIT','JUMP_LIMIT','weaponInterval','weaponReloadSeconds','skillAmount','activeWeapon','activeWeaponLevel','equippedArmorDefense','armorCatalog','armorLoadout'];
  const formulas=new Function('S','WEAP','ARM',...keys, block('const xpNeed=', 'function save()')+
   'return {walkMax,maxHP,jumpHeight,weaponDamage,armorDef,critChance,luckChance,rate,reloadTime};');
  const props=[FOOT_SPEED_KMH,STAT_GAIN,.7,.8,JUMP_LIMIT,weaponInterval,weaponReloadSeconds,skillAmount];
  const state={stats:{...screenshot,atk:1,def:1,hp:1,jump:1,crit:1,luck:1},skills:{},buffs:{},weapon:0,weapons:[1],armorSel:0,armor:[1]};
  const weapon={rate:.09,reload:1.2,damage:13};
  const f=formulas(state,[weapon],[{def:0}],...props,()=>weapon,()=>1,()=>0,{},()=>({}));
  check(f.walkMax(),20);
  check(f.maxHP(),101.2);check(f.jumpHeight(),1.124);
  check(f.weaponDamage(),13*1.0035);check(f.armorDef(),.2);
  check(f.critChance(),.0404);check(f.luckChance(),.0609);
  check(f.rate(),.09);check(f.reloadTime(),1.2);
  state.skills.quickReload=true;check(f.rate(),.09);check(f.reloadTime(),.96);
  state.skills.quickReload=2;check(f.reloadTime(),.90);
  state.skills.quickReload=1;
  state.buffs.stim=30;check(f.walkMax(),20);check(f.jumpHeight(),1.124*1.18);check(f.weaponDamage(),13*1.0035*1.08);
  state.stats.jump=1000;check(f.jumpHeight(),3);
  state.buffs.stim=0;check(f.jumpHeight(),3);
  state.skills.vital=true;check(f.maxHP(),126.5);
  check(f.reloadTime({reload:2.4}),1.92);
});
test('field regeneration needs its skill and the existing no-hit delay',()=>{
  check(fieldHealRate(0,90),0);
  check(fieldHealRate(1.2,4),0);
  check(fieldHealRate(1.2,4.01),1.2);
  check(fieldHealRate(2,20),2);
  assert.match(runtime,/fieldHealRate\(effect\('fieldRegen'\),sim-lastHit\)/);
});
test('retirement is also enforced by the save loader, UI, and point spend action',()=>{
  assert.match(runtime,/\.\.\.normalizeAbilities\(d\.stats,d\.sp\)/);
  assert.match(runtime,/const available=availableStatPoints\(k,S\.stats,S\.sp\)/);
  const cards=block('const STAT=','const SK=');
  for(const key of ['speed','rate','reload','regen']) assert.ok(!cards.includes(`['${key}',`));
  const menu=block("if(tab==='stats'){","else if(tab==='settings')");
  assert.match(menu,/travel|徒歩の基本速度/);
  const forgeView=fs.readFileSync(path.join(root,'src/game/weapon-workshop-view.ts'),'utf8');
  assert.match(menu,/reloadTime,art:weaponArtAssets/);
  assert.match(forgeView,/射撃間隔[^\n]*w.rate/);
  assert.match(forgeView,/装填時間[^\n]*m.reloadTime\(w\)/);
  assert.match(runtime,/let max=travelMaxKmh\(VEH\[mount\]\?\.speed,S\.pace\)/);
});

test('the actual player step reaches 20 km/h on foot and ticks recovery only with the skill',()=>{
  const source=block('function footMovementFactor()', 'function tick(dt)');
  const setup=`
  const noop=()=>{}, sound=new Proxy({}, {get:()=>noop});
  const clamp=(n,lo,hi)=>Math.min(hi,Math.max(lo,n)),lerp=(a,b,k)=>a+(b-a)*k;
  const W=10000,H=10000,TAU=Math.PI*2,VEH=[{speed:45}],WEAP=[{mag:12}],mount=opts.vehicle?0:-1;
  const S={pace:40,buffs:{stim:30},discovered:[0],weapon:0}, keys={KeyW:true,ShiftLeft:true,ControlLeft:opts.precise};
  const P={x:500,z:500,y:0,yaw:0,vx:0,vz:0,vy:0,speed:0,phase:0,ground:true,jumps:0,hp:50};
  const direction=()=>[0,0,1], skill=k=>k==='dash'&&opts.dash, effect=k=>k==='fieldRegen'?(opts.regen||0):k==='dash'?3:0;
  const nearBase=()=>false, waterAt=()=>opts.water?{y:0}:null, zoneAt=()=>({i:0});
  const onDeck=()=>false, collision=()=>false, heightAt=()=>0, floorAt=()=>0, maxHP=()=>100, jumpHeight=()=>1.1;
  const burst=noop, cancelMount=noop, aim=opts.aim, fire=false, joyX=0, joyY=0, lastHit=0;
  let glideHoldTime=0,gliding=false;const GLIDE_HOLD_SECONDS=.15;
  let sim=opts.sim??10, healCD=0,dashCD=0,secondCD=0,dashTime=0,recall=0,deadTimer=0;
  let jumpPending=false, shootTimer=0,reloading=0,ammo=12,muzzle=0,recoil=0,
      gunAimBlend=0,gunSpin=0,gunSwayX=0,hitFlash=0,damageFlash=0,toastTime=0;
  `;
  const play=new Function('opts','travelMaxKmh','fieldHealRate','footSpeedWithModifiersKmh',setup+source+`
    if(opts.dash)abilityDash();
    const dt=1/60;for(let i=0;i<(opts.steps??180);i++)stepPlayer(dt);
    return {speed:P.speed*3.6,hp:P.hp};
  `);
  const run=opts=>play(opts,travelMaxKmh,fieldHealRate,footSpeedWithModifiersKmh);
  const about=(a,b)=>assert.ok(Math.abs(a-b)<.06,`${a} != ${b}`);
  about(run({}).speed,20);
  about(run({aim:true}).speed,13.2);
  about(run({precise:true}).speed,9);
  about(run({water:true}).speed,9.6);
  about(run({vehicle:true}).speed,18);
  about(run({dash:true,steps:12}).speed,30);
  about(run({dash:true,aim:true,steps:12}).speed,23.2);
  about(run({dash:true,precise:true,steps:12}).speed,19);
  about(run({dash:true,water:true,steps:12}).speed,19.6);
  about(run({dash:true}).speed,20);
  about(run({vehicle:true,dash:true}).speed,18);
  check(run({}).hp,50);
  check(run({regen:1.2,sim:4}).hp,50);
  check(run({regen:1.2,sim:4.1}).hp,53.6);
});

test('all 14 nodes have a unique cell and a reachable orthogonal path from the center',()=>{
  assert.equal(SKILL_NODES.length,14);
  const occupied=new Set([`${GRID_ROOT.x},${GRID_ROOT.y}`]);
  for(const node of SKILL_NODES){
    assert.ok(node.x>=0&&node.x<GRID_COLUMNS&&node.y>=0&&node.y<GRID_ROWS);
    const xy=`${node.x},${node.y}`;
    assert.ok(!occupied.has(xy), node.id);occupied.add(xy);
    const parent=node.parent?SKILL_BY_ID.get(node.parent):GRID_ROOT;
    assert.ok(parent,node.id);
    assert.equal(Math.abs(node.x-parent.x)+Math.abs(node.y-parent.y),1,node.id);
    let n=node,path=new Set();
    while(n.parent){
      assert.ok(!path.has(n.id),'cycle at '+n.id);path.add(n.id);
      n=SKILL_BY_ID.get(n.parent);
    }
  }
});
test('the immediately preceding rank unlocks the route and every rank has gameplay data',()=>{
  const power=SKILL_BY_ID.get('power'),breaker=SKILL_BY_ID.get('breaker'),quick=SKILL_BY_ID.get('quickReload');
  assert.ok(skillGate(power,{},1,1).canSpend);
  assert.ok(!skillGate(breaker,{},61,60).canSpend);
  assert.ok(!skillGate(breaker,{power:1},4,60).canSpend);
  assert.ok(skillGate(breaker,{power:1},5,1).canSpend);
  assert.ok(skillGate(quick,{power:1},2,1).canSpend);
  assert.ok(!skillGate(power,{power:5},61,10).canSpend);
  assert.ok(!skillGate(power,{power:4},61,0).canSpend);
  assert.equal(SKILL_BY_ID.get('double').ranks.length,1);
  for(const node of SKILL_NODES){
    for(let i=1;i<=node.ranks.length;i++){
      assert.equal(skillAmount({[node.id]:i},node.id),node.ranks[i-1]);
      assert.notEqual(skillEffect(node,i),skillEffect(node,i-1));
    }
    assert.match(runtime,new RegExp(`(?:skill|effect)\\('${node.id}'\\)`));
  }
});
test('boolean skills become Lv.1 and rank numbers persist without point churn',()=>{
  const old={power:true,heal:true,guard:false,dash:2,hover:99,nope:true};
  const save=migrateSkillRanks(old);
  assert.deepEqual(save,{power:1,dash:2,hover:3,heal:1});
  assert.deepEqual(migrateSkillRanks(save),save);
  assert.equal(rankOf(old,SKILL_BY_ID.get('power')),1);
  assert.match(runtime,/skills:migrateSkillRanks\(d.skills\)/);
  assert.match(runtime,/S.kp\+=Object.values\(S.skills\).reduce/);
});
