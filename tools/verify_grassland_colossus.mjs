import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import vm from 'node:vm';
import * as rules from '../src/game/grassland-colossus.ts';
import {showBossParts} from '../src/rendering/BossVisualParts.ts';

// Execute the actual legacy combat and HUD projection functions with a small deterministic arena.
// This verifies simulation and Canvas calls, not real WebGL pixels or FPS.
const src=readFileSync(new URL('../src/legacy/runtime.js',import.meta.url),'utf8');
const cut=(start,end)=>src.slice(src.indexOf(start),src.indexOf(end,src.indexOf(start)+1));
const extracted=[
  cut('function modelParts(', '\nfunction makeEnemy('),
  cut('function partCenter(', '\nfunction spawnNormal('),
  cut('function rayEll(', '\nfunction loot('),
  cut('function hurtEnemy(', '\nfunction hurtPlayer('),
  cut('function enemyAttack(', '\nclass Sound'),
  cut('function drawGrasslandCue(', '\nfunction drawFX('),
].join('\n');
const atanDist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
function fixture(){
  const log={hits:[],notice:[],materials:[],deaths:0};
  const arena=vm.createContext({
    ...rules, W:1000,H:1000,P:{x:100,y:0,z:104}, sim:1, enemies:[], projectiles:[], obstacles:[], floaters:[], deadBodies:[],
    partLabels:{head:'角',left:'左脚',right:'右脚',shell:'甲殻'}, S:{parts:{}}, TAU:2*Math.PI,
    clamp:(n,a,b)=>Math.min(b,Math.max(a,n)), lerp:(a,b,t)=>a+(b-a)*t,
    dist:atanDist, heightAt:()=>0,nearBase:()=>false,inTown:()=>false,collision:()=>false,
    norm:a=>a.map(x=>x/Math.hypot(...a)),effect:()=>0, weaponDamage:()=>10,
    addMat:(...a)=>log.materials.push(a), notice:a=>log.notice.push(a), loot:()=>log.deaths++,
    sound:{roar(){},impact(){},breakPart(){},hit(){}},burst(){},hurtPlayer:v=>log.hits.push(v),
    project:([x,y,z])=>[x+z,y+z],
  });
  const api=vm.runInContext(extracted+'\n({rayHit,modelParts,partCenter,hurtEnemy,enemyAttack,updateEnemies,drawGrasslandCue})',arena);
  function enemy(override={}){
    const e={boss:true,zone:0,type:'beetle',stage:0,name:'巨角甲虫',id:1,x:100,y:0,z:100,yaw:0,flight:0,size:6,
      speed:0,wind:0,attack:0,phase:0,flash:0,aggro:true,dead:false,hp:1000,max:1000,lv:20,parts:{},
      homeX:100,homeZ:100,...override};
    e.spec=api.modelParts(e.type);
    for(const part of e.spec)e.parts[part.id]={hp:200,broken:false};
    arena.enemies.push(e);
    return e;
  }
  const tick=dt=>{arena.sim+=dt;api.updateEnemies(dt)};
  return {arena,api,log,enemy,tick};
}

test('boss winds up without damage; exact marked stomp ring can be escaped; real hit works inside',()=>{
  for(const escape of [true,false]){
    const {arena,log,enemy,tick}=fixture();
    const e=enemy();
    tick(.016);
    assert.equal(e.attackKind,'踏みつけ');
    assert.equal(e.attackR,5.4);
    assert.equal(e.attackZ,100);
    assert.match(rules.grasslandBattleCue(e,arena.sim).label,/円の外へ/);
    tick(.6);
    assert.deepEqual(log.hits,[]);
    if(escape)arena.P.z=106;
    tick(.8);
    assert.equal(log.hits.length,escape?0:1);
    assert.equal(e.hp,e.max);
    assert.match(rules.grasslandBattleCue(e,arena.sim).label,/反撃 \+30%/);
    assert.equal(e.speed,0);
  }
});

test('poison commits to a fixed point and actually misses after lateral movement',()=>{
  const {arena,log,enemy,tick}=fixture();
  const e=enemy();
  Object.assign(arena.P,{z:118});
  tick(.016);
  assert.equal(e.attackKind,'毒弾');
  assert.equal(e.attackZ,118);
  arena.P.x=109;
  for(let i=0;i<100;i++)tick(1/60);
  assert.equal(arena.projectiles.length,1);
  assert.equal(arena.projectiles[0].vx,0);
  assert.ok(arena.projectiles[0].vz>0);
  for(let i=0;i<95;i++)tick(1/60);
  assert.deepEqual(log.hits,[]);
});

test('late-stage shockwave is either outranged or cleared by current permitted jump',()=>{
  for(const airborne of [true,false]){
    const {arena,log,enemy,tick}=fixture();
    const e=enemy({stage:2});
    e.lastGrasslandMove='踏みつけ';
    tick(.016);
    assert.equal(e.attackKind,'衝撃波');
    assert.match(rules.grasslandBattleCue(e,arena.sim).label,/ジャンプ/);
    if(airborne)arena.P.y=1.35;
    tick(1.6);
    assert.equal(log.hits.length,airborne?0:1);
  }
});

