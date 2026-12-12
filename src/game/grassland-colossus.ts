/** Readable attack and break windows for the grassland's first colossus only.
 * All timers are simulation-local; nothing is added to saves, loot or progression.
 */
const profiles = {
  "踏みつけ": { wind:1.35, radius:5.4, height:1.55, recovery:1.18, hint:"円の外へ", projectile:false },
  "毒弾": { wind:1.65, radius:0, height:0, recovery:1.28, hint:"照準が止まったら横へ", projectile:true },
  "衝撃波": { wind:1.7, radius:7.8, height:1.05, recovery:1.50, hint:"円の外へ、またはジャンプ", projectile:false },
} as const;
export type GrasslandMove = keyof typeof profiles;
type Part = { broken?: boolean };
type ProfileSource = { stage: number; parts: Record<string,Part | undefined> };
type Point = { x:number; y:number; z:number };
type Identity = { zone:number; boss:boolean; type?:string };
type Recovery = { recoveryUntil?:number; dead?:boolean };
type Combatant = Recovery & ProfileSource & {
  wind:number; windTotal?:number; attackKind?:string; attack:number; speed:number;
  recoveryStart?:number; recoveryCause?:string; impactTime?:number;
};
export const GRASSLAND_EXPOSURE_MULTIPLIER = 1.30;
export const GRASSLAND_CHASE_DISTANCE = 4.35;
export const GRASSLAND_STOMP_DISTANCE = 5.35;
export const GRASSLAND_SHOCK_DISTANCE = 7.5;

export function isGrasslandColossus(e:Identity):boolean {
  return e.boss && e.zone===0 && (e.type===undefined || e.type==="beetle");
}

export function grasslandMove(kind?:string):GrasslandMove | undefined {
  return kind && Object.hasOwn(profiles,kind) ? kind as GrasslandMove : undefined;
}

export function pickGrasslandMove(e:ProfileSource, distance:number, previous?:string):GrasslandMove {
  const moves:GrasslandMove[]=[];
  if(distance<=GRASSLAND_STOMP_DISTANCE) moves.push("踏みつけ");
  if(e.stage>=2 && distance<=GRASSLAND_SHOCK_DISTANCE) moves.push("衝撃波");
  moves.push("毒弾");
  return moves[(moves.indexOf(grasslandMove(previous) ?? "毒弾")+1)%moves.length]!;
}

export function grasslandAttackProfile(e:ProfileSource, kind:GrasslandMove) {
  const profile=profiles[kind], horn=!!e.parts.head?.broken;
  const brokenLegs=Number(!!e.parts.left?.broken)+Number(!!e.parts.right?.broken);
  return {
    ...profile,
    wind:Math.max(1.12,profile.wind/(1+e.stage*.10)),
    radius:profile.radius*(horn?.82:1),
    recovery:profile.recovery+brokenLegs*.25,
  };
}

export function lockGrasslandAttack(e:ProfileSource & Point,p:Point,kind:GrasslandMove) {
  const profile=grasslandAttackProfile(e,kind);
  return { attackR:profile.radius, attackHeight:profile.height,
    attackX:profile.projectile?p.x:e.x, attackY:profile.projectile?p.y+1:e.y, attackZ:profile.projectile?p.z:e.z,
    wind:profile.wind, windTotal:profile.wind, attackKind:kind, lastGrasslandMove:kind, speed:0 };
}

export function isGrasslandRecovering(e:Recovery,sim:number):boolean {
  return !e.dead && (e.recoveryUntil ?? 0)>sim;
}
export function startGrasslandRecovery(e:Combatant,sim:number,seconds:number,cause:string) {
  if((e.recoveryUntil??0)>sim+seconds) return;
  e.recoveryStart=sim;
  e.recoveryUntil=sim+seconds;
  e.recoveryCause=cause;
  e.speed=0;
}
export function breakGrasslandPart(e:Combatant,sim:number,part:string):string | undefined {
  if(part==="shell") return "甲殻の下の橙色の核が露出！";
  if(part!=="head" && part!=="left" && part!=="right") return;
  e.wind=0;
  e.attackKind="";
  e.impactTime=undefined;
  e.attack=Math.max(.6,e.attack);
  const horn=part==="head";
  startGrasslandRecovery(e,sim,horn?1.65:1.85,horn?"角の破壊":"脚の破壊");
  return horn?"角を破壊：攻撃が弱まり、危険範囲が縮小！":"脚を破壊：動きが遅くなり、反撃の隙が延長！";
}
export function grasslandHitDamage(e:Recovery,sim:number,part:string,damage:number):number {
  // A broken shell's core already has its own multiplier and does not stack with this bonus.
  return part!=="core" && isGrasslandRecovering(e,sim)?damage*GRASSLAND_EXPOSURE_MULTIPLIER:damage;
}

export function grasslandBattleCue(e:Combatant & {name:string},sim:number) {
  const move=grasslandMove(e.attackKind);
  if(e.wind>0 && move){
    const hint=profiles[move].hint,remaining=Math.max(0,Math.ceil(e.wind*10)/10).toFixed(1);
    return { mode:"wind", label:`${e.name}：${move}まで ${remaining}秒｜${hint}` } as const;
  }
  if(isGrasslandRecovering(e,sim)){
    return { mode:"recovery", label:`${e.name}：${e.recoveryCause}の隙｜反撃 +30%${e.parts.shell?.broken?"・橙の核は弱点":""}` } as const;
  }
  if(e.parts.shell?.broken) {
    return {mode:"core",label:`${e.name}：甲殻破壊｜背中の橙色の核が弱点`} as const;
  }
  return null;
}

/** Converted from the metre-scale Exposed_Core and Thorax_Rig meshes in the 6-metre GLB. */
export const GRASSLAND_CORE = {x:0,y:2.18/6,z:-.56/6};
export const GRASSLAND_CORE_RADII = [.64/6,.42/6,.78/6] as const;
export const GRASSLAND_BODY = {x:0,y:1.4/6,z:-.3/6};
export const GRASSLAND_BODY_RADII = [1.35/6,.65/6,1.84/6] as const;
