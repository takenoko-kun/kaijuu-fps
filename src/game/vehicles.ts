// The first four numeric IDs are used by old saves and quickslots. Append only.
export const BICYCLE = 4;
export const VEHICLES = [
 {name:"オフロードバイク",speed:45,hp:170,lv:1,cost:{shell:4,fang:2,z0:3},kind:"land",desc:"序盤から製造できる陸上車両。"},
 {name:"装甲バギー",speed:65,hp:500,lv:8,cost:{bone:10,shell:10,z0:12},kind:"land",desc:"耐久力が高い陸上車両。"},
 {name:"ホバーバイク",speed:80,hp:800,lv:25,cost:{wing:8,core:1,z2:8},kind:"hover",desc:"水上でも速度を維持する浮遊車両。"},
 {name:"小型ジェット飛行艇",speed:100,hp:1400,lv:100,cost:{core:3,wing:20,z4:10},kind:"air",desc:"Spaceで上昇、Ctrlで下降。"},
 {name:"自転車",speed:30,hp:85,lv:1,cost:{shell:2,z0:1},kind:"land",desc:"少ない素材で組める、最初の陸上移動手段。"},
] as const;
export const VEHICLE_ORDER=[BICYCLE,0,1,2,3] as const;
export const MOUNT_SECONDS=3;
export type MountBlock="movement"|"damage"|"inactive"|"location"|"unavailable";
export type MountAttempt={id:number,x:number,y:number,z:number,remaining:number};
type MountCondition={
 active:boolean; accessible:boolean; available:boolean; movingInput:boolean;
 ground:boolean; vx:number; vy:number; vz:number; x:number; y:number; z:number;
};

export function readVehicles(saved: {vehicles?:unknown;vehicleHPs?:unknown;veh?:unknown}){
 const ownership=Array.isArray(saved.vehicles)?saved.vehicles:[];
 const health=Array.isArray(saved.vehicleHPs)?saved.vehicleHPs:[];
 const vehicles=VEHICLES.map((_,id)=>ownership[id]===true);
 const vehicleHPs=VEHICLES.map((v,id)=>{
  const hp=health[id];
  return typeof hp==="number"&&Number.isFinite(hp)?Math.max(0,Math.min(v.hp,hp)):v.hp;
 });
 const requested=saved.veh;
 const fallback=VEHICLE_ORDER.find(id=>vehicles[id])??BICYCLE;
 const veh=typeof requested==="number"&&Number.isInteger(requested)&&vehicles[requested]?requested:fallback;
 return {vehicles,vehicleHPs,veh};
}
function mountBlock(c:MountCondition,attempt?:MountAttempt):MountBlock|undefined{
 if(!c.active)return "inactive";
 if(!c.available)return "unavailable";
 if(!c.accessible)return "location";
 if(!c.ground||c.movingInput||Math.hypot(c.vx,c.vy,c.vz)>.10 ||
   (attempt&&Math.hypot(c.x-attempt.x,c.y-attempt.y,c.z-attempt.z)>.08))return "movement";
}
export function startMountAttempt(current:MountAttempt|null,id:number,c:MountCondition):
  {phase:"pending";attempt:MountAttempt}|{phase:"cancel";reason:MountBlock}{
 if(current)return {phase:"pending",attempt:current};
 const reason=mountBlock(c);
 return reason?{phase:"cancel",reason}:
   {phase:"pending",attempt:{id,x:c.x,y:c.y,z:c.z,remaining:MOUNT_SECONDS}};
}
export function advanceMountAttempt(attempt:MountAttempt,dt:number,c:MountCondition,hit=false):
  {phase:"pending";attempt:MountAttempt}|{phase:"mount";id:number}|{phase:"cancel";reason:MountBlock}{
 const reason=hit?"damage":mountBlock(c,attempt);
 if(reason)return {phase:"cancel",reason};
 const remaining=attempt.remaining-(Number.isFinite(dt)?Math.max(0,dt):0);
 return remaining<=1e-8?{phase:"mount",id:attempt.id}:{phase:"pending",attempt:{...attempt,remaining}};
}