test('breaks interrupt, create material once, weaken/shrink horn, extend recovery and slow legs',()=>{
  const {arena,api,log,enemy,tick}=fixture();
  const e=enemy();
  tick(.016);
  e.parts.head.hp=10;
  api.hurtEnemy(e,'head',10,[0,0,0]);
  assert.equal(e.wind,0);
  assert.equal(e.attackKind,'');
  assert.match(rules.grasslandBattleCue(e,arena.sim).label,/角の破壊/);
  assert.equal(log.materials.length,1);
  assert.ok(rules.grasslandAttackProfile(e,'踏みつけ').radius<5.4);
  api.hurtEnemy(e,'head',2,[0,0,0]);
  assert.equal(log.materials.length,1);
  tick(.5);assert.equal(e.speed,0);assert.deepEqual(log.hits,[]);
  arena.sim+=2;
  // Directly compare actual damage of the same resolved attack without and with the horn.
  const original=enemy({x:101});
  for(const subject of [e,original]){
    Object.assign(subject,rules.lockGrasslandAttack(subject,arena.P,'踏みつけ'));
    api.enemyAttack(subject);
  }
  assert.equal(log.hits.length,2);
  assert.ok(Math.abs(log.hits[0]/log.hits[1]-.68)<1e-12);
  e.parts.left.hp=10;
  api.hurtEnemy(e,'left',12,[0,0,0]);
  assert.match(rules.grasslandBattleCue(e,arena.sim).label,/脚の破壊/);
  assert.equal(rules.grasslandAttackProfile(e,'踏みつけ').recovery,1.43);
  arena.enemies=[e];
  arena.P.z=115; arena.sim+=3; e.attack=10;
  tick(.016);
  assert.equal(e.speed,(2.5+6*.025)*.5);
  assert.ok(e.z>100);
});

test('shell hides its occluding hitbox, exposes the GLB-aligned core while preserving torso hits',()=>{
  const {arena,api,enemy}=fixture();
  const e=enemy();
  const trace=(y,z)=>api.rayHit([100,y,z],[0,0,1],25,false).p;
  assert.equal(trace(2.35,95),'shell');
  e.parts.shell.hp=10;
  api.hurtEnemy(e,'shell',10,[0,0,0]);
  assert.equal(trace(2.35,95),'core');
  assert.equal(trace(1.4,95),'shell');
  assert.match(rules.grasslandBattleCue(e,arena.sim).label,/橙色の核/);
  for(const strong of [false,true]){
    if(strong)rules.startGrasslandRecovery(e,arena.sim,1,'攻撃後');
    let hp=e.hp;api.hurtEnemy(e,'core',10,[0,0,0]);assert.equal(hp-e.hp,25);
    hp=e.hp;api.hurtEnemy(e,'shell',10,[0,0,0]);assert.equal(hp-e.hp,strong?13:10);
  }
});

test('boss keeps existing phase transition and loot paths; other enemies do not recover and retain aim tracking',()=>{
  const {arena,api,log,enemy}=fixture();
  const e=enemy({hp:755});
  Object.assign(e,rules.lockGrasslandAttack(e,arena.P,'踏みつけ'));
  api.hurtEnemy(e,'left',10,[0,0,0]);
  assert.equal(e.stage,1);assert.equal(e.wind,0);
  api.hurtEnemy(e,'left',99999,[0,0,0]);assert.equal(log.deaths,1);
  for(const other of [enemy({zone:1}),enemy({boss:false}),enemy({type:'dragon'})]){
    other.attackKind='毒弾';
    other.attackX=other.x;other.attackZ=other.z;other.attackY=1;
    api.enemyAttack(other);
    assert.equal(other.recoveryUntil,undefined);
    assert.ok(arena.projectiles.at(-1).vz>0);
  }
});

test('first-boss cues render distinct shapes and breaks toggle established model groups',()=>{
  const {arena,api,enemy,tick}=fixture();
  const e=enemy();
  const writes=[];
  const c=new Proxy({},{
    get:(obj,key)=>obj[key]??((...args)=>writes.push([key,...args])),
    set:(obj,key,val)=>(obj[key]=val,writes.push([key,val]),true)
  });
  tick(.016);
  api.drawGrasslandCue(c,e,[],800,600,1);
  assert.equal(writes.filter(w=>w[0]==='stroke').length,2);
  assert.ok(writes.some(w=>w[0]==='fill'));
  writes.length=0;
  tick(1.4);
  api.drawGrasslandCue(c,e,[],800,600,1);
  assert.ok(writes.some(w=>w[0]==='fillText'&&w[1]==='反撃の隙'));
  const nodes=new Map();
  showBossParts('boss',part=>['shell','head','left'].includes(part),(node,v)=>nodes.set(node,v));
  assert.equal(nodes.get('Carapace'),false);
  assert.equal(nodes.get('Great_Horn'),false);
  assert.equal(nodes.get('L_Front_Femur'),false);
  assert.equal(nodes.get('R_Front_Femur'),true);
  assert.equal(nodes.get('Exposed_Core'),true);
});
