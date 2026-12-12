import { FIRST_HUNT_WEAPON, firstHuntGuide, readFirstHuntDone } from "../game/first-hunt";
import "../game/first-hunt.css";
import { WEAPON_CATEGORIES as WEAP } from "../game/weapon-categories";
import {describeForgeMaterialSource,emptyForgeSelection,navigateForge,renderWeaponWorkshop} from "../game/weapon-workshop-view";
import {weaponArtAssets} from "../game/weapon-art-assets";
import { skillIconAssets } from '../game/skill-icon-assets';
// Imported from v1.4. Renderer and development workspace lifecycle are wired by the Babylon entry.

import {buildPioneerTown,installPioneerGeometry,pioneerGrade,pioneerBuildings,pioneerMonument,pioneerResidents,withinPioneerStreets} from "../world/pioneer-town.js";

import {createResidentLife} from "../world/pioneer-resident-life.js";
import {GRASSLAND_FIND_NOTICE_RANGE, grasslandFindWasMade, markGrasslandFind, nearbyGrasslandFind, resolveGrasslandFinds} from "../world/grassland-discoveries";
import "../world/grassland-discoveries.css";
import {VALLEY_BRIDGE,VALLEY_GATE,VALLEY_RUIN,VALLEY_TOWER,VALLEY_WATER_START,VALLEY_WATER_END,VALLEY_WATER_STEP,
 valleyWaterRow,valleyWaterAt,valleyTerrain,valleyRoadHeight,valleyOnBridge,valleyUnderBridge,valleyAtBank,
 valleyLayout,valleyPOI,valleyAvoidAutoSpur,buildValleyBridge,buildValleyLandmark,valleyPlantings,valleyMeadowMotion} from "../world/grassland-valley";
import {CHANNEL as WORKSPACE_CHANNEL} from "../workspace/bridge";
import {
  ABILITY_POINTS_PER_LEVEL, availableStatPoints, CRIT_LIMIT,
  fieldHealRate, FOOT_SPEED_KMH, footSpeedWithModifiersKmh, JUMP_LIMIT, LUCK_LIMIT, normalizeAbilities,
  STAT_GAIN, travelMaxKmh, weaponInterval, weaponReloadSeconds,
} from "../game/hunter-balance";
import {
 GRID_COLUMNS, GRID_ROOT, GRID_ROWS, migrateSkillRanks, SKILL_BY_ID, SKILL_FAMILIES,
 SKILL_NODES, rankOf, skillAmount, skillEffect, skillGate,
} from "../game/skill-grid";
import {
 buildWeaponCatalog, hotkeySlot, migrateArsenal, nextQuickSlot, parseSlot, SLOT_COUNT
} from "../game/weapon-workshop";
import {
 makeArmorCatalog, readArmorKit, equippedArmorDefense, forgeArmorItem,
 getArmorSlotKind, setArmorSlot,
} from "../game/armor-kit";
import { renderArmorWorkshop } from "../game/armor-workshop";
import { BICYCLE, MOUNT_SECONDS, VEHICLES, VEHICLE_ORDER, advanceMountAttempt,
 readVehicles, startMountAttempt } from "../game/vehicles";

import {breakGrasslandPart,grasslandAttackProfile,grasslandBattleCue,grasslandHitDamage,grasslandMove,GRASSLAND_CHASE_DISTANCE,GRASSLAND_CORE,GRASSLAND_CORE_RADII,GRASSLAND_BODY,GRASSLAND_BODY_RADII,
 isGrasslandColossus,isGrasslandRecovering,lockGrasslandAttack,pickGrasslandMove,startGrasslandRecovery} from "../game/grassland-colossus";
import "../game/grassland-colossus.css";

'use strict';
const $=id=>document.getElementById(id),C=$('view'),TAU=Math.PI*2,CH=128;let LIMIT=384;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),lerp=(a,b,t)=>a+(b-a)*t,smooth=t=>{t=clamp(t,0,1);return t*t*(3-2*t)}, mod=(n,d)=>((n%d)+d)%d;
function hash(x,z,s=0){let h=Math.imul(x|0,0x1f123bb5)^Math.imul(z|0,0x5f356495)^Math.imul(s+1,0x9e3779b1);h=Math.imul(h^(h>>>16),0x45d9f3b);h=Math.imul(h^(h>>>16),0x45d9f3b);return ((h^(h>>>16))>>>0)/4294967296}
function noise(x,z,s){let X=Math.floor(x),Z=Math.floor(z),a=smooth(x-X),b=smooth(z-Z);return lerp(lerp(hash(X,Z,s),hash(X+1,Z,s),a),lerp(hash(X,Z+1,s),hash(X+1,Z+1,s),a),b)}
// All textures are generated locally, atlas 4x4. Tile edges padded for filtering.
function makeAtlas(){let cv=document.createElement('canvas');cv.width=cv.height=512;let ctx=cv.getContext('2d'),S=128;let seed=91234;const R=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};let bases=['#778a4c','#45494c','#a3a5a0','#a18570','#6f8795','#806459','#79573a','#547e41','#cbb27e','#397b9d','#817d74','#d4dce0','#777e81','#f2de92','#40535e','#a4a4a4'];for(let i=0;i<16;i++){ctx.save();ctx.translate(i%4*S,Math.floor(i/4)*S);ctx.beginPath();ctx.rect(0,0,S,S);ctx.clip();ctx.fillStyle=bases[i];ctx.fillRect(0,0,S,S);for(let n=0;n<1700;n++){ctx.fillStyle=R()>.5?`rgba(255,255,255,${R()*.18})`:`rgba(0,0,0,${R()*.18})`;ctx.fillRect(R()*128,R()*128,1+R()*5,1+R()*3)}if(i===0){for(let j=0;j<190;j++){ctx.fillStyle=['#546b3c','#91a35c','#73814c','#a49b64'][Math.floor(R()*4)];ctx.fillRect(R()*128,R()*128,1+R()*2,2+R()*5)}}if(i===1){for(let j=0;j<20;j++){let x=R()*128,y=R()*128;ctx.strokeStyle='#20272590';ctx.lineWidth=.8;ctx.beginPath();ctx.moveTo(x,y);for(let k=0;k<4;k++){x+=R()*16-8;y+=R()*10;ctx.lineTo(x,y)}ctx.stroke()}for(let j=0;j<100;j++){ctx.fillStyle=R()>.5?'#585c5b':'#303739';ctx.fillRect(R()*128,R()*128,2,1)}}if(i===2){ctx.strokeStyle='#737d7b55';ctx.lineWidth=1;for(let x=0;x<=128;x+=32){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,128);ctx.stroke();ctx.beginPath();ctx.moveTo(0,x);ctx.lineTo(128,x);ctx.stroke()}}if(i===3){for(let y=0;y<128;y+=12){ctx.strokeStyle='#6e645b';ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(128,y);ctx.stroke();for(let x=(y/12%2)*16;x<128;x+=32){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x,y+12);ctx.stroke()}}}if(i===4){ctx.fillStyle='#85949b';ctx.fillRect(0,0,128,128);for(let y=0;y<128;y+=32)for(let x=0;x<128;x+=32){ctx.fillStyle='#334958';ctx.fillRect(x+5,y+5,22,22);ctx.fillStyle=['#6996ac','#486477','#789ca8','#c1bb8f'][Math.floor(R()*4)];ctx.fillRect(x+7,y+7,18,18);ctx.fillStyle='#d3e8ec44';ctx.fillRect(x+8,y+7,5,17);ctx.fillStyle='#253a48';ctx.fillRect(x+16,y+7,1,18)}ctx.fillStyle='#b2b5b1';for(let y=0;y<128;y+=32)ctx.fillRect(0,y,128,3)}if(i===5){for(let y=0;y<128;y+=8){ctx.fillStyle=y%16?'#4c39334d':'#e0b39338';ctx.fillRect(0,y,128,2);for(let x=(y%16?0:9);x<128;x+=18)ctx.fillRect(x,y,1,8)}}if(i===6){for(let j=0;j<45;j++){ctx.fillStyle=R()>.5?'#402c24aa':'#b2875c88';let x=R()*128;ctx.fillRect(x,0,1+R()*3,128)}}if(i===7){for(let j=0;j<330;j++){ctx.fillStyle=['#355a31','#416d37','#739748','#98a95c'][Math.floor(R()*4)];let x=R()*128,y=R()*128;ctx.fillRect(x,y,3+R()*9,2+R()*7)}}if(i===8){for(let j=0;j<90;j++){ctx.strokeStyle='#e0cf9a70';ctx.beginPath();let x=R()*128,y=R()*128;ctx.moveTo(x,y);ctx.lineTo(x+8+R()*15,y+R()*2);ctx.stroke()}}if(i===9){for(let y=0;y<128;y+=4){ctx.strokeStyle=y%12?'#6ea8bb33':'#a1d4d85a';ctx.beginPath();for(let x=0;x<=128;x+=4){let a=y+Math.sin(x*.09+y)*1.7;x?ctx.lineTo(x,a):ctx.moveTo(x,a)}ctx.stroke()}}if(i===10){for(let j=0;j<60;j++){ctx.strokeStyle='#403f3b30';let x=R()*128,y=R()*128;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+R()*18,y+R()*18);ctx.stroke()}}if(i===12){for(let x=0;x<128;x+=16){ctx.fillStyle='#343c4255';ctx.fillRect(x,0,2,128);ctx.fillStyle='#d7e4e450';ctx.fillRect(x+2,0,2,128)}}if(i===14){ctx.fillStyle='#2b4654';ctx.fillRect(0,0,128,128);ctx.fillStyle='#8baeb9';ctx.fillRect(7,7,114,114);ctx.fillStyle='#e9f8ff44';ctx.beginPath();ctx.moveTo(7,7);ctx.lineTo(50,7);ctx.lineTo(118,94);ctx.lineTo(118,121);ctx.closePath();ctx.fill()}if(i===15){ctx.fillStyle='#eeeeee';ctx.fillRect(0,0,128,128);for(let j=0;j<1200;j++){ctx.fillStyle=R()>.5?'#ffffff32':'#00000012';ctx.fillRect(R()*128,R()*128,1+R()*2,1+R()*2)}}ctx.restore()}return cv}
const atlas=makeAtlas();
function makeWeaponAtlas(){let cv=document.createElement('canvas');cv.width=cv.height=1024;let c=cv.getContext('2d'),S=256;for(let i=0;i<16;i++){c.save();c.translate(i%4*S,Math.floor(i/4)*S);c.beginPath();c.rect(0,0,S,S);c.clip();let grad=c.createLinearGradient(0,0,S,S);grad.addColorStop(0,'#f4f4f4');grad.addColorStop(.6,'#c7c7c7');grad.addColorStop(1,'#eeeeee');c.fillStyle=grad;c.fillRect(0,0,S,S);if(i===13){c.fillStyle='#ffffff';c.fillRect(0,0,S,S)}else if(i===14){let g=c.createRadialGradient(105,82,5,128,128,148);g.addColorStop(0,'#f5feff');g.addColorStop(.3,'#aacfd6');g.addColorStop(.72,'#4c7385');g.addColorStop(1,'#172d42');c.fillStyle=g;c.fillRect(0,0,S,S);c.strokeStyle='#dcfaff55';c.lineWidth=4;c.beginPath();c.arc(128,128,92,3.2,5.1);c.stroke()}else{for(let j=0;j<3200;j++){let x=hash(j,i,102)*S,y=hash(j,i,103)*S,v=hash(j,i,104);c.fillStyle=v>.5?'#ffffff20':'#00000013';c.fillRect(x,y,i===12?3+v*22:1+v*2,1)}if(i===6||i===3||i===5){c.strokeStyle=i===5?'#77777750':'#88888838';for(let a=0;a<S;a+=i===5?8:5){c.beginPath();c.moveTo(a,0);c.lineTo(a,S);c.moveTo(0,a);c.lineTo(S,a);c.stroke()}}if(i===12||i===15){for(let j=0;j<36;j++){let x=hash(j,i,110)*S,y=hash(j,i,111)*S,l=hash(j,i,112)*24;c.strokeStyle='#ffffff55';c.lineWidth=.65;c.beginPath();c.moveTo(x,y);c.lineTo(x+l,y+(hash(j,i,113)-.5)*6);c.stroke()}c.fillStyle='#ffffff50';c.fillRect(2,2,S-4,2);c.fillStyle='#00000020';c.fillRect(0,S-4,S,3)}}c.restore()}return cv}const weaponAtlas=makeWeaponAtlas();
// Geometry: position / normal / atlas UV / vertex tint (11 floats per vertex).
class MeshData{constructor(){this.a=[]}tri(a,b,c,tile,uvs,col=[1,1,1],n){if(!n){let u=b.map((v,i)=>v-a[i]),v=c.map((v,i)=>v-a[i]);n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];let l=Math.hypot(...n)||1;n=n.map(v=>v/l)}for(let i=0;i<3;i++){let uv=uvs[i];this.a.push(...[a,b,c][i],...n,(tile%4*128+2+uv[0]*124)/512,1-(Math.floor(tile/4)*128+2+uv[1]*124)/512,...col)}}quad(a,b,c,d,t,col=[1,1,1]){this.tri(a,b,c,t,[[0,0],[1,0],[1,1]],col);this.tri(a,c,d,t,[[0,0],[1,1],[0,1]],col)}add(other){for(let i=0;i<other.length;i++)this.a.push(other[i])}finish(){return new Float32Array(this.a)}}
function boxGeo(t,top=t,front=t){let m=new MeshData(),x=.5,y=.5,z=.5;m.quad([-x,-y,z],[x,-y,z],[x,y,z],[-x,y,z],front);m.quad([x,-y,-z],[-x,-y,-z],[-x,y,-z],[x,y,-z],t);m.quad([x,-y,z],[x,-y,-z],[x,y,-z],[x,y,z],t);m.quad([-x,-y,-z],[-x,-y,z],[-x,y,z],[-x,y,-z],t);m.quad([-x,y,z],[x,y,z],[x,y,-z],[-x,y,-z],top);m.quad([-x,-y,-z],[x,-y,-z],[x,-y,z],[-x,-y,z],t);return m.finish()}
function cylGeo(t,n=8,top=.5,base=.5){let m=new MeshData();for(let i=0;i<n;i++){let a=i/n*TAU,b=(i+1)/n*TAU,p=[Math.cos(a)*base,-.5,Math.sin(a)*base],q=[Math.cos(b)*base,-.5,Math.sin(b)*base],r=[Math.cos(b)*top,.5,Math.sin(b)*top],s=[Math.cos(a)*top,.5,Math.sin(a)*top];if(top===0)m.tri(p,s,q,t,[[0,1],[.5,0],[1,1]]);else m.quad(p,s,r,q,t);m.tri([0,-.5,0],p,q,t,[[.5,.5],[0,1],[1,1]]);if(top>0)m.tri([0,.5,0],r,s,t,[[.5,.5],[0,1],[1,1]])}return m.finish()}
function roofGeo(){let m=new MeshData(),a=[-.5,-.5,-.5],b=[.5,-.5,-.5],c=[.5,-.5,.5],d=[-.5,-.5,.5],e=[0,.5,-.5],f=[0,.5,.5];m.quad(a,d,f,e,5);m.quad(c,b,e,f,5);m.tri(a,e,b,3,[[0,1],[.5,0],[1,1]]);m.tri(d,c,f,3,[[0,1],[1,1],[.5,0]]);return m.finish()}
function rockGeo(){let m=new MeshData(),p=[];for(let i=0;i<7;i++){let a=i*TAU/7,r=.38+hash(i,2)*.12;p.push([Math.cos(a)*r,-.22,Math.sin(a)*r])}for(let i=0;i<7;i++){let a=p[i],b=p[(i+1)%7],c=[a[0]*.7,.30+hash(i,3)*.15,a[2]*.7],d=[b[0]*.7,.30+hash((i+1)%7,3)*.15,b[2]*.7];m.quad(a,c,d,b,10);m.tri(c,[0,.49,0],d,10,[[0,1],[.5,0],[1,1]])}return m.finish()}
const GEO={solid:boxGeo(15),building:boxGeo(4,2),brick:boxGeo(3,5),concrete:boxGeo(2),metal:boxGeo(12),glass:boxGeo(14),roof:roofGeo(),trunk:cylGeo(6,7,.34,.5),leaf:cylGeo(7,7,.18,.43),pine:cylGeo(7,7,0,.5),rock:rockGeo(),wheel:cylGeo(15,10),road:boxGeo(1),sand:boxGeo(8),spray:cylGeo(15,5,.12,.5),foam:cylGeo(15,8,.5,.5)};
installPioneerGeometry(GEO,MeshData,cylGeo);
function rgb(s){if(Array.isArray(s))return s;return [((s>>16)&255)/255,((s>>8)&255)/255,(s&255)/255]}
function matrix(x,y,z,sx,sy,sz,ry=0,rx=0,rz=0){let a=Math.cos(ry),b=Math.sin(ry),c=Math.cos(rx),d=Math.sin(rx),e=Math.cos(rz),f=Math.sin(rz);return [ (a*e+b*d*f)*sx,c*f*sx,(-b*e+a*d*f)*sx,0,(-a*f+b*d*e)*sy,c*e*sy,(b*f+a*d*e)*sy,0,b*c*sz,-d*sz,a*c*sz,0,x,y,z,1]}
function inst(key,x,y,z,sx,sy,sz,color=0xffffff,ry=0,rx=0,rz=0){return {key,m:matrix(x,y,z,sx,sy,sz,ry,rx,rz),c:rgb(color)}}
const IDMAT=matrix(0,0,0,1,1,1), SKY=[.70,.80,.86];
const ENV={time:14.5,weather:'clear',clock:0,day:1,rain:0,snow:0,fog:0,wind:.35,flash:0,sky:[.70,.80,.86],sun:[-.5,1,.7],light:[1,1,1],slow:false,auto:true};
const GLSL_SURFACE=`
float tileId(vec2 uv){return floor(uv.x*4.)+floor((1.-uv.y)*4.)*4.;}
float hsh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hsh(i),hsh(i+vec2(1,0)),f.x),mix(hsh(i+vec2(0,1)),hsh(i+vec2(1,1)),f.x),f.y);}
vec3 surfaceColor(vec3 base,vec2 uv,vec3 wp,vec3 nn,vec3 eye,vec3 sun,vec3 sky,float time,float day,float wet){
float tile=tileId(uv);vec3 n=normalize(nn);vec3 v=normalize(eye-wp);float dist=length(eye-wp);
if(abs(tile-9.)<.1){vec2 q=wp.xz;float a=sin(q.x*.19+q.y*.12+time*1.7),b=sin(q.x*.47-q.y*.32-time*2.3),c=sin(q.x*.92+q.y*.8+time*2.7);vec3 wn=normalize(vec3(.16*a+.09*c,1.,.18*b+.06*c));float fre=pow(1.-max(dot(v,wn),0.),3.);float spec=pow(max(dot(reflect(-normalize(sun),wn),v),0.),48.);float chop=ns(q*.18+time*.09);vec3 deep=mix(vec3(.055,.21,.27),vec3(.13,.36,.40),chop);float crest=smoothstep(1.7,2.3,a+b+c);return mix(deep*(.38+.62*day),sky,fre*.77)+vec3(.84,.88,.80)*spec*day*.75+crest*.08*day;}
float grit=ns(wp.xz*6.+wp.y*.8);float stain=ns(wp.xz*.13+wp.y*.14);base*=.88+.16*grit+.10*stain;
if(tile==1.||tile==2.||tile==10.){float gloss=wet*(.35+.65*ns(wp.xz*.6));base=mix(base*. (1.),base*.57+sky*.20,gloss*.72);}
if(tile==4.||tile==14.){vec2 u=fract(uv*4.);float win=step(.16,fract(u.x*4.))*step(.16,fract(u.y*4.));base=mix(base,sky*.55, .16+.24*pow(1.-abs(dot(n,v)),2.));base+=vec3(.90,.57,.18)*(1.-day)*win*step(.58,hsh(floor(wp.xz*.19+wp.y*.29)))*.65;}
if(tile==13.){float a=ns(wp.xz*.18+time*.10),b=ns(wp.xz*.75-time*.21);return base*(.92+.30*a)+vec3(.17,.09,.035)*smoothstep(.68,.85,b);}float contact=clamp(.78+abs(n.y)*.22,0.,1.);return base*contact;
}`.replace('base*. (1.)','base');

function look(eye,target){let z=eye.map((v,i)=>v-target[i]),l=Math.hypot(...z)||1;z=z.map(v=>v/l);let x=[z[2],0,-z[0]];l=Math.hypot(...x)||1;x=x.map(v=>v/l);let y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]];return [x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-x.reduce((s,v,i)=>s+v*eye[i],0),-y.reduce((s,v,i)=>s+v*eye[i],0),-z.reduce((s,v,i)=>s+v*eye[i],0),1]}
function persp(fov,aspect,n,f){let q=1/Math.tan(fov*Math.PI/360);return [q/aspect,0,0,0,0,q,0,0,0,0,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0]}
function multiply(a,b){let m=new Float32Array(16);for(let j=0;j<4;j++)for(let i=0;i<4;i++)for(let k=0;k<4;k++)m[j*4+i]+=a[k*4+i]*b[j*4+k];return m}
// Standalone WebGL2 renderer used when optional libraries cannot be fetched.
class NativeRender{constructor(){let gl=C.getContext('webgl2',{antialias:false,powerPreference:'high-performance',alpha:false});if(!gl)throw Error('WebGL2 が利用できません');this.gl=gl;this.backend='WebGL2 内蔵';const vs=`#version 300 es
precision highp float;layout(location=0) in vec3 pos;layout(location=1) in vec3 norm;layout(location=2) in vec2 uv;layout(location=3) in vec3 tint;layout(location=4) in mat4 world;layout(location=8) in vec3 color;uniform mat4 vp;uniform vec3 eye;out vec2 vUV;out vec3 vCol;out vec3 wp;out vec3 wn;void main(){vec4 p=world*vec4(pos,1.);gl_Position=vp*p;vec3 a=world[0].xyz,b=world[1].xyz,c=world[2].xyz;wn=normalize(a*norm.x/max(dot(a,a),.0000001)+b*norm.y/max(dot(b,b),.0000001)+c*norm.z/max(dot(c,c),.0000001));vCol=tint*color;vUV=uv;wp=p.xyz;}`;const fs=`#version 300 es
precision highp float;in vec2 vUV;in vec3 vCol;in vec3 wp;in vec3 wn;uniform sampler2D atlas;uniform vec3 eye,sky,sun,light;uniform float tm,day,wet,fogDensity;uniform int kind;out vec4 outCol;${GLSL_SURFACE}
void main(){vec2 uv=fract(vUV*4.);float radial=length((uv-.5)*2.);if(kind==1){outCol=vec4(.08,.10,.12,.42*(1.-smoothstep(.12,.97,radial)));return;}if(kind==2){float alpha=(1.-smoothstep(.10,.98,radial))*.48;outCol=vec4(vCol,alpha);return;}vec3 n=normalize(wn);if(kind==3){float ti=tileId(vUV);vec3 V=normalize(eye-wp);if(dot(n,V)<0.)n=-n;vec3 L=normalize(vec3(-.45,.85,.35));vec3 L2=normalize(vec3(.65,.22,-.55));float diffuse=.38+.52*max(0.,dot(n,L))+.18*max(0.,dot(n,L2));float metal=ti==12.?1.:ti==15.?.64:ti==8.?.9:0.;float spec=pow(max(dot(n,normalize(L+V)),0.),mix(22.,78.,metal))*(.12+.48*metal);float rim=pow(1.-max(dot(n,V),0.),3.)*.20;vec3 base=texture(atlas,vUV).rgb*vCol;vec3 col=base*diffuse+vec3(.91,.96,1.)*(spec+rim*.7)+base*rim;if(ti==14.)col=base*.8+vec3(.34,.53,.64)*pow(1.-max(dot(n,V),0.),2.)+.19*spec;if(ti==13.)col=base*1.35+vec3(.10,.10,.10);outCol=vec4(clamp(col,0.,1.),1.);return;}float lighting=.45+.55*max(0.,dot(n,normalize(sun)));vec2 texUV=vUV;float ti=tileId(vUV);if(abs(n.y)>.8&&(ti==0.||ti==1.||ti==2.||ti==8.||ti==10.||ti==11.)){vec2 tile=vec2(mod(ti,4.),3.-floor(ti/4.));texUV=(tile+vec2(.017)+fract(wp.xz/3.5)*.966)/4.;}if(abs(n.y)<.6&&(ti==4.||ti==3.||ti==12.)){vec2 tile=vec2(mod(ti,4.),3.-floor(ti/4.));vec2 q=vec2(abs(n.x)>.5?wp.z:wp.x,wp.y);vec2 repeat=ti==4.?vec2(12.,12.):ti==3.?vec2(4.,3.):vec2(6.,5.);texUV=(tile+vec2(.017)+fract(q/repeat)*.966)/4.;}vec3 c=surfaceColor(texture(atlas,texUV).rgb*vCol,vUV,wp,n,eye,sun,sky,tm,day,wet);if(tileId(vUV)!=9.)c*=lighting*light;float d=distance(wp,eye);float fog=1.-exp(-d*fogDensity);outCol=vec4(mix(c,sky,clamp(fog,0.,1.)),1.);}`;let compile=(type,s)=>{let o=gl.createShader(type);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));return o};let p=gl.createProgram();gl.attachShader(p,compile(gl.VERTEX_SHADER,vs));gl.attachShader(p,compile(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));this.p=p;this.vp=gl.getUniformLocation(p,'vp');this.eye=gl.getUniformLocation(p,'eye');gl.useProgram(p);gl.uniform1i(gl.getUniformLocation(p,'atlas'),0);let tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,atlas);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.generateMipmap(gl.TEXTURE_2D);this.tex=tex;let wt=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,wt);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,weaponAtlas);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.generateMipmap(gl.TEXTURE_2D);this.weaponTex=wt;gl.bindTexture(gl.TEXTURE_2D,tex);this.uni=Object.fromEntries(['sky','sun','light','tm','day','wet','fogDensity','kind'].map(k=>[k,gl.getUniformLocation(p,k)]));let ext=gl.getExtension('EXT_texture_filter_anisotropic');if(ext)gl.texParameterf(gl.TEXTURE_2D,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));gl.enable(gl.DEPTH_TEST);gl.clearColor(...SKY,1);this.static={};this.dynamic={};}
mesh(a){let gl=this.gl,vao=gl.createVertexArray(),vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,a,gl.STATIC_DRAW);for(let [loc,num,off] of [[0,3,0],[1,3,12],[2,2,24],[3,3,32]]){gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,num,gl.FLOAT,false,44,off)}gl.bindBuffer(gl.ARRAY_BUFFER,ib);for(let i=0;i<4;i++){gl.enableVertexAttribArray(i+4);gl.vertexAttribPointer(i+4,4,gl.FLOAT,false,76,i*16);gl.vertexAttribDivisor(i+4,1)}gl.enableVertexAttribArray(8);gl.vertexAttribPointer(8,3,gl.FLOAT,false,76,64);gl.vertexAttribDivisor(8,1);gl.bindVertexArray(null);return{vao,vb,ib,n:a.length/11,count:0}}
instances(m,arr,usage){let gl=this.gl,a=new Float32Array(arr.length*19);for(let i=0;i<arr.length;i++){a.set(arr[i].m,i*19);a.set(arr[i].c,i*19+16)}gl.bindBuffer(gl.ARRAY_BUFFER,m.ib);gl.bufferData(gl.ARRAY_BUFFER,a,usage);m.count=arr.length}
setTerrain(a){let gl=this.gl;if(this.terrain){gl.deleteBuffer(this.terrain.vb);gl.deleteBuffer(this.terrain.ib);gl.deleteVertexArray(this.terrain.vao)}this.terrain=this.mesh(a);this.instances(this.terrain,[{m:IDMAT,c:[1,1,1]}],gl.STATIC_DRAW)}
update(g,store,usage){for(let k in GEO){let a=g[k]||[];if(!store[k]&&a.length)store[k]=this.mesh(GEO[k]);if(store[k])this.instances(store[k],a,usage)}}setStatic(g){this.update(g,this.static,this.gl.STATIC_DRAW)}setDynamic(g){this.update(g,this.dynamic,this.gl.DYNAMIC_DRAW)}resize(w,h,scale){C.width=Math.max(1,Math.floor(w*scale));C.height=Math.max(1,Math.floor(h*scale));this.gl.viewport(0,0,C.width,C.height)}render(cam){let gl=this.gl,u=this.uni;gl.clearColor(...ENV.sky,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);if(this.skyDraw)this.skyDraw(cam);gl.useProgram(this.p);gl.uniformMatrix4fv(this.vp,false,multiply(persp(cam.fov,C.width/C.height,.06,5200),look(cam.eye,cam.target)));gl.uniform3fv(this.eye,cam.eye);gl.uniform3fv(u.sky,ENV.sky);gl.uniform3fv(u.sun,ENV.sun);gl.uniform3fv(u.light,ENV.light);gl.uniform1f(u.tm,ENV.clock);gl.uniform1f(u.day,ENV.day);gl.uniform1f(u.wet,ENV.rain);gl.uniform1f(u.fogDensity,.00058+ENV.fog*.0018);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,this.tex);let draw=m=>{if(m&&m.count){gl.bindVertexArray(m.vao);gl.drawArraysInstanced(gl.TRIANGLES,0,m.n,m.count)}};gl.uniform1i(u.kind,0);draw(this.terrain);for(let store of [this.static,this.dynamic])for(let [k,m] of Object.entries(store))if(!['shadow','mist','dust','spray','foam'].includes(k))draw(m);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);for(let store of [this.static,this.dynamic]){gl.uniform1i(u.kind,1);draw(store.shadow);gl.uniform1i(u.kind,2);draw(store.foam);draw(store.mist);draw(store.dust);draw(store.spray)}gl.depthMask(true);gl.disable(gl.BLEND);if(this.weapon){gl.clear(gl.DEPTH_BUFFER_BIT);gl.uniform1i(u.kind,3);gl.uniformMatrix4fv(this.vp,false,multiply(persp(70,C.width/C.height,.025,12),look(cam.eye,cam.target)));gl.bindTexture(gl.TEXTURE_2D,this.weaponTex);for(let m of Object.values(this.weapon))draw(m);gl.bindTexture(gl.TEXTURE_2D,this.tex);}gl.bindVertexArray(null)} }
function quadGeo(horizontal=false){let m=new MeshData();if(horizontal)m.quad([-.5,0,.5],[.5,0,.5],[.5,0,-.5],[-.5,0,-.5],15);else m.quad([-.5,-.5,0],[.5,-.5,0],[.5,.5,0],[-.5,.5,0],15);return m.finish()}
function roundedGeo(rings,n=14){let m=new MeshData();const pt=(r,t)=>[Math.cos(t)*r[1],r[0],Math.sin(t)*r[2]+(r[3]||0)];for(let j=0;j<rings.length-1;j++)for(let i=0;i<n;i++){let a=i/n*TAU,b=(i+1)/n*TAU,p=pt(rings[j],a),q=pt(rings[j+1],a),r=pt(rings[j+1],b),s=pt(rings[j],b);m.quad(p,q,r,s,15)}return m.finish()}
Object.assign(GEO,{shadow:quadGeo(true),mist:quadGeo(false),dust:quadGeo(false),spray:quadGeo(false),foam:quadGeo(true),body2:roundedGeo([[-.5,.34,.35],[-.34,.39,.41],[.02,.48,.46],[.29,.5,.43],[.44,.33,.35],[.5,.15,.24]]),head2:roundedGeo([[-.5,.10,.19,.04],[-.39,.31,.32,.06],[-.18,.43,.43,.02],[.04,.49,.47],[.29,.46,.46],[.44,.30,.32],[.5,.025,.025]],16),muscle:roundedGeo([[-.5,.28,.28],[-.37,.39,.41],[.02,.5,.48],[.28,.45,.45],[.5,.32,.33]],12),shoe2:roundedGeo([[-.5,.45,.45],[-.35,.49,.49],[.2,.45,.46],[.5,.28,.37]],12),shard:rockGeo(),blade:quadGeo(false)});
GEO.scopeTube=(()=>{let a=cylGeo(15,12);for(let i=0;i<a.length;i+=11){let y=a[i+1],ny=a[i+4];a[i+1]=-a[i+2];a[i+2]=y;a[i+4]=-a[i+5];a[i+5]=ny}return a})();
const skyGLSL=`float sh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float sno(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(sh(i),sh(i+vec2(1,0)),f.x),mix(sh(i+vec2(0,1)),sh(i+vec2(1,1)),f.x),f.y);}vec3 atmosphere(vec3 v,vec3 sky,vec3 sun,float t,float day){v=normalize(v);float h=max(v.y,0.);vec3 zen=mix(vec3(.018,.028,.075),vec3(.17,.40,.69),day);vec3 c=mix(sky,zen,pow(h,.55));float sunDot=max(dot(v,normalize(sun)),0.);c+=vec3(1.,.76,.40)*(pow(sunDot,60.)*.15+smoothstep(.9993,.9997,sunDot)*1.8)*day;vec2 q=v.xz/(h+.24)*3.+vec2(t*.013,0.);float cloud=sno(q)*.55+sno(q*2.1)*.28+sno(q*4.3)*.17;float mask=smoothstep(.57,.73,cloud)*smoothstep(.015,.22,h);c=mix(c,mix(vec3(.12,.16,.22),vec3(.89,.92,.93),day),mask*.7);vec2 starUV=vec2(atan(v.z,v.x),asin(clamp(v.y,-1.,1.)))*190.;float star=step(.997,sh(floor(starUV)))*(1.-smoothstep(.05,.3,length(fract(starUV)-.5)));c+=star*(1.-day)*smoothstep(.0,.1,h);return c;}`;
Object.assign(GEO,{grass:boxGeo(0),asphalt:boxGeo(1),white:boxGeo(15),glasswall:boxGeo(14),water:boxGeo(9),gun:boxGeo(15),helmet:roundedGeo([[-.5,.35,.4],[-.30,.49,.48],[.15,.5,.49],[.4,.35,.35],[.5,.03,.03]],10)});
function bootSky(r){const gl=r.gl;let compile=(t,s)=>{let sh=gl.createShader(t);gl.shaderSource(sh,s);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));return sh};let p=gl.createProgram();gl.attachShader(p,compile(gl.VERTEX_SHADER,'#version 300 es\nout vec2 xy;void main(){vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2))*2.-1.;xy=p;gl_Position=vec4(p,1.,1.);}'));gl.attachShader(p,compile(gl.FRAGMENT_SHADER,`#version 300 es\nprecision highp float;in vec2 xy;out vec4 frag;uniform vec3 sky,sun,forward,right,up;uniform float time,day,aspect,scale;${skyGLSL}void main(){vec3 d=normalize(forward+right*xy.x*aspect*scale+up*xy.y*scale);frag=vec4(atmosphere(d,sky,sun,time,day),1.);}`));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));let u=Object.fromEntries(['sky','sun','forward','right','up','time','day','aspect','scale'].map(k=>[k,gl.getUniformLocation(p,k)])),vao=gl.createVertexArray();r.skyDraw=cam=>{let f=norm(cam.target.map((v,i)=>v-cam.eye[i])),right=norm([-f[2],0,f[0]]),up=cross(right,f);gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.useProgram(p);gl.uniform3fv(u.sky,ENV.sky);gl.uniform3fv(u.sun,ENV.sun);gl.uniform3fv(u.forward,f);gl.uniform3fv(u.right,right);gl.uniform3fv(u.up,up);gl.uniform1f(u.time,ENV.clock);gl.uniform1f(u.day,1);gl.uniform1f(u.aspect,C.width/C.height);gl.uniform1f(u.scale,Math.tan(cam.fov*Math.PI/360));gl.bindVertexArray(vao);gl.drawArrays(gl.TRIANGLES,0,3);gl.depthMask(true);gl.enable(gl.DEPTH_TEST)}}
function norm(a){let m=Math.hypot(...a)||1;return a.map(x=>x/m)}function cross(a,b){return[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]}

'use strict';
// COLOSSUS HUNTER — world, combat, progression. Units: metres, seconds.
const rand=(a,b)=>a+(b-a)*Math.random(),dist=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z),put=(g,k,...a)=>(g[k]??=[]).push(inst(k,...a)),CELL=896,W=CELL*5,H=CELL*2,CHUNK=128,HOME={x:CELL*.18,z:CELL*.50},TOWN={x:CELL*.18,z:CELL*.50,w:250,l:240,r:76,name:'開拓者の町'},SAVE='colossus-hunter-v1',cfg={sens:1,fov:76,quality:1,volume:.65};
const SHOP=[
{name:'救急キット',key:'med',desc:'携帯回復アイテム。Gで最大HPの45%を回復。',cost:{shell:3,bone:1,z0:2}},
{name:'狩人の興奮剤',key:'stim',desc:'Cで使用。30秒間、ジャンプ力と攻撃力が上昇。',cost:{fang:2,z0:3}},
{name:'修理キット',key:'repair',desc:'Lで使用。乗り物の耐久を60%回復。',cost:{shell:4,bone:4,z0:4}}
];
const Z=[
['草原',1,10,'草原甲虫','緑野蟻','巨角甲虫','beetle',6,0x69834a,0x555f37,0,'草原の甲殻'],
['森林',10,25,'森蜘蛛','毒羽蟲','深森の大蜘蛛','spider',15,0x416c48,0x534537,1,'森林の毒腺'],
['廃墟住宅街',25,50,'廃街蟻','鎧蜥蜴','廃墟の鎧獣','lizard',30,0x82917b,0x9a876e,2,'廃街の強骨'],
['巨大都市',50,100,'都市蜘蛛','双角獣','摩天楼の巨獣','kaiju',65,0x727f7b,0x566971,3,'巨都市の重甲'],
['砂漠',100,200,'砂蠍','砂竜','砂海の皇蠍','scorpion',120,0xc5a36b,0x95764f,4,'砂海の毒針'],
['雪山',200,350,'雪原獣','氷翼竜','氷河の巨竜','dragon',180,0xb0c9cc,0x7598a6,5,'氷河の結晶'],
['火山地帯',350,500,'熔岩蟲','火蜥蜴','熔核竜','dragon',260,0x775d50,0xb7613c,6,'熔核の心臓'],
['巨大生物の巣窟',500,750,'巣蟲','巣守り','深淵の女王蟲','spider',420,0x686e50,0x7a5648,7,'女王の生体核'],
['災厄の大地',750,1000,'災厄獣','奈落竜','天喰らいの巨獣','kaiju',700,0x716b76,0x9b596d,8,'災厄の黒核'],
['未知の領域',1000,9999,'異界蟲','虚空獣','世界を喰らう者','dragon',1000,0x6b7896,0x9b89bd,9,'異界の原初核']
].map((v,i)=>({i,name:v[0],min:v[1],max:v[2],names:v.slice(3,6),bossType:v[6],bossSize:v[7],ground:v[8],accent:v[9],theme:v[10],mat:v[11],x:(i<5?i:9-i)*CELL+CELL/2,z:(i<5?0:1)*CELL+CELL/2}));
const bossZ=z=>z.z-(z.i>=7?-160:Math.min(190,105+z.bossSize*.15));
const PARTS={shell:'甲殻',fang:'牙',bone:'骨',wing:'翼膜',heart:'心臓',core:'巨獣核',plate:'破壊甲殻',limb:'破壊脚',tail:'破壊尾',horn:'破壊角'};const materialIds=[...Object.keys(PARTS),...Z.map(z=>'z'+z.i)];const matName=k=>k.startsWith('z')?Z[+k.slice(1)]?.mat||k:PARTS[k]||k;
const ARSENAL=buildWeaponCatalog(WEAP), WEAPON_BY_ID=new Map(ARSENAL.map(w=>[w.id,w]));
const activeWeapon=()=>WEAPON_BY_ID.get(S.weaponId)??ARSENAL[0];
const activeWeaponLevel=()=>S.ownedWeapons[activeWeapon().id]||1;
const forgeBuilding=pioneerBuildings.find(b=>b[0]==='forge');
const nearForge=()=>{const [, ,x,z,,depth,,yaw]=forgeBuilding;
 const dx=P.x-(HOME.x+x+Math.sin(yaw)*(depth/2+1)),dz=P.z-(HOME.z+z+Math.cos(yaw)*(depth/2+1));
 return Math.hypot(dx,dz)<7;
};
const ARM=[{name:'ハンター服',def:0,lv:1,cost:{}},...Z.map((z,i)=>({name:z.name+'の装甲',def:Math.round(3+z.min*.75),lv:z.min,cost:{['z'+i]:i?8:4,shell:3+i*3,...(i>2?{core:i-1}:{})}}))];
const armorCatalog=makeArmorCatalog(ARM,Z);
let armorKitOwner=null;
function armorLoadout(){
 if(armorKitOwner!==S){S.armorKit=readArmorKit(armorCatalog,S);armorKitOwner=S}
 return S.armorKit;
}
function syncLegacyArmor(){
 const kit=armorLoadout(),body=armorCatalog.get(kit.equipped.body);
 S.armor=ARM.map((_,i)=>kit.owned['body-'+i]||0);
 S.armorSel=body?.legacy??0;
}

const VEH=VEHICLES;
const STAT=[
 ['atk','攻撃力','1ポイントで武器の基礎攻撃力の +0.35%'],
 ['def','防御力','1ポイントで防御力 +0.2'],
 ['hp','体力','1ポイントで最大HP +1.2'],
 ['jump','ジャンプ力','1ポイントで跳躍の高さ +0.024 m'],
 ['crit','会心率','1ポイントで会心率 +0.04ポイント'],
 ['luck','幸運','1ポイントで追加素材の獲得率 +0.09ポイント'],
];
const initial=()=>{const base={mapRevision:4,pace:100,lv:1,xp:0,sp:0,kp:0,stats:Object.fromEntries(STAT.map(a=>[a[0],0])),skills:{},mat:{},items:{med:0,stim:0,repair:0},buffs:{stim:0},weapons:[1,...Array(9).fill(0)],weapon:0,armor:[1,...Array(10).fill(0)],armorSel:0,...readVehicles({}),clears:Array(10).fill(0),discovered:[0],kills:Array(10).fill(0),species:{},parts:{},best:{},quests:Array(10).fill(0),questClaim:Array(10).fill(0),firstHuntDone:false,deaths:0,play:0,px:HOME.x,pz:HOME.z+4};return {...base,...migrateArsenal(base,ARSENAL)}};
function load(){try{let d=JSON.parse(localStorage.getItem(SAVE)||'null');if(d&&d.lv>=1&&d.stats&&d.weapons?.length===10){let base=initial();if(d.mapRevision!==4){d.px=HOME.x;d.pz=HOME.z+4;d.mapRevision=4}return {...base,...d,firstHuntDone:readFirstHuntDone(d),...normalizeAbilities(d.stats,d.sp),skills:migrateSkillRanks(d.skills),...readVehicles(d),...migrateArsenal(d,ARSENAL),items:{...base.items,...(d.items||{})},buffs:{...base.buffs,...(d.buffs||{})}}}}catch{}return initial()}
let S=load();let state='title',tab='stats',sim=0,keys={},fire=false,aim=false,jumpPending=false,joyX=0,joyY=0,mount=-1,vehicleHP=0,hitFlash=0,damageFlash=0,muzzle=0,recoil=0,toastTime=0,recall=0,waypoint=null,shootTimer=0,reloading=0,reloadTotal=1,ammo=activeWeapon().mag,lastHit=-100,healCD=0,dashCD=0,secondCD=0,deadTimer=0,notifId=0,worldDirty=true,fxClock=0,fps=60;
const P={x:clamp(S.px||HOME.x,2,W-2),z:clamp(S.pz||HOME.z+4,2,H-2),y:0,yaw:0,pitch:-.05,vx:0,vz:0,vy:0,hp:100,ground:true,jumps:0,phase:0,speed:0};let enemies=[],projectiles=[],particles=[],trails=[],floaters=[],deadBodies=[],lastTarget=null,targetPart=null,spawnT=0,saveT=0;const activeBoss=new Map();
const xpNeed=()=>Math.ceil(28+S.lv*8+Math.pow(S.lv,1.25)*.8),skill=k=>Boolean(S.skills[k]),effect=(key,fallback)=>skillAmount(S.skills,key,fallback);
// Keep camera and audio response at a given actual speed unchanged.
const MOTION_REFERENCE_KMH=45;
const walkMax=()=>FOOT_SPEED_KMH;
const maxHP=()=>Math.round((100+S.stats.hp*STAT_GAIN.hp)*(1+effect('vital'))*10)/10;
const jumpHeight=()=>Math.min(JUMP_LIMIT,(1.1+S.stats.jump*STAT_GAIN.jump)*(S.buffs?.stim>0?1.18:1));
const weaponDamage=()=>activeWeapon().damage*(1+S.stats.atk*STAT_GAIN.atk)*(1+.16*(activeWeaponLevel()-1))*(1+effect('power'))*(S.buffs?.stim>0?1.08:1);
const armorDef=()=>equippedArmorDefense(armorCatalog,armorLoadout())+S.stats.def*STAT_GAIN.def;
const critChance=()=>Math.min(CRIT_LIMIT,.04+S.stats.crit*STAT_GAIN.crit);
const luckChance=()=>Math.min(LUCK_LIMIT,.06+S.stats.luck*STAT_GAIN.luck);
const rate=()=>weaponInterval(activeWeapon());
const reloadTime=(weapon=activeWeapon())=>weaponReloadSeconds(weapon,effect('quickReload'));
const inTown=(x,z,p=0)=>Math.abs(x-TOWN.x)<=TOWN.w/2+p&&Math.abs(z-TOWN.z)<=TOWN.l/2+p,nearBase=()=>Math.hypot(P.x-HOME.x,P.z-HOME.z)<TOWN.r;
let debugResetPending=false;
function save(){if(debugResetPending)return false;S.px=P.x;S.pz=P.z;try{localStorage.setItem(SAVE,JSON.stringify(S));return true}catch(e){return false}}
function notice(t,important=false){let e=document.createElement('div');e.textContent=t;$('feed').prepend(e);while($('feed').children.length>5)$('feed').lastChild.remove();setTimeout(()=>e.remove(),5500);if(important){$('notif').textContent=t;$('notif').style.opacity=1;toastTime=2.5}}
function useTownItem(k){S.items??={med:0,stim:0,repair:0};S.buffs??={stim:0};if(k==='med'){if((S.items.med||0)<=0){notice('救急キットがありません');return}if(P.hp>=maxHP()){notice('HPは満タンです');return}S.items.med--;P.hp=Math.min(maxHP(),P.hp+maxHP()*.45);sound.level();notice('救急キットでHPを45%回復',true)}else if(k==='stim'){if((S.items.stim||0)<=0){notice('狩人の興奮剤がありません');return}S.items.stim--;S.buffs.stim=30;notice('30秒間 ジャンプ力・攻撃力アップ',true);sound.level()}else if(k==='repair'){if((S.items.repair||0)<=0){notice('修理キットがありません');return}if(mount<0){notice('乗り物に搭乗中のみ使用できます');return}S.items.repair--;vehicleHP=Math.min(VEH[mount].hp,vehicleHP+VEH[mount].hp*.6);S.vehicleHPs[mount]=vehicleHP;notice('乗り物を修理しました',true);sound.beep(620,.06,.05)}save()}
function gainXP(n){S.xp+=Math.max(0,Math.floor(n));let l=0;while(S.xp>=xpNeed()){S.xp-=xpNeed();S.lv++;S.sp+=ABILITY_POINTS_PER_LEVEL;S.kp++;l++;if(l>1000)break}if(l){P.hp=maxHP();notice(`LEVEL UP! Lv.${S.lv}　能力 +${l*ABILITY_POINTS_PER_LEVEL} / スキル +${l}`,true);sound.level()}save()}
function addMat(k,n){S.mat[k]=(S.mat[k]||0)+n}function afford(c){return Object.entries(c).every(([k,v])=>(S.mat[k]||0)>=v)}function spend(c){if(!afford(c))return false;for(let k in c)S.mat[k]-=c[k];return true}
function zoneAt(x,z){let ix=clamp(Math.floor(x/CELL),0,4),iz=clamp(Math.floor(z/CELL),0,1);return Z[iz?9-ix:ix]}
function regionDistance(x,z,zr){return Math.hypot(x-zr.x,z-zr.z)}
// WORLD DESIGN v1.3: authored terrain profiles and path networks, in local metres.
// Every region shares only its four border junctions, not its internal layout.
const WORLD_DESIGN=[
{tag:'石橋を渡る風の谷',amp:12,rough:1.8,hills:[[-212,-150,22,106],[222,148,31,117],[-168,253,22,85],[285,-215,25,92]],
 paths:valleyLayout(Z[0],HOME),poi:[...valleyPOI(Z[0]),[175,90,'nest','草原の甲虫塚'],[270,-175,'arch','風の岩門'],[225,260,'falls','水音の滝'],[-110,-260,'bones','古い骨の谷'],[-82,-121,'ruin','草原の見張り門'],[87,-90,'nest','前線の甲虫塚']]},
{tag:'深緑の迷宮',amp:24,rough:4,hills:[[-250,-150,54,100],[230,-130,43,115],[-180,240,45,110],[245,230,56,100]],paths:[[[0,0],[-90,-65],[-155,-165],[-90,-290],[0,-448]],[[0,0],[45,80],[138,142],[265,143],[330,65],[448,0]],[[0,0],[-65,115],[-185,160],[-135,300],[0,448]],[[-448,0],[-320,-45],[-260,80],[-180,50],[-90,-65]],[[138,142],[75,250],[-135,300]],[[-155,-165],[55,-240],[250,-180],[330,65]]],poi:[[-238,-92,'tree','巨樹の根洞'],[213,-216,'web','蜘蛛の巣の森'],[-265,190,'ruin','苔むす神殿'],[258,235,'falls','深森の滝'],[65,275,'web','繭の群生地'],[-85,-300,'arch','古木の門']]},
{tag:'崩壊した郊外',amp:8,rough:1.8,hills:[[-250,-250,16,120],[280,250,18,110]],paths:[[[0,0],[60,-62],[10,-145],[-105,-195],[-40,-325],[0,-448]],[[0,0],[90,48],[155,15],[220,110],[340,83],[448,0]],[[0,0],[-75,65],[-35,180],[95,240],[0,448]],[[-448,0],[-320,25],[-205,-70],[-115,-40],[0,0]],[[-205,-70],[-255,-190],[-105,-195]],[[-75,65],[-200,140],[-175,280],[-35,180]],[[155,15],[218,-120],[155,-250],[-105,-195]],[[220,110],[260,265],[95,240]]],poi:[[-220,-125,'school','崩れた学校'],[220,190,'park','廃墟公園'],[-270,200,'waterTower','給水塔'],[235,-225,'garage','廃車の集積場'],[-100,300,'ruin','崩落した集合住宅'],[300,310,'outpost','放送塔跡']]},
{tag:'立体崩壊都市',amp:9,rough:2,hills:[[-235,250,13,130],[300,-220,18,135]],paths:[[[0,0],[75,-60],[32,-140],[-95,-195],[-25,-320],[0,-448]],[[0,0],[120,42],[185,-32],[285,12],[345,105],[448,0]],[[0,0],[-50,95],[40,175],[-85,300],[0,448]],[[-448,0],[-355,90],[-215,55],[-140,-65],[0,0]],[[-215,55],[-260,-180],[-95,-195]],[[185,-32],[230,-185],[110,-265],[-95,-195]],[[40,175],[170,210],[285,150],[345,105]],[[-215,55],[-235,205],[-85,300]]],poi:[[-250,-150,'tower','中央電波塔'],[230,210,'park','中央記念広場'],[-245,250,'wheel','廃遊園地'],[270,-235,'ruin','倒壊高層ビル'],[95,300,'highway','高架道路跡'],[-310,-280,'garage','地下鉄入口']]},
{tag:'砂海と石の谷',amp:26,rough:2.5,hills:[[-230,-190,44,110],[215,130,47,110],[240,-215,60,105],[-250,250,32,100]],paths:[[[0,0],[60,-80],[-45,-150],[-175,-240],[0,-448]],[[0,0],[70,72],[150,142],[275,142],[350,55],[448,0]],[[0,0],[-95,80],[-175,200],[-75,315],[0,448]],[[-448,0],[-350,-80],[-265,-10],[-170,-120],[-45,-150]],[[275,142],[225,290],[-75,315]],[[-175,-240],[-285,-300],[-350,-80]]],poi:[[-225,-165,'temple','砂に埋もれた神殿'],[265,-195,'arch','砂岩の天然橋'],[-250,200,'bones','巨大竜の化石'],[245,270,'oasis','砂漠のオアシス'],[-75,285,'research','旧観測基地'],[80,-310,'crystal','琥珀の鉱脈']]},
{tag:'氷河の峰',amp:72,rough:6,hills:[[-260,-200,99,95],[240,-185,120,100],[-235,215,91,120],[270,250,118,105]],paths:[[[0,0],[-80,-65],[-175,-160],[-95,-250],[0,-448]],[[0,0],[45,85],[150,142],[270,142],[345,65],[448,0]],[[0,0],[-75,80],[-160,165],[-85,275],[0,448]],[[-448,0],[-355,-45],[-265,75],[-195,-15],[-80,-65]],[[150,142],[105,270],[-85,275]],[[-175,-160],[-260,-260],[-355,-45]]],poi:[[-240,-160,'outpost','雪の見張り塔'],[240,-210,'crystal','青氷の洞門'],[-225,180,'bones','氷漬けの化石'],[250,240,'falls','凍りついた滝'],[-80,290,'ruin','山岳砦'],[100,-300,'arch','氷河の石橋']]},
{tag:'熔岩峡谷',amp:42,rough:5,hills:[[-255,-205,58,110],[255,-230,78,105],[-245,250,53,100],[270,220,75,95]],paths:[[[0,0],[-75,-65],[-125,-165],[-40,-280],[0,-448]],[[0,0],[65,65],[145,142],[280,142],[345,55],[448,0]],[[0,0],[-85,95],[-190,180],[-85,300],[0,448]],[[-448,0],[-330,-45],[-255,35],[-185,-75],[-75,-65]],[[280,142],[225,280],[-85,300]],[[-125,-165],[-265,-245],[-330,-45]]],poi:[[-245,-165,'mine','廃鉱山'],[245,-195,'crystal','赤熱の結晶柱'],[-250,185,'bones','焼けた竜骨'],[250,265,'volcano','噴煙の火口'],[-70,285,'research','採掘施設'],[100,-300,'arch','玄武岩の門']]},
{tag:'女王蟲の巣窟',amp:30,rough:4,hills:[[-265,-210,42,100],[265,-200,57,105],[-265,230,56,115],[270,250,64,100]],paths:[[[0,0],[-70,-70],[-160,-155],[-65,-285],[0,-448]],[[0,0],[100,20],[150,142],[285,142],[355,75],[448,0]],[[0,0],[-80,90],[-160,170],[-70,300],[0,448]],[[-448,0],[-355,100],[-265,45],[-185,-70],[-70,-70]],[[285,142],[220,270],[-70,300]],[[-160,-155],[-270,-265],[-355,100]]],poi:[[-285,-230,'hive','巨大な卵室'],[285,-230,'web','繭の回廊'],[-280,240,'hive','琥珀の巣塔'],[280,270,'bones','甲殻の回廊'],[-110,300,'nest','孵化場'],[125,-325,'arch','女王の門']]},
{tag:'終焉の大地',amp:47,rough:5,hills:[[-275,-230,75,110],[260,-235,70,105],[-260,260,63,100],[280,280,80,110]],paths:[[[0,0],[-75,-90],[-160,-195],[-65,-295],[0,-448]],[[0,0],[85,65],[150,142],[285,142],[350,70],[448,0]],[[0,0],[-90,95],[-190,195],[-65,310],[0,448]],[[-448,0],[-340,-85],[-240,10],[-160,-195]],[[285,142],[220,310],[-65,310]],[[-190,195],[-300,270],[-340,-85]]],poi:[[-280,-225,'bones','巨獣の墓場'],[275,-245,'obelisk','災厄の黒塔'],[-280,265,'ruin','崩れた古代砦'],[290,280,'crystal','紫電の峡谷'],[-120,-325,'arch','黒い大門'],[120,320,'obelisk','荒野の石柱']]},
{tag:'星環の異界',amp:50,rough:4,hills:[[-265,-225,80,105],[260,-245,84,110],[-265,265,65,100],[270,280,94,105]],paths:[[[0,0],[65,-75],[-110,-190],[-60,-310],[0,-448]],[[0,0],[90,70],[150,142],[285,142],[345,45],[448,0]],[[0,0],[-100,85],[-170,205],[-65,310],[0,448]],[[-448,0],[-350,80],[-250,-30],[-110,-190]],[[285,142],[240,280],[-65,310]],[[-170,205],[-300,275],[-350,80]]],poi:[[-280,-240,'ring','古代の巨大星環'],[280,-240,'crystal','星晶の群生地'],[-280,255,'float','浮遊岩群'],[280,280,'obelisk','異界の塔'],[-125,-325,'ruin','失われた神殿'],[120,320,'ring','星界への門']]}
];
const grasslandFinds=resolveGrasslandFinds(Z[0],WORLD_DESIGN[0].poi);
const BIOME_ATMOS=[[.69,.81,.87],[.48,.64,.58],[.70,.75,.70],[.72,.73,.70],[.85,.70,.48],[.66,.79,.88],[.53,.35,.28],[.43,.32,.32],[.40,.35,.46],[.47,.39,.66]];
const CHANNELS=Z.map((z,i)=>[1,4,5,6,7,8,9].includes(i)?{x:z.x+218,z:z.z+142,half: i===0?34:45,w:i===0?7:10,depth:[8,18,0,0,26,28,26,16,33,28][i],kind:['water','water','','','dry','ice','lava','acid','rift','rift'][i]}:null);
// Liquid pools are placed off the main roads. Frozen/energy surfaces have separate visuals.
const POOLS=Z.flatMap((z,i)=>{let a={0:[-205,110,29,'water'],1:[-190,235,43,'water'],4:[248,267,33,'water'],5:[-215,170,48,'ice'],6:[-237,220,32,'lava'],7:[-210,245,35,'acid'],8:[248,280,32,'rift'],9:[245,283,32,'rift']}[i];return a?[{x:z.x+a[0],z:z.z+a[1],r:a[2],kind:a[3],zone:i,y:0}]:[]});
function channelX(ch,z){return ch.x+24*Math.sin((z-ch.z)/107)+11*Math.sin((z-ch.z)/49)}
function channelMask(ch,z,zr){return smooth((410-Math.abs(z-zr.z))/90)}
function rawTerrain(x,z,zr=zoneAt(x,z)){let D=WORLD_DESIGN[zr.i],u=x-zr.x,v=z-zr.z,edge=Math.min(CELL/2-Math.abs(u),CELL/2-Math.abs(v)),fade=smooth(edge/62),n=noise(x/90,z/90,11+zr.i),fine=noise(x/28,z/28,31+zr.i),y=2+((n-.40)*D.amp+(fine-.5)*D.rough*2)*fade;for(let [hx,hz,h,s] of D.hills){let d=((u-hx)**2+(v-hz)**2)/(s*s);if(d<12)y+=h*Math.exp(-d*1.65)*fade}if(zr.i===4)y+=(.5+.5*Math.sin(u/19+v/56+Math.sin(v/47)))*7*fade;if(zr.i>=5&&zr.i!==7)y+=Math.pow(Math.abs(Math.sin(u/53+v/67)),3)*D.rough*1.5*fade;let ch=CHANNELS[zr.i];if(ch){let d=Math.abs(x-channelX(ch,z)),k=channelMask(ch,z,zr);y-=ch.depth*Math.exp(-Math.pow(d/(ch.half*.49),2))*k;}return zr.i===0?valleyTerrain(x,z,y):y}
// Compile all paths and their grades once. Chunk-local segment lists avoid full-world searches.
const PATHS=[],ROAD_BINS=new Map();
function roadBin(x,z){return Math.floor(x/CHUNK)+','+Math.floor(z/CHUNK)}
function pathHeight(x,z,zr){const y=Math.max(-4,rawTerrain(x,z,zr));return zr.i===0?valleyRoadHeight(x,z,y):y}
for(let zr of Z){let D=WORLD_DESIGN[zr.i],ch=CHANNELS[zr.i];if(ch){ch.y=Math.max(3,(pathHeight(ch.x-ch.half,ch.z,zr)+pathHeight(ch.x+ch.half,ch.z,zr))/2)+.35;}
 let layout=D.paths.map(p=>p.map(q=>q.slice()));if(ch)layout[1]=[[0,0],[72,66],[150,142],[285,142],[350,65],[448,0]];
 let bossOffset=bossZ(zr)-zr.z;layout.push([[0,0],[bossOffset>0?32:-32,bossOffset*.38],[bossOffset>0?-12:12,bossOffset*.77],[0,bossOffset]]);
 let basePaths=layout.slice();for(let [u,v,kind] of D.poi){if(zr.i===0&&valleyAvoidAutoSpur(u,v,zr))continue;let best=Infinity,a=null;for(let path of basePaths)for(let j=0;j<path.length-1;j++){let p=path[j],q=path[j+1],dx=q[0]-p[0],dz=q[1]-p[1],t=clamp(((u-p[0])*dx+(v-p[1])*dz)/(dx*dx+dz*dz||1),0,1),x=p[0]+dx*t,z=p[1]+dz*t,dd=Math.hypot(u-x,v-z);if(dd<best){best=dd;a=[x,z]}}if(a&&best>28&&best<220){let dx=(u-a[0])/best,dz=(v-a[1])/best,stop=Math.min(20,best*.30);layout.push([a,[lerp(a[0],u,.53)+dz*7,lerp(a[1],v,.53)-dx*7],[u-dx*stop,v-dz*stop]])}}
 for(let [idx,local] of layout.entries()){
  if(ch&&idx===1){local=[[0,0],[72,66],[150,142],[285,142],[350,65],[448,0]];}let pts=local.map(([x,z])=>({x:zr.x+x,z:zr.z+z,y:pathHeight(zr.x+x,zr.z+z,zr)}));
  // The base/camp and matching border crossings are fixed to safe grades.
  for(let p of pts){if(Math.hypot(p.x-zr.x,p.z-zr.z)<1||Math.abs(p.x-zr.x)>=447||Math.abs(p.z-zr.z)>=447)p.y=2;if(Math.hypot(p.x-zr.x,p.z-bossZ(zr))<1)p.y=3;if(zr.i===0&&valleyOnBridge(p.x,p.z,.1))p.y=VALLEY_BRIDGE.deckY;if(ch&&Math.abs(p.z-ch.z)<18&&Math.abs(p.x-ch.x)<130)p.y=ch.y;}
  // Catmull-Rom curve, with all junction points preserved exactly. For bridges use straight deck spans.
  let rounded=[pts[0]];for(let j=0;j<pts.length-1;j++){let a=pts[Math.max(0,j-1)],b=pts[j],c=pts[j+1],d=pts[Math.min(pts.length-1,j+2)];let n=Math.max(2,Math.ceil(Math.hypot(c.x-b.x,c.z-b.z)/(zr.i===0?7:20)));for(let k=1;k<=n;k++){let t=k/n,f=(a,b,c,d)=>.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t);let linear=(ch&&idx===1)||(zr.i===0&&valleyOnBridge(b.x,b.z,.1)&&valleyOnBridge(c.x,c.z,.1));rounded.push({x:linear?lerp(b.x,c.x,t):clamp(f(a.x,b.x,c.x,d.x),zr.x-448,zr.x+448),z:linear?lerp(b.z,c.z,t):clamp(f(a.z,b.z,c.z,d.z),zr.z-448,zr.z+448),y:lerp(b.y,c.y,t)})}}
  let w=(zr.i===2?5:zr.i===3?7.6:idx<4?4.5:3.0);if(idx>3&&zr.i===2)w=3.0;if(zr.i===0)w=idx<=3?(idx===3?3.38:3.8):1.95;
  let route={zone:zr.i,points:rounded,width:w,main:idx<4};PATHS.push(route);
  for(let j=0;j<rounded.length-1;j++){let a=rounded[j],b=rounded[j+1],dx=b.x-a.x,dz=b.z-a.z,l2=dx*dx+dz*dz;if(l2<.01)continue;let seg={a,b,dx,dz,l2,w,zone:zr.i,main:idx<4};let pad=w+24;for(let cz=Math.floor((Math.min(a.z,b.z)-pad)/CHUNK);cz<=Math.floor((Math.max(a.z,b.z)+pad)/CHUNK);cz++)for(let cx=Math.floor((Math.min(a.x,b.x)-pad)/CHUNK);cx<=Math.floor((Math.max(a.x,b.x)+pad)/CHUNK);cx++){let k=cx+','+cz;if(!ROAD_BINS.has(k))ROAD_BINS.set(k,[]);ROAD_BINS.get(k).push(seg)}}
 }
}
function pathInfo(x,z){let best=null,d2=Infinity;for(let s of ROAD_BINS.get(roadBin(x,z))||[]){let t=clamp(((x-s.a.x)*s.dx+(z-s.a.z)*s.dz)/s.l2,0,1),dx=x-s.a.x-s.dx*t,dz=z-s.a.z-s.dz*t,q=dx*dx+dz*dz;if(q<d2){d2=q;best={d:Math.sqrt(q),w:s.w,y:lerp(s.a.y,s.b.y,t),main:s.main,zone:s.zone}}}return best}
for(let p of POOLS){p.y=rawTerrain(p.x,p.z,Z[p.zone])-.7;}
function poolAt(x,z){let p=POOLS.find(p=>Math.hypot(x-p.x,z-p.z)<p.r);return p||null}
function channelAt(x,z){let zr=zoneAt(x,z),ch=CHANNELS[zr.i];if(!ch||channelMask(ch,z,zr)<.45||Math.abs(x-channelX(ch,z))>ch.w*.64)return null;return ch}
function heightAt(x,z){let zr=zoneAt(x,z),y=rawTerrain(x,z,zr),p=pathInfo(x,z),ch=CHANNELS[zr.i];if(p){let s=1-smooth((p.d-p.w)/(zr.i===2||zr.i===3?12:21)),under=ch&&Math.abs(z-ch.z)<ch.w*1.1&&Math.abs(x-ch.x)<ch.half-3;if(!under&&!(zr.i===0&&(valleyUnderBridge(x,z)||valleyAtBank(x,z,.8))))y=lerp(y,p.y,s*.99)}

 // Camp plateau and boss arena are kept usable; large arenas blend gently into the land.
 let d=regionDistance(x,z,zr);y=lerp(2,y,smooth((d-(zr.i===0?36:18))/44));let db=Math.hypot(x-zr.x,z-bossZ(zr)),ar=Math.min(185,Math.max(19,zr.bossSize*.35+12));y=lerp(3,y,smooth((db-ar)/(zr.i>6?90:45)));
 for(let p of POOLS){let d=Math.hypot(x-p.x,z-p.z);if(d<p.r*1.25){let k=1-smooth((d-p.r*.82)/(p.r*.43)),bottom=p.kind==='ice'?p.y+.02:p.y-1.5;y=lerp(y,bottom,k)}}
 if(ch&&Math.abs(z-ch.z)<18&&Math.abs(x-ch.x)>=ch.half-7&&Math.abs(x-ch.x)<ch.half+45){let k=(1-smooth((Math.abs(z-ch.z)-ch.w/2)/10))*(1-smooth((Math.abs(x-ch.x)-ch.half-5)/35));y=lerp(y,ch.y,k)}
if(zr.i!==0)return y;return pioneerGrade(x,z,valleyUnderBridge(x,z)?Math.min(y,VALLEY_BRIDGE.deckY-.59):valleyAtBank(x,z,.65)?y:valleyRoadHeight(x,z,y),HOME)}
function waterAt(x,z){const stream=valleyWaterAt(x,z);if(stream)return stream;let p=poolAt(x,z);if(p&&['water','acid'].includes(p.kind))return p;let ch=channelAt(x,z);if(ch&&['water','acid'].includes(ch.kind))return {y:heightAt(x,z)+.7,kind:ch.kind};return null}
function surfaceAt(x,z,y,normalY=1,paintRoad=true){let zr=zoneAt(x,z),p=pathInfo(x,z),pool=poolAt(x,z),ch=channelAt(x,z);if(zr.i===0&&valleyWaterAt(x,z))return paintRoad?{tile:9,col:[.60,.83,.89]}:{tile:10,col:[.61,.57,.48]};if(pool&&pool.kind==='ice')return {tile:11,col:[.65,.86,.98]};if(ch&&(!p||p.d>p.w||Math.abs(z-ch.z)<ch.w)&&Math.abs(x-channelX(ch,z))<ch.w*.6){if(ch.kind==='water'||ch.kind==='acid')return {tile:9,col:[.7,.9,.9]};if(ch.kind==='lava'||ch.kind==='rift')return {tile:13,col:ch.kind==='lava'?[1.25,.29,.035]:[.73,.22,1.2]};if(ch.kind==='ice')return {tile:11,col:[.66,.84,.95]};return {tile:10,col:[.80,.62,.42]}}
 if(paintRoad&&p&&p.d<p.w&&!withinPioneerStreets(x,z,HOME)){let urban=zr.i===2||zr.i===3;return {tile:urban?1:zr.i===5?11:zr.i===6||zr.i>=7?10:8,col:urban?[.89,.91,.9]:zr.i===5?[.74,.81,.86]:zr.i===6?[.56,.51,.47]:zr.i>=7?[.77,.53,.52]:[.78,.72,.61]}}
 let n=noise(x/47,z/47,91+zr.i),nn=noise(x/11,z/11,19+zr.i),base=rgb(zr.ground),tile=[0,0,0,2,8,11,10,10,10,10][zr.i];if(normalY<.80){tile=10;return {tile,col:base.map((c,i)=>Math.min(1.12,.50+c*.45+(i===0?.04:0)))}}if(zr.i===0||zr.i===1){if(n<.28)tile=8;else if(n>.75&&zr.i===1)tile=10;}if(zr.i===2||zr.i===3){tile=n>.62?2:0;}if(zr.i===5&&n<.27)tile=10;let f=.82+.22*n+.10*nn;let col=base.map(v=>(.48+v*.72)*f);if(zr.i===4)col=[1.0,.88,.64].map(v=>v*f);if(zr.i===7)col=[.95,.62,.48].map(v=>v*f);if(zr.i===8)col=[.67,.56,.70].map(v=>v*f);if(zr.i===9)col=[.69,.61,.98].map(v=>v*f);return {tile,col}}

const LAKES=POOLS;
P.y=heightAt(P.x,P.z);P.hp=maxHP();
// Optional genuine Three.js renderer, with native WebGL2 fallback for offline single-file edition.
class ThreeRender{constructor(){const T=window.THREE;this.T=T;this.r=new T.WebGLRenderer({canvas:C,antialias:false,powerPreference:'high-performance'});this.r.setClearColor(0xa9c4d2);this.r.outputColorSpace=T.SRGBColorSpace;this.scene=new T.Scene();this.weaponScene=new T.Scene();this.cam=new T.PerspectiveCamera(76,1,.06,5200);this.tex=new T.CanvasTexture(atlas);this.tex.colorSpace=T.SRGBColorSpace;this.tex.magFilter=T.NearestFilter;this.tex.minFilter=T.NearestMipmapLinearFilter;this.tex.anisotropy=4;this.mat=new T.MeshLambertMaterial({map:this.tex,vertexColors:true,side:T.DoubleSide});this.wTex=new T.CanvasTexture(weaponAtlas);this.wTex.colorSpace=T.SRGBColorSpace;this.wTex.anisotropy=4;this.wMat=new T.MeshStandardMaterial({map:this.wTex,vertexColors:true,side:T.DoubleSide,metalness:.38,roughness:.47});this.shadowMat=new T.MeshBasicMaterial({color:0x20242b,transparent:true,opacity:.25,depthWrite:false,side:T.DoubleSide});this.static={};this.dynamic={};this.weapon={};this.geometry={};this.gl={DYNAMIC_DRAW:35048,STATIC_DRAW:35044};this.backend='Three.js '+T.REVISION;for(let scene of [this.scene,this.weaponScene]){scene.add(new T.HemisphereLight(0xe0f1ff,0x7c775b,1.7));let l=new T.DirectionalLight(0xffe5b7,1.5);l.position.set(-.5,1,.7);scene.add(l)}this.scene.fog=new T.FogExp2(0xa9c4d2,.00048)}geo(a){let T=this.T,g=new T.BufferGeometry(),p=[],n=[],u=[],c=[];for(let i=0;i<a.length;i+=11){p.push(...a.slice(i,i+3));n.push(...a.slice(i+3,i+6));u.push(...a.slice(i+6,i+8));c.push(...a.slice(i+8,i+11))}g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.setAttribute('color',new T.Float32BufferAttribute(c,3));return g}setTerrain(a){if(this.terrain){this.scene.remove(this.terrain);this.terrain.geometry.dispose()}this.terrain=new this.T.Mesh(this.geo(a),this.mat);this.scene.add(this.terrain)}update(group,store){const T=this.T,scene=store===this.weapon?this.weaponScene:this.scene;for(let k in GEO){let arr=group[k]||[],m=store[k];if(!arr.length){if(m)m.count=0;continue}if(!m||m.instanceMatrix.count<arr.length){if(m){scene.remove(m);m.dispose()}let geom=this.geometry[k]??=this.geo(GEO[k]);m=store[k]=new T.InstancedMesh(geom,k==='shadow'?this.shadowMat:store===this.weapon?this.wMat:this.mat,Math.max(arr.length,Math.ceil(arr.length*1.25)));m.frustumCulled=false;scene.add(m)}m.count=arr.length;let mat=new T.Matrix4(),color=new T.Color();for(let i=0;i<arr.length;i++){m.setMatrixAt(i,mat.fromArray(arr[i].m));m.setColorAt(i,color.setRGB(...arr[i].c))}m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true}}setStatic(g){this.update(g,this.static)}setDynamic(g){this.update(g,this.dynamic)}resize(w,h,s){this.r.setPixelRatio(s);this.r.setSize(w,h,false);this.cam.aspect=w/h;this.cam.updateProjectionMatrix()}render(cam){this.cam.position.set(...cam.eye);this.cam.lookAt(...cam.target);this.cam.fov=cam.fov;this.cam.updateProjectionMatrix();this.scene.background=new this.T.Color(...ENV.sky);this.scene.fog.color.copy(this.scene.background);this.r.autoClear=true;this.r.render(this.scene,this.cam);this.r.autoClear=false;this.r.clearDepth();this.cam.fov=70;this.cam.near=.025;this.cam.far=12;this.cam.updateProjectionMatrix();this.r.render(this.weaponScene,this.cam);this.cam.near=.06;this.cam.far=5200;this.cam.updateProjectionMatrix();this.r.autoClear=true}}
let renderer;try{renderer=window.CH_CREATE_RENDERER({canvas:C,geometry:GEO,atlas,weaponAtlas,environment:ENV})}catch(e){$('fatal').style.display='block';$('fatal').textContent='3D描画を開始できません。Chrome / Edge のハードウェアアクセラレーションを有効にしてください。\n'+e.message;throw e}
// Extra faceted monster meshes, shared by all creatures.
GEO.oval=roundedGeo([[-.5,0,0],[-.41,.27,.27],[-.22,.45,.45],[0,.5,.5],[.22,.45,.45],[.41,.27,.27],[.5,0,0]],12);GEO.armor=roundedGeo([[-.5,.22,.24],[-.38,.38,.40],[0,.5,.5],[.28,.42,.44],[.5,.18,.2]],9);GEO.spike=cylGeo(15,7,0,.5);GEO.branch=cylGeo(6,6,.15,.5);GEO.glow=boxGeo(15);GEO.lake=cylGeo(9,48,.5,.5);
// Region-specific assets. Shared meshes + instancing, no downloaded textures.
GEO.crystal=cylGeo(15,6,0,.5);GEO.column=cylGeo(10,10,.46,.5);GEO.wood=boxGeo(6);GEO.slat=boxGeo(5);GEO.soil=boxGeo(8);GEO.conifer=cylGeo(7,8,0,.5);GEO.bush=roundedGeo([[-.5,.20,.25],[-.27,.44,.45],[.12,.5,.48],[.39,.27,.25],[.5,.04,.04]],8);GEO.egg=roundedGeo([[-.5,.12,.12],[-.35,.42,.42],[0,.50,.50],[.30,.38,.38],[.5,0,0]],12);GEO.bone=cylGeo(15,9,.34,.5);GEO.rubble=rockGeo();GEO.ice=cylGeo(11,32,.5,.5);GEO.energy=cylGeo(13,32,.5,.5);
GEO.blades=(()=>{let m=new MeshData();for(let i=0;i<7;i++){let a=i*2.4,x=Math.sin(a)*.34,z=Math.cos(a)*.34,w=.055+hash(i,8,3)*.045,h=.25+hash(i,9,5)*.22;let dx=Math.cos(a)*w,dz=Math.sin(a)*w;m.tri([x-dx,0,z-dz],[x+dx,0,z+dz],[x+Math.sin(a)*.15,h,z+Math.cos(a)*.15],7,[[0,1],[1,1],[.5,0]],[.82,.96,.67]);}return m.finish()})();
const chunkCache=new Map();let activeChunks=[],obstacles=[],lastCX=-999,lastCZ=-999,lastQuality=-1;
function generateChunk(cx,cz){let zr=zoneAt(cx*CHUNK+64,cz*CHUNK+64),D=WORLD_DESIGN[zr.i],g={},far={},boxes=[];const r=(i,s=0)=>hash(cx*217+i,cz*79,s),add=(k,x,y,z,w,h,l,col,ry=0,rx=0,rz=0,nearOnly=false)=>{put(g,k,x,y,z,w,h,l,col,ry,rx,rz);if(!nearOnly)put(far,k,x,y,z,w,h,l,col,ry,rx,rz)};
 const inChunk=(x,z)=>Math.floor(x/CHUNK)===cx&&Math.floor(z/CHUNK)===cz;
 const solidBox=(x,z,w,l,y,h,extra={})=>boxes.push({x,z,w,l,y,h,...extra});
 const pole=(x,z,h,w,col=0x84674f,y=heightAt(x,z))=>add('trunk',x,y+h/2,z,w,h,w,col);
 const seg=(k,a,b,w,col,near=false,depth=w)=>{limb(g,k,a,b,w,depth,col);if(!near)limb(far,k,a,b,w,depth,col)};
 const safe=(x,z,pad=0)=>{if(x<4||x>W-4||z<4||z>H-4||poolAt(x,z)||channelAt(x,z)||valleyAtBank(x,z,.65+pad))return false;let a=zoneAt(x,z),d=Math.hypot(x-a.x,z-bossZ(a)),ar=Math.min(190,Math.max(25,a.bossSize*.45+14));if(regionDistance(x,z,a)<(a.i===0?37:23)+pad||d<ar+pad)return false;let p=pathInfo(x,z);if(p&&p.d<p.w+pad+2)return false;let ch=CHANNELS[a.i];if(ch&&Math.abs(z-ch.z)<16+pad&&Math.abs(x-ch.x)<ch.half+25)return false;if(a.i===0&&inTown(x,z,8+pad))return false;return true};
 function rock(x,z,s,i,collide=true,col=zr.accent){let y=heightAt(x,z);add('rock',x,y+s*.17,z,s,s*.84,s*.88,col,r(i,8)*TAU);if(collide&&s>3)solidBox(x,z,s*.64,s*.60,y,s*.56);}
 function tree(x,z,s,i,dead=false){let y=heightAt(x,z),pine=zr.i===5||zr.i===1&&r(i,4)>.62||zr.i===0&&(x>705?r(i,4)>.24:r(i,4)>.83),green=zr.i===9?0xac4563:zr.i===0?[0x798b4f,0x8eaa60,0x6d864c,0x9eaa61,0x567044][Math.floor(r(i,5)*5)]:zr.i===1?0x6e914f:0x7e945f;let trunkW=s*(dead?.08:.095);add('trunk',x,y+s*.36,z,trunkW,s*.75,trunkW,dead?0x4b3f41:0x9a7755);solidBox(x,z,trunkW*.85,trunkW*.85,y,s*.72);if(dead){for(let j=0;j<4;j++){let a=r(i,j+20)*TAU,bb=[x+Math.cos(a)*s*.32,y+s*(.65+j*.055),z+Math.sin(a)*s*.32];seg('branch',[x,y+s*(.33+j*.1),z],bb,trunkW*.46,0x6e5148);seg('branch',bb,[bb[0]+Math.cos(a+.7)*s*.13,bb[1]+s*.14,bb[2]+Math.sin(a+.7)*s*.13],trunkW*.21,0x65504b,true)}return;}
 if(pine){for(let j=0;j<4;j++){let q=1-j*.19;add('conifer',x,y+s*(.43+j*.145),z,s*.65*q,s*.49*q,s*.65*q,zr.i===5?0xb9c9c5:green,r(i,j)*TAU);if(zr.i===5)add('conifer',x,y+s*(.48+j*.145),z,s*.63*q,s*.40*q,s*.63*q,0xe2e9e8,0,0,0,true)}}else{for(let j=0;j<3;j++){let a=r(i,j+17)*TAU,b=[x+Math.cos(a)*s*.20,y+s*(.69+j*.055),z+Math.sin(a)*s*.20];seg('branch',[x,y+s*.43,z],b,trunkW*.45,0x87684c);add('bush',...b,s*.61,s*.39,s*.59,green,a);add('bush',b[0],b[1]+s*.105,b[2],s*.41,s*.27,s*.43,green,a,0,0,true)}add('bush',x,y+s*.89,z,s*.56,s*.37,s*.56,green,r(i,5)*TAU)}add('shadow',x,y+.045,z,s*.74,1,s*.74,0xffffff,0,0,0,true)}
 function crystal(x,z,s,i,col){let y=heightAt(x,z);for(let j=0;j<5;j++){let a=r(i,j+22)*TAU,k=j===0?1:.35+r(i,j+5)*.45,xx=x+Math.sin(a)*s*.25*(j!==0),zz=z+Math.cos(a)*s*.25*(j!==0);add('crystal',xx,y+s*k*.40,zz,s*k*.36,s*k,s*k*.33,col,a,Math.sin(a)*.32,Math.cos(a)*.25);if(j===0)add('crystal',xx,y+s*k*.50,zz,s*k*.17,s*k*.7,s*k*.14,0xe5d3ff,a,0,0,true)}if(s>5)solidBox(x,z,s*.38,s*.38,y,s*.75)}
 function ruins(x,z,s,i){let y=heightAt(x,z),stone=0xa6a08a;for(let j=0;j<4;j++){let a=j*TAU/4+.2,xx=x+Math.cos(a)*s*.39,zz=z+Math.sin(a)*s*.39,yy=heightAt(xx,zz),h=s*(.24+r(i,j+1)*.43);add('brick',xx,yy+h/2,zz,s*.18,h,s*.16,stone);add('concrete',xx,yy+h+.3,zz,s*.21,.6,s*.19,0xbcb49b);solidBox(xx,zz,s*.18,s*.16,yy,h)}for(let j=0;j<5;j++){let xx=x-s*.5+j*s*.22,zz=z+s*.45,h=s*(.12+r(i,j+10)*.23);add('brick',xx,y+h/2,zz,s*.23,h,s*.11,stone);solidBox(xx,zz,s*.23,s*.11,y,h)}for(let j=0;j<7;j++)rock(x+(r(i,j+23)-.5)*s,z+(r(i,j+33)-.5)*s,1+r(i,j+11)*2,j+i,false,0x98968a)}
 function arch(x,z,s,i,col=0xa39b8d,style='rock'){let y=heightAt(x,z),span=s*.85,H=s*.57;for(let side of [-1,1]){let xx=x+side*span/2;add(style,xx,y+H*.32,z,s*.19,H*.75,s*.25,col);solidBox(xx,z,s*.16,s*.23,y,H*.65)}let pts=[];for(let j=0;j<=12;j++){let a=j*Math.PI/12;pts.push([x+Math.cos(a)*span/2,y+H*.48+Math.sin(a)*H*.53,z])}for(let j=0;j<12;j++)seg(style,pts[j],pts[j+1],s*.16,col,false,s*.22);}
 function bones(x,z,s,i){let y=heightAt(x,z),bone=0xd9cdb3;for(let j=0;j<7;j++){let zz=z+(j-3)*s*.115,xx=x+Math.sin(j*.6)*s*.06,yy=heightAt(xx,zz);add('oval',xx,yy+s*.09,zz,s*.20,s*.15,s*.14,bone);for(let side of [-1,1]){let pts=[];for(let k=0;k<=6;k++){let a=k*Math.PI/6;pts.push([xx+side*Math.sin(a)*s*.26,yy+s*.1+(1-Math.cos(a))*s*.19,zz+Math.sin(a)*s*.055]);}for(let k=0;k<6;k++)seg('bone',pts[k],pts[k+1],s*(.038-k*.003),bone)}}add('armor',x,y+s*.16,z-s*.53,s*.48,s*.29,s*.34,bone);for(let q of [-1,1]){add('oval',x+q*s*.14,y+s*.17,z-s*.68,s*.12,s*.09,s*.09,0x4a4340);seg('bone',[x+q*s*.14,y+s*.12,z-s*.65],[x+q*s*.19,y+s*.25,z-s*.86],s*.055,bone)} }
 function nest(x,z,s,i,hive=false){let y=heightAt(x,z),col=hive?0x94624f:0xb18b58,hi=hive?0xe1a36a:0xd9b97d;add('rock',x,y+s*.20,z,s,s*.65,s*.84,col);for(let j=0;j<(hive?15:10);j++){let a=j*2.4,q=.23+.12*r(i,j+5),xx=x+Math.cos(a)*s*q,zz=z+Math.sin(a)*s*q,yy=y+s*(.2+.17*r(i,j+7));add('egg',xx,yy,zz,s*.24,s*.32,s*.25,hi,a,0,0);add('oval',xx,yy+s*.015,zz+s*.04,s*.12,s*.16,s*.04,0x4d3931,a,0,0,true)}for(let j=0;j<7;j++){let a=j*TAU/7,xx=x+Math.sin(a)*s*.41,zz=z+Math.cos(a)*s*.41;seg('bone',[xx,y+s*.15,zz],[xx+Math.sin(a)*s*.08,y+s*.55,zz+Math.cos(a)*s*.08],s*.085,hi)}solidBox(x,z,s*.63,s*.57,y,s*.55)}
 function web(x,z,s,i){let y=heightAt(x,z),a=[x-s*.48,y+s*.65,z],b=[x+s*.48,y+s*.65,z],c=[x,y+s*.15,z];tree(a[0],a[2],s,i,true);tree(b[0],b[2],s,i+1,true);let cen=[x,y+s*.43,z],rim=[];for(let j=0;j<9;j++){let th=j*TAU/9;let p=[x+Math.cos(th)*s*.47,y+s*.43+Math.sin(th)*s*.26,z+Math.sin(th*2)*s*.045];rim.push(p);seg('solid',cen,p,.045,0xc2c9bd,true)}for(let q of [.32,.62,.93])for(let j=0;j<9;j++){let a=rim[j].map((v,k)=>lerp(cen[k],v,q)),b=rim[(j+1)%9].map((v,k)=>lerp(cen[k],v,q));seg('solid',a,b,.037,0xb7c2b7,true)}for(let j=0;j<7;j++)add('egg',x+(r(i,j+9)-.5)*s*.28,y+s*.27+r(i,j+1)*s*.19,z+.2+r(i,j+8)*.7,s*.13,s*.19,s*.13,0xd7b9a0)}
 function building(x,z,i,forced=false){let y=heightAt(x,z),high=zr.i===3,w=high?12+r(i,2)*17:7+r(i,2)*9,l=high?13+r(i,3)*19:7+r(i,3)*8,h=high?15+r(i,4)*52:3.7+r(i,4)*7,kind=Math.floor(r(i,5)*5),cols=[0xa09c91,0xc6b5a3,0x87999a,0xb19779,0xa9aa95],col=cols[kind];if(!forced&&(!safe(x,z,Math.hypot(w,l)*.53)||boxes.some(b=>Math.abs(x-b.x)<(w+b.w)*.55+1&&Math.abs(z-b.z)<(l+b.l)*.55+1)))return;
 let ground=heightAt(x,z);add('concrete',x,ground-.23,z,w+.4,.55,l+.4,0x898d87);add(high?'building':kind===2?'concrete':'brick',x,ground+h/2,z,w,h,l,col);solidBox(x,z,w,l,ground,h);
 if(high){let topH=2+r(i,7)*7;if(kind===0||kind===2){add('building',x+w*.15,ground+h+topH/2,z,w*.55,topH,l*.67,col);solidBox(x+w*.15,z,w*.55,l*.67,ground+h,topH)}else add('concrete',x,ground+h+.45,z,w+.6,.9,l+.6,0x989c96);for(let j=0;j<3;j++){let xx=x+(j-1)*w*.26;add('metal',xx,ground+h+1,z,1.6,2,2.3,0x626b6c,0,0,0,true)}if(kind===3){for(let j=0;j<4;j++)add('concrete',x,ground+2+j*(h-4)/4,z-l*.51,w+.5,.35,1.1,0xadafa3,0,0,0,true)}if(kind===4)for(let j=0;j<4;j++)add('metal',x+(j-1.5)*w*.22,ground+h*.49,z-l*.54,.23,h*.98,.22,0x88969a,0,0,0,true);if(r(i,21)>.5){add('metal',x+w*.3,ground+h+3.5,z,0.3,7,.3,0x9b877d);add('solid',x+w*.3,ground+h+6.7,z,2.5,.25,.25,0xbdb9a8)}}
 else{if(kind<3){add('roof',x,ground+h+1.45,z,w+.65,2.9,l+.75,[0x64574c,0x826354,0x455f66][kind],kind===1?Math.PI/2:0);solidBox(x,z,w,l,ground+h,1.1)}else{add('concrete',x,ground+h+.20,z,w+.55,.40,l+.55,0x999d92);if(kind===4){add('brick',x-w*.29,ground+h+1.05,z+l*.19,w*.45,2.1,l*.48,col);solidBox(x-w*.29,z+l*.19,w*.45,l*.48,ground+h,2.1)}}let side=r(i,14)>.5?1:-1;add('solid',x,ground+1.12,z+side*(l/2+.05),1.1,2.24,.12,0x4e5148,0,0,0,true);for(let k of [-1,1]){add('glass',x+k*w*.29,ground+h*.62,z+side*(l/2+.07),w*.23,h*.23,.12,0x919ea0,0,0,0,true);add('slat',x+k*w*.29,ground+h*.46,z+side*(l/2+.09),w*.27,.18,.30,0x99948a,0,0,0,true)}if(r(i,25)>.4)add('brick',x-w*.29,ground+h+2.1,z,.78,2.8,.78,0x997664);if(r(i,29)>.42){add('wood',x-w*.53,ground+.5,z, .15,1, l*.84,0x8c7a63,0,0,0,true);}}
 add('shadow',x,ground+.04,z,w+2,1,l+2,0xffffff,0,0,0,true);}
 function car(x,z,i){let y=heightAt(x,z),col=[0x777e82,0x8c654f,0x85866c,0xaaa49a][i%4];add('metal',x,y+.63,z,1.92,.77,4.2,col);add('metal',x,y+1.15,z-.25,1.65,.63,2.02,col);add('glass',x,y+1.2,z+.76,1.48,.42,.10,0x889b9f);for(let a of [-1,1])for(let b of [-1,1])add('wheel',x+a*.94,y+.34,z+b*1.34,.66,.24,.66,0x292e2f,0,0,Math.PI/2);solidBox(x,z,1.9,4.2,y,1.45)}
 function park(x,z,s,i){let y=heightAt(x,z);add('concrete',x,y+.08,z,s,.15,s,0xb7b8a4);for(let j=0;j<4;j++){let a=j*TAU/4+.55;tree(x+Math.cos(a)*s*.38,z+Math.sin(a)*s*.38,7+j,i+j);let xx=x+Math.cos(a)*s*.27,zz=z+Math.sin(a)*s*.27,yy=heightAt(xx,zz);add('wood',xx,yy+.53,zz,2.6,.15,.52,0x9c7754,a);add('metal',xx,yy+.25,zz,.2,.5,.48,0x58676a)}add('lake',x,y+.3,z,7,.5,7,0xffffff);add('column',x,y+.85,z,1.1,1.65,1.1,0xb8c0b5);add('oval',x,y+1.68,z,.6,.7,.6,0xbfc7b9)}
 function tower(x,z,s,i){let y=heightAt(x,z);add('concrete',x,y+s*.40,z,s*.16,s*.8,s*.16,0x979fa0);solidBox(x,z,s*.16,s*.16,y,s*.8);add('metal',x,y+s*.75,z,s*.34,s*.09,s*.34,0x879294);add('column',x,y+s*.91,z,s*.06,s*.35,s*.06,0x9caaac);for(let q of [.37,.63,.86])add('solid',x,y+s*q,z,s*.27,.4,s*.27,0xb5b9ad);add('glow',x,y+s*1.09,z,.8,.8,.8,0xf18856)}
 function bridge(ch){let x=ch.x,z=ch.z,y=ch.y,w=zr.i===0?7:9,L=ch.half*2+10,col=zr.i===6?0x6c6a66:0x927b5b;add(zr.i===6?'metal':'wood',x,y-.29,z,L,.58,w,col);solidBox(x,z,L,w,y-.58,.58,{deck:true});for(let j=0;j<=Math.ceil(L/3);j++){let xx=x-L/2+L*j/Math.ceil(L/3);add('slat',xx,y+.025,z,.13,.06,w,0xbca887,0,0,0,true);if(j%2===0)for(let sign of [-1,1]){add('wood',xx,y+.5,z+sign*(w*.48),.14,1,.14,0x6e5845,0,0,0,true)}}for(let sign of [-1,1]){add('wood',x,y+.82,z+sign*w*.48,L,.15,.14,0x7d6653);add('wood',x,y+.40,z+sign*w*.48,L,.11,.10,0x7d6653)}for(let sign of [-1,1]){let xx=x+sign*L*.33,bot=heightAt(xx,z);if(y>bot+.5)add('column',xx,(bot+y)/2-.35,z,2.2,y-bot,2.2,0x817b71)} }
 function landmark(x,z,kind,i){let y=heightAt(x,z);let s=zr.i>=7?36:zr.i===5||zr.i===6?27:zr.i===4?24:zr.i===3?28:17;switch(kind){
 case 'ruin':case 'temple':ruins(x,z,s,i);arch(x,z-s*.24,s*.7,i,0xb0a58e,'brick');break;
 case 'arch':arch(x,z,s*1.25,i,zr.i===4?0xc2a277:0x8c8986);break;
 case 'tree':tree(x,z,31,i);for(let j=0;j<6;j++){let a=j*TAU/6,xx=x+Math.sin(a)*11,zz=z+Math.cos(a)*11;seg('branch',[x,y+5,z],[xx,heightAt(xx,zz)+.35,zz],1.9,0x84674f)}break;
 case 'web':web(x,z,s*.78,i);break;
 case 'nest':case 'hive':nest(x,z,s,i,kind==='hive');if(kind==='hive'){nest(x+s*.6,z+s*.22,s*.56,i+4,true);nest(x-s*.65,z+s*.30,s*.45,i+9,true)}break;
 case 'bones':bones(x,z,s*(zr.i>=4?1.4:1),i);break;
 case 'park':park(x,z,s*1.12,i);break;
 case 'tower':tower(x,z,88,i);break;
 case 'waterTower':for(let a of [-1,1])for(let b of [-1,1])pole(x+a*2.1,z+b*2.1,11,.35,0x947864);add('column',x,y+12,z,6,4.4,6,0xa99a83);add('roof',x,y+15,z,6.4,1.4,6.4,0x866a5a);break;
 case 'outpost':for(let a of [-1,1])for(let b of [-1,1])pole(x+a*2.3,z+b*2.3,8,.44);add('wood',x,y+7.9,z,5.2,.5,5.2,0xa08a70);add('wood',x,y+9.2,z,5.2,2.4,5.2,0x827868);add('roof',x,y+11,z,6.3,2,6.3,0x815e49);solidBox(x,z,5,5,y,8);break;
 case 'school':case 'research':case 'garage':case 'mine':{let w=s*.96,l=s*.70,h=kind==='school'?8:5;for(let side of [-1,1]){add('brick',x+side*w*.45,y+h/2,z,w*.14,h,l,0xa29e8d);solidBox(x+side*w*.45,z,w*.14,l,y,h)}add('metal',x,y+h/2,z-l*.43,w,h,l*.12,0x8d918a);solidBox(x,z-l*.43,w,l*.12,y,h);add('roof',x,y+h+1.25,z,w+1,2.5,l+1,0x6e7370);for(let j=0;j<3;j++)add('metal',x+(j-1)*3,y+.8,z,1.2,1.6,1.4,0x827464);if(kind==='research')tower(x+w*.7,z,20,i);if(kind==='garage'){car(x-5,z+l*.9,i);car(x+4,z+l*.85,i+1)}if(kind==='mine')for(let j=0;j<5;j++){add('metal',x-1,y+.06,z+l*.6+j*1.2,.1,.12,1.3,0x99897e);add('metal',x+1,y+.06,z+l*.6+j*1.2,.1,.12,1.3,0x99897e);add('wood',x,y+.035,z+l*.6+j*1.2,2.5,.07,.35,0x7f6656)}break}
 case 'crystal':crystal(x,z,s*.8,i,zr.i===5?0x71c7e4:zr.i===6?0xe96f37:zr.i===4?0xe2b662:0xa580e6);for(let j=0;j<4;j++){let a=j*TAU/4;crystal(x+Math.cos(a)*s*.45,z+Math.sin(a)*s*.45,s*.33,i+j,zr.i===5?0x8cdae7:0xb39be9)}break;
 case 'oasis':for(let j=0;j<9;j++){let a=j*TAU/9;tree(x+Math.cos(a)*39,z+Math.sin(a)*39,8+j%3,i+j)}break;
 case 'falls':{let xx=x-8,zz=z,yy=heightAt(xx,zz);for(let j=0;j<6;j++)add('rock',xx+(j-2.5)*3,yy+8+(j%2)*2,zz+4,5,18,6,zr.i===5?0x8293a0:0x8a8778);for(let j=0;j<5;j++)add(zr.i===5?'ice':'solid',xx+(j-2)*1.7,yy+6.6,zz,1.6,13.2,.32,zr.i===5?0xa0d7ed:0x90c8d7,0,0,.03*Math.sin(j));break}
 case 'volcano':for(let j=0;j<8;j++){let a=j*TAU/8;add('rock',x+Math.cos(a)*s*.31,y+s*.35,z+Math.sin(a)*s*.31,s*.36,s*.9,s*.40,0x524b48,a)}add('energy',x,y+s*.64,z,s*.38,.6,s*.38,0xff5a16);break;
 case 'obelisk':for(let j=0;j<4;j++){let a=j*TAU/4,h=s*(j===0?1.8:.6);add('rock',x+Math.cos(a)*s*.23,y+h*.38,z+Math.sin(a)*s*.23,s*.17,h,s*.17,0x4c4255,a,0,.07);add('crystal',x+Math.cos(a)*s*.23,y+h*.56,z+Math.sin(a)*s*.23,s*.09,h*.55,s*.11,0xca54d6,a)}break;
 case 'ring':case 'wheel':{let R=s*.68,H=R+2,pts=[];for(let j=0;j<=24;j++){let a=j*TAU/24;pts.push([x+Math.cos(a)*R,y+H+Math.sin(a)*R,z])}for(let j=0;j<24;j++){seg(kind==='ring'?'concrete':'metal',pts[j],pts[j+1],kind==='ring'?s*.10:.34,kind==='ring'?0x9893ad:0xa08067);if(kind==='wheel'&&j%3===0){seg('metal',[x,y+H,z],pts[j],.18,0x99806d);add('metal',pts[j][0],pts[j][1]-.6,z,1.8,1.1,1.6,0x998369)}}if(kind==='ring'){for(let j=0;j<8;j++){let a=j*TAU/8;add('glow',x+Math.cos(a)*R,y+H+Math.sin(a)*R,z+.35,.85,.85,.3,0xcfa8ff)}}else for(let side of [-1,1])seg('metal',[x+side*R*.6,y,z],[x,y+H,z],.7,0x8b7770);break}
 case 'float':for(let j=0;j<6;j++){let a=j*TAU/6,xx=x+Math.cos(a)*s*.66,zz=z+Math.sin(a)*s*.66,h=10+j*5;add('rock',xx,y+h,zz,10+j*2,8+j,9+j*2,0x777184,a,0,Math.PI);add('crystal',xx,y+h+5,zz,2,6,2,0xbca0ef,a)}break;
 case 'highway':{let span=38,yy=y+4.3;add('road',x,yy,z,span,.65,6,0xb1b4ad);solidBox(x,z,span,6,yy-.325,.65,{deck:true});for(let j=0;j<4;j++){let xx=x-15+j*10;add('concrete',xx,y+2,z,1.5,4,2.5,0x8e9694)}for(let j=0;j<14;j++){let xx=x-span/2-1-j*1.4;let h=Math.max(heightAt(xx,z),yy+.325-(j+1)*.28);add('road',xx,h-.22,z,1.4,.44,6,0xb1b4ad);solidBox(xx,z,1.4,6,h-.44,.44,{deck:true})}break;}
 }}
 // Coherent urban lots: buildings follow the curved network, without filling the roads.
 if(zr.i===2||zr.i===3){let lot=zr.i===3?36:24;let lx0=Math.ceil((cx*CHUNK+5)/lot),lx1=Math.floor(((cx+1)*CHUNK-5)/lot),lz0=Math.ceil((cz*CHUNK+5)/lot),lz1=Math.floor(((cz+1)*CHUNK-5)/lot);for(let lz=lz0;lz<=lz1;lz++)for(let lx=lx0;lx<=lx1;lx++){let x=lx*lot+(hash(lx,lz,12)-.5)*3.5,z=lz*lot+(hash(lx,lz,13)-.5)*3.5;if(!inChunk(x,z)||zoneAt(x,z).i!==zr.i||D.poi.some(([u,v])=>Math.hypot(x-zr.x-u,z-zr.z-v)<36))continue;let p=pathInfo(x,z);if(p&&p.d<p.w+(zr.i===3?61:48)&&hash(lx,lz,16)>.09)building(x,z,500+lx*31+lz*19);}}
 // High-density detail clusters separated by large, readable traversal corridors.
 let count=[70,100,64,66,64,74,70,70,68,70][zr.i];for(let i=0;i<count;i++){let x=cx*CHUNK+5+r(i,1)*(CHUNK-10),z=cz*CHUNK+5+r(i,2)*(CHUNK-10);let d=r(i,3),n=noise(x/48,z/48,50+zr.i),grass=zr.i<=2;let local=zoneAt(x,z);if(local.i!==zr.i||!safe(x,z,.4))continue;let nearPOI=D.poi.some(([a,b])=>Math.hypot(x-zr.x-a,z-zr.z-b)<(zr.i>=7?29:20));if(nearPOI)continue;
 if(zr.i===2||zr.i===3){let p=pathInfo(x,z);if(i<36&&p&&p.d>p.w+4&&p.d<p.w+10&&safe(x,z,2.5)&&d>.60){car(x,z,i)}else if(d<.22&&n>.44&&safe(x,z,2))tree(x,z,5+r(i,8)*6,i);else if(d<.57)rock(x,z,.6+r(i,7)*2.5,i,false,0x999b94);else add('blades',x,heightAt(x,z)+.02,z,1.8,1.1,1.8,0x778e60,r(i,9)*TAU,0,0,true)}
 else if(zr.i===0){if(d<.17&&n>.44&&safe(x,z,3))tree(x,z,4+r(i,8)*9,i);else if(d<.25&&safe(x,z,2.5))rock(x,z,1.2+r(i,8)*6,i);else{let y=heightAt(x,z);for(let j=0;j<2;j++)add('blades',x+j*.65,y,z+j*.35,2.1,.9+r(i,j+6)*1.2,2.1,0x8ea760,r(i,j+3)*TAU,0,0,true);if(d>.87)add('egg',x,y+.23,z,.13,.26,.13,0xf0e7b3,0,0,0,true);if(d>.47)for(let j=0;j<4;j++){let xx=x+(r(i,j+40)-.5)*6,zz=z+(r(i,j+45)-.5)*6;if(safe(xx,zz,.3))add('blades',xx,heightAt(xx,zz),zz,2.5,.9+r(i,j+50)*1.6,2.5,0x8eaa64,r(i,j+54)*TAU,0,0,true)}}}
 else if(zr.i===1){if(d<.55&&n>.28&&safe(x,z,3))tree(x,z,8+r(i,8)*15,i);else if(d<.68)rock(x,z,1.5+r(i,8)*5,i,false,0x758174);else {let y=heightAt(x,z);add('blades',x,y+.02,z,2.3,1.7,2.3,0x759750,r(i,7)*TAU,0,0,true);if(d>.9)add('bush',x,y+.50,z,1.4,1.1,1.2,0x72854b,0,0,0,true)}}
 else if(zr.i===4){if(d<.39&&safe(x,z,3))rock(x,z,2+r(i,8)*(n>.60?12:4),i,true,0xb4a07d);else if(d>.93&&n>.55)add('blades',x,heightAt(x,z),z,1.1,.8,1.1,0xb3a172,0,0,0,true)}
 else if(zr.i===5){if(d<.31&&n>.38&&safe(x,z,3))tree(x,z,6+r(i,8)*12,i);else if(d<.64&&safe(x,z,2.5))rock(x,z,2+r(i,8)*(n>.65?10:4),i,true,0x9aa8b1);else if(d>.90&&safe(x,z,2))crystal(x,z,1+r(i,8)*3,i,0x8fc6da)}
 else if(zr.i===6){if(d<.44&&safe(x,z,3))rock(x,z,2+r(i,8)*(n>.60?11:5),i,true,0x655c56);else if(d<.58&&safe(x,z,2.5)){let s=2+r(i,8)*7,y=heightAt(x,z);add('column',x,y+s/2,z,s*.45,s,s*.45,0x746764,r(i,6)*TAU);solidBox(x,z,s*.35,s*.35,y,s)}else if(d>.91)crystal(x,z,2+r(i,8)*3,i,0xe47746)}
 else if(zr.i===7){if(d<.16&&n>.50&&safe(x,z,4))nest(x,z,3+r(i,8)*7,i);else if(d<.40)rock(x,z,2+r(i,8)*5,i,false,0x8c6658);else if(d>.67&&d<.90){let y=heightAt(x,z);add('egg',x,y+.7,z,.75,1.5, .78,0xc9a77c);add('egg',x+1.0,y+.45,z+.9,.55,.9,.53,0xbe8e67,0,0,0,true)}}
 else if(zr.i===8){if(d<.25&&safe(x,z,2.5))tree(x,z,5+r(i,8)*9,i,true);else if(d<.49&&safe(x,z,3))rock(x,z,2+r(i,8)*11,i,true,0x746873);else if(d>.89)crystal(x,z,2+r(i,8)*5,i,0xba69b8)}
 else {if(d<.28&&safe(x,z,3))crystal(x,z,2+r(i,8)*9,i,0xa28adb);else if(d<.47&&safe(x,z,2.5))rock(x,z,2+r(i,8)*9,i,true,0x89849f);else if(d>.85&&n>.4&&safe(x,z,3))tree(x,z,5+r(i,8)*8,i);}
 }
 // All authored landmarks are placed once, regardless of chunk boundaries.
 for(let a of Z){let d=WORLD_DESIGN[a.i];if(a.i!==zr.i&&!(Math.floor(a.x/CHUNK)===cx&&Math.floor(a.z/CHUNK)===cz))continue;for(let j=0;j<d.poi.length;j++){let [u,v,k]=d.poi[j],x=a.x+u,z=a.z+v;if(inChunk(x,z)){
    if(a.i===0&&Math.abs(x-VALLEY_RUIN.x)<.01&&Math.abs(z-VALLEY_RUIN.z)<.01)buildValleyLandmark('ruin',add,seg,solidBox,heightAt);
    else if(a.i===0&&Math.abs(x-VALLEY_TOWER.x)<.01&&Math.abs(z-VALLEY_TOWER.z)<.01)buildValleyLandmark('tower',add,seg,solidBox,heightAt);
    else landmark(x,z,k,100+j*13);
  }}let ch=CHANNELS[a.i];if(ch&&inChunk(ch.x,ch.z))bridge(ch);}
 if(zr.i===0){
  if(inChunk(VALLEY_BRIDGE.x,VALLEY_BRIDGE.z))buildValleyBridge(add,seg,solidBox,heightAt);
  if(inChunk(VALLEY_GATE.x,VALLEY_GATE.z))buildValleyLandmark('gate',add,seg,solidBox,heightAt);
  for(const [i,p] of valleyPlantings(cx,cz,CHUNK).entries()){
    let {x,z,v,kind}=p;
    const route=pathInfo(x,z),clear=route?route.d-route.w:40;
    if(clear<1.05||poolAt(x,z)||valleyOnBridge(x,z,4)||inTown(x,z,6))continue;
    const y=heightAt(x,z);
    if(kind==='tree'&&safe(x,z,1.35)){tree(x,z,4.9+v*6.4,i+406);continue;}
    if(kind==='shelf'){
     const color=[0x99907b,0x8c8676,0xa49b87][i%3],len=2.3+v*5.3,ry=v*1.8;
     add('rock',x,y+.38,z,len,.99+v*1.2,2.38,color,ry,0,.08);
     add('rock',x+.27,y+1.01,z,len*.81,.68+v*.71,2.16,0x97917d,ry-.08,0,.06);
     add('rock',x-.41,y-.05,z,len*.82,.47,2.85,0x797563,ry+.13,0,0,true);
     if(clear>3.2)solidBox(x,z,1.65,1.30,y,1.30);
    }else if(kind==='stone'){
     rock(x,z,.85+v*3.25,i+406,clear>3,[0x777865,0x9b9584,0x716e61][i%3]);
     for(let j=0;j<3;j++)if(!valleyWaterAt(x+(j-1)*.65,z+.70))add('rubble',x+(j-1)*.65,y+.04,z+.70,.44,.33,.38,0x87826f,i,0,0,true);
    }else{
     for(let j=0;j<3;j++)add('blades',x+j*.39,y+.025,z+j*.31,.96+v*.85,1.42+v*.89,1.1,kind==='reed'?0x829452:0x92a064,v*6+j,0,0,true);
     if(kind==='flower')for(let j=0;j<5;j++){
       const dx=Math.sin(j*2.39)*.64,dz=Math.cos(j*2.39)*.52,h=.28+v*.23+j*.023;
       seg('branch',[x+dx,y,z+dz],[x+dx+.045,y+h,z+dz],.033,0x7b8a4d,true);
       add('bush',x+dx+.045,y+h,z+dz,.15,.09,.14,[0xc9a4c4,0xd5c57e,0xd2cec1][i%3],j,0,0,true);
     }
    }
  }
 }
 for(let pool of POOLS)if(inChunk(pool.x,pool.z)){let key=pool.kind==='ice'?'ice':['lava','rift'].includes(pool.kind)?'energy':'lake',color=pool.kind==='lava'?0xff4718:pool.kind==='rift'?0xc06ce6:pool.kind==='acid'?0x9db05a:0xffffff;add(key,pool.x,pool.y-.065,pool.z,pool.r*2,.13,pool.r*2,color)}
 // Roadside markers point toward camps, boss territory, and landmarks without filling streets.
 for(let route of PATHS){if(route.zone!==zr.i||!route.main)continue;for(let j=1;j<route.points.length-1;j+=3){let p=route.points[j],next=route.points[j+1],a=Math.atan2(next.x-p.x,next.z-p.z),x=p.x+Math.cos(a)*(route.width+2.2),z=p.z-Math.sin(a)*(route.width+2.2);if(!inChunk(x,z)||regionDistance(x,z,zr)<45||poolAt(x,z)||valleyAtBank(x,z,2)||valleyOnBridge(x,z,9))continue;let y=heightAt(x,z);add('wood',x,y+1.1,z,.18,2.2,.18,0x8f785d);add('slat',x,y+2.0,z,1.8,.42,.12,0xbca177,a);add('glow',x,y+2.28,z,.28,.20,.28,0xe1af57,0,0,0,true)}}
 if(zr.i===0&&inChunk(HOME.x,HOME.z))buildPioneerTown({home:HOME,heightAt,add,seg,solidBox});
 if(inChunk(zr.x,zr.z)){let x=zr.x,z=zr.z,y=heightAt(x,z);add('concrete',x,y+.08,z,16,.16,16,0xb6b8a4);add('metal',x+5,y+2,z+5,3.5,4,3.5,0x6a9490);add('solid',x+5,y+4.2,z+5,1.6,.4,1.6,0xe7b86c);add('solid',x,y+.22,z,7,.08,7,0x9dc19a);if(zr.i===0){for(let i=0;i<4;i++){let xx=x+(-1.5+i)*9;add('metal',xx,y+1.8,z+12,7,3.6,5,0x7d9890);add('roof',xx,y+4.1,z+12,7.5,1.1,5.5,0x62776e);add('solid',xx,y+1.15,z+9.38,1.3,2.3,.13,0x3e5955);add('solid',xx,y+3.25,z+9.3,3.8,.55,.15,0xd8b674);solidBox(xx,z+12,7,5,y,4.6)}for(let side of [-1,1]){let xx=x+side*23;for(let j=0;j<10;j++){let zz=z-10+j*3.2;add('wood',xx,heightAt(xx,zz)+1.1,zz,.25,2.2,.25,0x8c745a)}add('wood',xx,y+.7,z+4,.18,.15,30,0x9d856a);add('wood',xx,y+1.4,z+4,.18,.15,30,0x9d856a)}}}
 return{cx,cz,g,far,boxes,zr}}

function chunk(cx,cz){let k=cx+','+cz;if(!chunkCache.has(k))chunkCache.set(k,generateChunk(cx,cz));return chunkCache.get(k)}
function paintRoadRibbons(m,xx,zz,step,pts){let x0=xx*CHUNK,z0=zz*CHUNK,n=pts.length-1;const H=(x,z)=>{let a=clamp((x-x0)/step,0,n-.000001),b=clamp((z-z0)/step,0,n-.000001),i=Math.floor(a),j=Math.floor(b),u=a-i,v=b-j,p=pts[j][i][1],q=pts[j+1][i][1],r=pts[j+1][i+1][1],t=pts[j][i+1][1];return u<=v?p+(q-p)*v+(r-q)*u:p+(t-p)*u+(r-t)*v};
const clip=(poly,axis,bound,sign)=>{let out=[];for(let i=0;i<poly.length;i++){let a=poly[i],b=poly[(i+1)%poly.length],da=(a[axis]-bound)*sign,db=(b[axis]-bound)*sign;if(da>=0)out.push(a);if((da>=0)!==(db>=0)){let t=da/(da-db);out.push([lerp(a[0],b[0],t),lerp(a[1],b[1],t)])}}return out};
function strip(s,w,tile,col,offset=.12,centerOffset=0){let l=Math.sqrt(s.l2),dx=s.dx/l,dz=s.dz/l,nx=-dz,nz=dx,rows=Math.max(1,Math.ceil(l/2.6)),cols=Math.max(1,Math.ceil(w*2/2.6));for(let j=0;j<rows;j++){let a=j/rows,b=(j+1)/rows,ax=s.a.x+s.dx*a,az=s.a.z+s.dz*a,bx=s.a.x+s.dx*b,bz=s.a.z+s.dz*b;let c=CHANNELS[s.zone],mx=(ax+bx)*.5,mz=(az+bz)*.5;if(withinPioneerStreets(mx,mz,HOME)||(s.zone===0&&(valleyOnBridge(mx,mz,1.3)||valleyAtBank(mx,mz,.35))))continue;if(c&&Math.abs(mz-c.z)<c.w*.6&&Math.abs(mx-c.x)<c.half+5)continue;for(let k=0;k<cols;k++){let q0=lerp(-w,w,k/cols)+centerOffset,q1=lerp(-w,w,(k+1)/cols)+centerOffset,poly=[[ax+nx*q0,az+nz*q0],[bx+nx*q0,bz+nz*q0],[bx+nx*q1,bz+nz*q1],[ax+nx*q1,az+nz*q1]];poly=clip(poly,0,x0,1);if(!poly.length)continue;poly=clip(poly,0,x0+CHUNK,-1);if(!poly.length)continue;poly=clip(poly,1,z0,1);if(!poly.length)continue;poly=clip(poly,1,z0+CHUNK,-1);if(poly.length<3)continue;let pp=poly.map(([x,z])=>[x,H(x,z)+offset,z]);for(let a=1;a<pp.length-1;a++)m.tri(pp[0],pp[a+1],pp[a],tile,[[0,0],[1,1],[0,1]],col,[0,1,0]);}}}
for(let s of ROAD_BINS.get(xx+','+zz)||[]){let zi=s.zone,urban=zi===2||zi===3;if(Math.max(s.a.x,s.b.x)+s.w+3<x0||Math.min(s.a.x,s.b.x)-s.w-3>x0+CHUNK||Math.max(s.a.z,s.b.z)+s.w+3<z0||Math.min(s.a.z,s.b.z)-s.w-3>z0+CHUNK)continue;if(urban&&s.main)strip(s,s.w+1.5,2,[.81,.82,.77],.10);let tile=urban?1:zi===5?11:zi>=6?10:8,col=urban?[.95,.97,.96]:zi===5?[.72,.82,.87]:zi>=6?[.76,.58,.53]:[.87,.78,.63];if(zi===0){
    strip(s,s.w+Math.min(.36,s.w*.12),8,[.72,.67,.50],.11);
    strip(s,s.w*.95,8,s.main?[.94,.82,.65]:[.84,.75,.58],.15);
    if(s.main&&step<=8){const q=s.w*.39;for(let sign of [-1,1])strip(s,.23,8,[.70,.58,.43],.183,sign*q);}
  }else strip(s,s.w,tile,col,.17);}
}

function paintValleyWater(m,cx,cz){
 const z0=cz*CHUNK,z1=z0+CHUNK;
 if(z1<VALLEY_WATER_START||z0>VALLEY_WATER_END||cx<1||cx>3)return;
 // Sample the shared bank spline once per row. Water has the existing
 // animated shader; the riverbed uses separate solid terrain below it.
 for(let z=Math.max(z0,VALLEY_WATER_START);z<Math.min(z1,VALLEY_WATER_END);){
  const nz=Math.min(z+VALLEY_WATER_STEP,z1,VALLEY_WATER_END),a=valleyWaterRow(z),b=valleyWaterRow(nz);
  if(a&&b&&Math.floor((a.x+b.x)*.5/CHUNK)===cx){
   const aw=Math.max(.018,a.halfW),bw=Math.max(.018,b.halfW);
   m.quad([a.x-aw,a.y,a.z],[b.x-bw,b.y,b.z],[b.x+bw,b.y,b.z],[a.x+aw,a.y,a.z],9);
  }
  z=nz;
 }
}
function buildTerrain(cx,cz,radius,water){let m=new MeshData();const lod=(x,z)=>{let d=Math.max(Math.abs(x-cx),Math.abs(z-cz));return d<=1?(cfg.quality===0?8:4):d<=3?8:d<=5?16:32;};for(let zz=cz-radius;zz<=cz+radius;zz++)for(let xx=cx-radius;xx<=cx+radius;xx++){let x0=xx*CHUNK,z0=zz*CHUNK;if(x0>=W||x0<0||z0>=H||z0<0)continue;let step=lod(xx,zz),pts=[];const h=(x,z)=>heightAt(clamp(x,0,W-.001),clamp(z,0,H-.001));const sample=(x,z)=>{let n=x===0?lod(xx-1,zz):x===CHUNK?lod(xx+1,zz):step,axis=0;if(n<=step){n=z===0?lod(xx,zz-1):z===CHUNK?lod(xx,zz+1):step;axis=1}if(n<=step)return h(x0+x,z0+z);let v=axis?x:z,lo=Math.floor(v/n)*n,hi=Math.min(CHUNK,lo+n),t=(v-lo)/(hi-lo||1);return axis?lerp(h(x0+lo,z0+z),h(x0+hi,z0+z),t):lerp(h(x0+x,z0+lo),h(x0+x,z0+hi),t)};for(let z=0;z<=CHUNK;z+=step){let row=[];for(let x=0;x<=CHUNK;x+=step)row.push([x0+x,sample(x,z),z0+z]);pts.push(row)}for(let j=0;j<pts.length-1;j++)for(let i=0;i<pts[j].length-1;i++){let p=pts[j][i],q=pts[j+1][i],r=pts[j+1][i+1],v=pts[j][i+1],ny=1/Math.sqrt(1+((v[1]-p[1])/step)**2+((q[1]-p[1])/step)**2);let surf=surfaceAt(p[0]+step/2,p[2]+step/2,(p[1]+q[1]+r[1]+v[1])/4,ny,false);let f=.94+hash(xx*17+i,zz*17+j,9)*.11;m.quad(p,q,r,v,surf.tile,surf.col.map(c=>c*f));}paintRoadRibbons(m,xx,zz,step,pts);paintValleyWater(water??m,xx,zz);}return m.finish()}
const residentLife=createResidentLife(HOME,pioneerResidents,heightAt,
 (x,z,y,r)=>collision(x,z,y,r));
let residentPartner=null,residentFocus=null;
const residentHint=$('residentTalkHint'),residentDialog=$('residentDialogue');
function residentBlocked(a,b){
 const count=Math.ceil(Math.hypot(a[0]-b[0],a[2]-b[2])/.3);
 for(let i=1;i<count;i++){
  const t=i/count,x=lerp(a[0],b[0],t),y=lerp(a[1],b[1],t),z=lerp(a[2],b[2],t);
  if(obstacles.some(q=>Math.abs(x-q.x)<q.w/2&&Math.abs(z-q.z)<q.l/2&&y>q.y&&y<q.y+q.h))return true;
 }
 return false;
}
function residentTarget(){
 return state==='play'&&workspaceActive&&!waitingForMouse()&&mount<0&&deadTimer<=0&&recall<=0&&P.ground&&!aim&&dist(P,HOME)<110
   ?residentLife.target(eye(),direction(),residentBlocked):null;
}
function closeResidentTalk(){
 if(!residentPartner)return false;
 residentPartner=null;residentDialog.hidden=true;clearInput();return true;
}
function openResidentTalk(){
 const a=residentTarget();
 if(!a||!renderer.isResidentReady?.(a.id))return false;
 clearInput();P.vx=P.vz=P.speed=0;
 residentPartner=a;residentFocus=null;residentHint.hidden=true;
 $('residentName').textContent=a.profile.name+'　/　'+a.profile.role;
 $('residentLine').textContent=residentLife.speak(a);
 $('residentDismiss').textContent=usesMouse()?'F または Esc で閉じる':'';
 residentDialog.hidden=false;
 return true;
}
function refreshResidentTalk(){
 residentFocus=residentPartner?null:residentTarget();
 if(residentFocus&&!renderer.isResidentReady?.(residentFocus.id))residentFocus=null;
 residentHint.hidden=!residentFocus;
 if(residentFocus){
  const tap=!usesMouse();
  const label=(tap?'話す：':'F　話す：')+residentFocus.profile.name;
  if(residentHint.textContent!==label)residentHint.textContent=label;
  residentHint.dataset.touch=tap;
 }
}
residentHint.onclick=()=>{if(!usesMouse())openResidentTalk()};
$('residentClose').onclick=()=>closeResidentTalk();

const grasslandFindHint=$('grasslandFindHint');
function grasslandClearSight(from,to){
 const delta=to.map((v,i)=>v-from[i]),d=Math.hypot(...delta);
 if(d<.1)return true;
 const dir=delta.map(v=>v/d);
 for(const b of obstacles){
  if(Math.abs(b.x-to[0])>d+b.w/2||Math.abs(b.z-to[2])>d+b.l/2)continue;
  if(rayBox(from,dir,b)<d-.15)return false;
 }
 for(let t=.5;t<d;t+=.75)if(from[1]+dir[1]*t<heightAt(from[0]+dir[0]*t,from[2]+dir[2]*t)-.12)return false;
 return true;
}
function grasslandFindTarget(){
 if(state!=='play'||!workspaceActive||waitingForMouse()||residentPartner||mount>=0||deadTimer>0||recall>0||!P.ground||aim)return null;
 const spot=nearbyGrasslandFind(grasslandFinds,P);
 if(!spot)return null;
 const y=heightAt(spot.x,spot.z);
 return Math.abs(P.y-y)<2.5&&grasslandClearSight(eye(),[spot.x,y+.55,spot.z])?spot:null;
}
function refreshGrasslandFind(){
 const spot=grasslandFindTarget();
 grasslandFindHint.hidden=!spot||grasslandFindWasMade(S.grasslandFinds,spot.id);
 if(grasslandFindHint.hidden)return;
 const touch=!usesMouse(), label=(touch?'':'F　')+spot.action+'：'+spot.object;
 if(grasslandFindHint.textContent!==label)grasslandFindHint.textContent=label;
 grasslandFindHint.dataset.touch=touch;
}
function openGrasslandFind(){
 const spot=grasslandFindTarget();
 if(!spot)return false;
 const result=markGrasslandFind(S.grasslandFinds,spot);
 if(!result)return false;
 if(result.reward)addMat(result.reward.id,result.reward.count);
 S.grasslandFinds=result.records;
 save();
 notice(result.reward
  ? '遺跡の木箱から '+matName(result.reward.id)+' ×'+result.reward.count+' を回収'
  : '見張り台の観察記録を地図に追加',true);
 refreshGrasslandFind();
 return true;
}
grasslandFindHint.onclick=()=>{if(!usesMouse())openGrasslandFind()};

function drawGrasslandFindProps(g){
 for(const spot of grasslandFinds){
  if(dist(P,spot)>60)continue;
  const {x,z}=spot,y=heightAt(x,z),done=grasslandFindWasMade(S.grasslandFinds,spot.id);
  if(spot.id==='ruinCache'){
   put(g,'wood',x,y+.22,z,.72,.44,.58,0x705437);
   put(g,'metal',x,y+.30,z-.3,.12,.14,.055,0x94958a);
   put(g,'wood',x,y+(done?.68:.46),z+(done?.23:0),.75,.075,.60,0x9b754c,0,done?-.78:0);
  }else{
   put(g,'wood',x,y+.43,z,.12,.86,.12,0x826747);
   put(g,'slat',x,y+.88,z,.77,.34,.12,0xbd9b64,.40);
  }
 }
}
function drawGrasslandFindHints(c,cam,m,w,h,scale){
 if(state!=='play'||deadTimer>0||aim||waitingForMouse())return;
 for(const spot of grasslandFinds){
  const d=dist(P,spot);
  if(d>GRASSLAND_FIND_NOTICE_RANGE||d<1.25)continue;
  const done=grasslandFindWasMade(S.grasslandFinds,spot.id);
  if(!done&&!grasslandFindHint.hidden)continue;
  const at=[spot.x,heightAt(spot.x,spot.z)+(spot.id==='ruinCache'?1.3:1.75),spot.z];
  const pt=project(at,m,w,h,.88);
  if(!pt||!grasslandClearSight(cam.eye,at))continue;
  c.save();
  c.textAlign='center';
  c.font='bold '+13*scale+'px Meiryo,sans-serif';
  c.fillStyle=done?'#d6dfca':'#ffe1a3';
  c.strokeStyle='#192820';c.lineWidth=3*scale;c.lineJoin='round';
  const label=(done?'✓ ':'◆ ')+spot.name+(done?' ・ '+spot.done:'');
  c.strokeText(label,pt[0],pt[1]);c.fillText(label,pt[0],pt[1]);
  c.restore();
 }
}
function grasslandFindsMapNote(){
 return '<aside class="notice grassland-map-find"><strong>草原の寄り道</strong>◇の場所では、近づくと調べられます。'+grasslandFinds.map(spot=>{
  const done=grasslandFindWasMade(S.grasslandFinds,spot.id);
  return '<p>'+spot.name+'：'+(done?spot.done:'未調査')+(done&&spot.observation?'　'+spot.observation:'')+'</p>';
 }).join('')+'</aside>';
}
function paintGrasslandFindsOnMap(c,tx,tz){
 for(const spot of grasslandFinds){
  const x=tx(spot.x),y=tz(spot.z);
  c.fillStyle='#182623';c.strokeStyle=grasslandFindWasMade(S.grasslandFinds,spot.id)?'#b9d9b0':'#ffe1a3';
  c.lineWidth=1.8;c.beginPath();c.moveTo(x,y-6);c.lineTo(x+6,y);c.lineTo(x,y+6);c.lineTo(x-6,y);c.closePath();c.fill();c.stroke();
 }
}

function updateWorld(force=false){let cx=Math.floor(P.x/CHUNK),cz=Math.floor(P.z/CHUNK);if(!force&&!worldDirty&&cx===lastCX&&cz===lastCZ&&cfg.quality===lastQuality)return;lastCX=cx;lastCZ=cz;lastQuality=cfg.quality;worldDirty=false;let radius=[3,4,5][cfg.quality],terrainRadius=[5,6,7][cfg.quality],g={};activeChunks=[];obstacles=[];for(let zz=cz-radius;zz<=cz+radius;zz++)for(let xx=cx-radius;xx<=cx+radius;xx++){if(xx<0||zz<0||xx*CHUNK>=W||zz*CHUNK>=H)continue;let ch=chunk(xx,zz),near=Math.max(Math.abs(xx-cx),Math.abs(zz-cz))<=2;activeChunks.push(ch);obstacles.push(...ch.boxes);for(let [k,a] of Object.entries(near?ch.g:ch.far))(g[k]??=[]).push(...a)}renderer.setStatic(g);const water=renderer.setValleyWater?new MeshData():undefined;renderer.setTerrain(buildTerrain(cx,cz,terrainRadius,water));if(water)renderer.setValleyWater(water.finish());for(let [k,ch] of chunkCache)if(Math.max(Math.abs(ch.cx-cx),Math.abs(ch.cz-cz))>radius+2)chunkCache.delete(k)}
function collision(x,z,y,rad=.32){for(let b of obstacles){if(Math.abs(x-b.x)>=b.w/2+rad||Math.abs(z-b.z)>=b.l/2+rad)continue;let top=b.y+b.h;if(b.deck&&Math.abs(y-top)<=.56)continue;if(y<top-.15&&y+1.6>b.y)return true;}return false}
function onDeck(x,z,y){return obstacles.some(b=>b.deck&&Math.abs(x-b.x)<=b.w/2+.1&&Math.abs(z-b.z)<=b.l/2+.1&&Math.abs(y-b.y-b.h)<.7)}
function floorAt(x,z,previous=Infinity){let y=heightAt(x,z);for(let b of obstacles)if(Math.abs(x-b.x)<b.w/2+.1&&Math.abs(z-b.z)<b.l/2+.1&&b.y+b.h<=previous+(b.deck?.55:.22))y=Math.max(y,b.y+b.h);return y}
// Procedural multi-part creatures. All hitboxes are derived from the same model proportions.
const typeList=[['beetle','ant'],['spider','wasp'],['ant','lizard'],['spider','kaiju'],['scorpion','lizard'],['kaiju','dragon'],['beetle','lizard'],['ant','spider'],['kaiju','dragon'],['wasp','kaiju']];
const partLabels={shell:'甲殻 / 胴体',head:'頭部 / 角',left:'左脚',right:'右脚',wingL:'左翼',wingR:'右翼',tail:'尾部',core:'露出した弱点'};
function modelParts(type){let insect=['ant','beetle','spider','scorpion','wasp'].includes(type),a=insect?[{id:'shell',x:0,y:.31,z:-.10,sx:.46,sy:.38,sz:.54},{id:'head',x:0,y:.28,z:.26,sx:.29,sy:.26,sz:.27},{id:'left',x:-.32,y:.17,z:0,sx:.36,sy:.27,sz:.63},{id:'right',x:.32,y:.17,z:0,sx:.36,sy:.27,sz:.63}]:[{id:'shell',x:0,y:.42,z:-.06,sx:.46,sy:.52,sz:.59},{id:'head',x:0,y:.70,z:.27,sx:.34,sy:.30,sz:.35},{id:'left',x:-.22,y:.20,z:-.06,sx:.23,sy:.38,sz:.43},{id:'right',x:.22,y:.20,z:-.06,sx:.23,sy:.38,sz:.43}];if(['dragon','wasp'].includes(type)){a.push({id:'wingL',x:-.44,y:.58,z:-.11,sx:.57,sy:.16,sz:.55},{id:'wingR',x:.44,y:.58,z:-.11,sx:.57,sy:.16,sz:.55})}if(['scorpion','lizard','dragon','kaiju'].includes(type))a.push({id:'tail',x:0,y:type==='scorpion'?.48:.25,z:-.54,sx:.17,sy:.23,sz:.48});return a}
function makeEnemy(zr,boss=false,index=0,x=0,z=0){let rank=boss?S.clears[zr.i]:Math.floor(S.clears[zr.i]/3),lv=boss?zr.max===9999?1000+rank*65:zr.max+rank*Math.max(4,Math.ceil(zr.max*.08)):zr.min+Math.floor(rank*Math.max(2,zr.min*.04))+Math.round(rand(0,Math.max(1,(zr.max===9999?1100:zr.max)-zr.min)*.25));let size=boss?zr.bossSize:Math.min(75,(.92+Math.pow(zr.min,.55)*.16)*(index?1.5:1));if(zr.i===0&&!boss)size=index?1.45:1.15;let mh=Math.round((17+Math.pow(lv,1.58)*4.4)*(boss?7.5:1)*(index&&!boss?1.25:1));if(zr.i===0&&!boss)mh=28+lv*4+(index?10:0);let e={id:Math.random(),zone:zr.i,boss,index,rank,lv,name:zr.names[boss?2:index]+(rank?` +${rank}`:''),type:boss?zr.bossType:typeList[zr.i][index],size,max:mh,hp:mh,x,z,y:heightAt(x,z),yaw:Math.PI,phase:rand(0,TAU),stage:0,speed:0,attack:rand(.2,1.6),wind:0,attackKind:'',aggro:false,parts:{},spec:null,dead:false,started:0,homeX:x,homeZ:z,flash:0,flight:0};e.spec=modelParts(e.type);for(let p of e.spec)e.parts[p.id]={max:Math.round(mh*(p.id==='shell'?.36:.22)),hp:Math.round(mh*(p.id==='shell'?.36:.22)),broken:false};return e}
function partCenter(e,p){let c=Math.cos(e.yaw),s=Math.sin(e.yaw),r=e.size;return[e.x+(p.x*c+p.z*s)*r,e.y+p.y*r+e.flight,e.z+(-p.x*s+p.z*c)*r]}
function spawnNormal(zr,x,z,index){if(dist({x,z},HOME)<20||waterAt(x,z))return;let y=heightAt(x,z);if(Math.abs(heightAt(x+1.5,z)-y)>2.1||Math.abs(heightAt(x,z+1.5)-y)>2.1||collision(x,z,y,.6))return;enemies.push(makeEnemy(zr,false,index,x,z))}
function ensureBosses(){let region=zoneAt(P.x,P.z).i;for(let [i,e] of activeBoss){if(i!==region&&!e.dead){e.inactive=true;e.aggro=false;e.wind=0;if(isGrasslandColossus(e)){e.attackKind='';e.recoveryUntil=0}e.x=e.homeX;e.z=e.homeZ;enemies=enemies.filter(v=>v!==e)}}let zr=Z[region],d=Math.hypot(P.x-zr.x,P.z-bossZ(zr)),cur=activeBoss.get(region);if(d>Math.max(320,zr.bossSize*.7+220))return;if(cur&&!cur.dead){if(cur.inactive){cur.inactive=false;enemies.push(cur)}return}if(!cur||sim>cur.respawn){let e=makeEnemy(zr,true,0,zr.x,bossZ(zr));activeBoss.set(region,e);enemies.push(e)}}
function seedStart(){for(let i=0;i<7;i++){let x=HOME.x+Math.sin(i*2.4)*((i+1)*3+12),z=HOME.z-23-i*5;spawnNormal(Z[0],x,z,i%2)}ensureBosses()}
function spawnUpdate(dt){spawnT-=dt;if(spawnT>0)return;spawnT=.85;ensureBosses();enemies=enemies.filter(e=>e.boss?!e.dead:!e.dead&&dist(e,P)<430);let zr=zoneAt(P.x,P.z),near=enemies.filter(e=>!e.boss&&!e.dead&&dist(e,P)<130).length,target=zr.i===0?16:20;if(near<target){for(let i=0;i<Math.min(4,target-near);i++){let a=rand(0,TAU),r=rand(24,72)+P.speed*.8,x=clamp(P.x+Math.cos(a)*r,4,W-4),z=clamp(P.z+Math.sin(a)*r,4,H-4);if(inTown(x,z,12))continue;spawnNormal(zoneAt(x,z),x,z,Math.random()<.45?1:0)}}}
function limb(g,key,a,b,width,depth,color){let delta=b.map((v,i)=>v-a[i]),l=Math.hypot(...delta);if(l<.0001)return;let y=delta.map(v=>v/l),x=norm(cross(y,[0,0,1]));if(Math.hypot(...x)<.2)x=[1,0,0];let z=cross(x,y);g[key]??=[];g[key].push({key,m:[x[0]*width,x[1]*width,x[2]*width,0,y[0]*l,y[1]*l,y[2]*l,0,z[0]*depth,z[1]*depth,z[2]*depth,0,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,1],c:rgb(color)})}
function enemyModel(g,e,dead=false){
let r=e.size,t=e.type,zr=Z[e.zone],phase=e.phase,theta=e.yaw,cc=Math.cos(theta),ss=Math.sin(theta),yoff=dead?-r*.13:e.flight||0;
let baseCol=dead?0x6f6c66:e.flash>0?0xe5c697:zr.accent;
let light=rgb(baseCol).map(c=>Math.min(1,c*1.35+.08)), mid=rgb(baseCol).map(c=>Math.min(1,c*.92+.03)), dark=rgb(baseCol).map(c=>c*.46), pale=rgb(baseCol).map(c=>Math.min(1,c*1.62+.18));
let hot = t==='dragon'?0xffa560:t==='scorpion'?0xf1c36f:t==='kaiju'?0xe3a76a:0xd7be88;
let insect=['beetle','ant','spider','wasp','scorpion'].includes(t), bossScale=e.boss?1.18:1;
const pos=(x,y,z)=>[e.x+(x*cc+z*ss)*r,e.y+y*r+yoff,e.z+(-x*ss+z*cc)*r];
const part=(key,x,y,z,w,h,d,col,ry=theta,rx=0,rz=0)=>put(g,key,...pos(x,y,z),w*r,h*r,d*r,col,ry,rx,rz);
const seg=(a,b,w,col,key='oval')=>limb(g,key,pos(...a),pos(...b),w*r,w*r,col);
const ok=k=>!e.parts[k]?.broken;
const orb=(x,y,z,s,col)=>part('oval',x,y,z,s,s,s,col);
const spike=(a,b,w,col)=>seg(a,b,w,col,'spike');
 const plate=(x,y,z,w,h,d,col)=>part('armor',x,y,z,w,h,d,col);
let body=e.spec[0],head=e.spec[1],grassland=isGrasslandColossus(e),openBack=grassland&&!ok('shell');
let bodyCol = ok('shell')?baseCol:0x8f5138;
let shellHi = ok('shell')?light:[0.88,0.54,0.34], shellLo = ok('shell')?dark:[0.45,0.21,0.14];

// main torso and layered shell
if(openBack){
  part('oval',GRASSLAND_BODY.x,GRASSLAND_BODY.y,GRASSLAND_BODY.z,...GRASSLAND_BODY_RADII.map(v=>v*2),shellLo);
  part('oval',GRASSLAND_CORE.x,GRASSLAND_CORE.y,GRASSLAND_CORE.z,...GRASSLAND_CORE_RADII.map(v=>v*2),0xf2a048);
}else{
  part('oval',body.x,body.y,body.z,body.sx*1.02,body.sy,body.sz*1.02,bodyCol);
  part('oval',body.x,body.y-.03,body.z-.02,body.sx*.92,body.sy*.78,body.sz*.92,shellLo);
}
let shellBands=insect?5:6;
for(let j=0;j<(openBack?0:shellBands);j++){
  let q=j/(shellBands-1), zz=(q-.5)*body.sz*1.2, scale=1-Math.abs(q-.5)*.13;
  plate(0,body.y+body.sy*.34,body.z+zz,body.sx*.95*scale,body.sy*.30,body.sz*.15,shellHi);
  if((t==='dragon'||t==='kaiju')&&j>0&&j<shellBands-1)spike([0,body.y+body.sy*.48,body.z+zz-.02],[0,body.y+body.sy*.8+(j%2)*.05,body.z+zz-.03],.07,shellHi);
}
if(!ok('shell')&&!openBack){
  plate(0,body.y+.14,body.z-.1,.28,.12,.28,0xf2b061);
  orb(0,body.y+.03,body.z+.08,.18,0xcf7a40);
  orb(0,body.y-.02,body.z-.18,.16,0xa95a37);
}

// head / jaws / eyes
part('oval',head.x,head.y,head.z,head.sx,head.sy,head.sz,ok('head')?shellLo:0x8e7868);
part('oval',head.x,head.y-.04,head.z+.08,head.sx*.75,head.sy*.55,head.sz*.45,ok('head')?dark:0x775f52);
for(let s of [-1,1]){
  orb(s*head.sx*.34,head.y+head.sy*.18,head.z+head.sz*.38,.07,e.stage>1?0xffaf54:0xe8c87b);
  orb(s*head.sx*.28,head.y+head.sy*.16,head.z+head.sz*.4,.04,0x130f0e);
  if(ok('head')){
    spike([s*.08,head.y-.03,head.z+.1],[s*.13,head.y-.08,head.z+.31],.05,pale);
    if(!insect)spike([s*.09,head.y+.07,head.z+.04],[s*.14,head.y+.31,head.z-.02],.07,shellHi);
  }
}
if((t==='beetle'||t==='kaiju')&&(!grassland||ok('head')))spike([0,head.y+.04,head.z+.18],[0,head.y+.34*bossScale,head.z+.68],.09,shellHi);
if(t==='dragon'){
  for(let s of [-1,1]){ spike([s*.09,head.y+.08,head.z+.03],[s*.22,head.y+.38,head.z-.1],.09,shellHi); spike([s*.14,head.y+.05,head.z+.1],[s*.36,head.y+.12,head.z+.2],.06,pale); }
  spike([0,head.y+.12,head.z+.1],[0,head.y+.45,head.z+.18],.08,pale);
}
if(t==='scorpion')for(let s of [-1,1])seg([s*.12,head.y-.02,head.z+.12],[s*.28,head.y-.08,head.z+.35],.08,hot);

// creature-specific silhouettes
if(insect){
  if(t==='ant'){
    orb(0,.28,-.4,.23,bodyCol); orb(0,.28,.1,.14,shellLo);
    for(let s of [-1,1]){ spike([s*.06,.37,.32],[s*.18,.48,.54],.022,pale); spike([s*.03,.34,.28],[s*.12,.43,.58],.015,pale); }
  }
  if(t==='beetle'){
    plate(0,.46,-.03,.12,.05,.5,dark); // wing case split
    part('solid',0,.52,-.08,.012,.01,.43,dark);
    for(let s of [-1,1]) plate(s*.18,.38,-.06,.18,.09,.22,shellHi);
  }
  if(t==='spider'){
    orb(0,.29,-.33,.18,mid);
    for(let j=0;j<4;j++){let z=-.22+j*.14; spike([0,.5,z],[0,.64+(j%2)*.05,z-.03],.05,pale);}    
  }
  if(t==='wasp'){
    for(let j=0;j<5;j++){ let z=.02-j*.12; plate(0,.27,z,.18,.11,.10,j%2?hot:shellHi); }
    spike([0,.25,-.48],[0,.22,-.78],.06,hot);
  }
  if(t==='scorpion' && ok('tail')){
    let a=[0,.34,-.34];
    for(let j=1;j<=6;j++){
      let b=[0,.34+Math.sin(j*.35)*.48,-.34-j*.11];
      seg(a,b,.15-j*.014,bodyCol); orb(...b,.08, j>4 ? hot : mid); a=b;
    }
    spike(a,[0,.88,-1.02],.11,hot);
    for(let s of [-1,1]){ seg([s*.11,.25,.26],[s*.31,.23,.48],.12,bodyCol); orb(s*.33,.22,.53,.11,shellHi); spike([s*.33,.22,.57],[s*.28,.22,.75],.07,hot); }
  }
  let legs=t==='spider'||t==='scorpion'?4:3;
  for(let s of [-1,1]){
    if(!ok(s<0?'left':'right'))continue;
    for(let j=0;j<legs;j++){
      let z=-.24+j*(.48/(legs-1)),swing=Math.sin(phase+j*2.1+s*1.4)*.055*clamp(e.speed/(r*.8+.5),0,1),bend=.18+Math.abs(swing);
      let a=[s*.15,.28,z],b=[s*(t==='spider'?.37:.31),bend+.11,z-.035+swing],c=[s*(t==='spider'?.55:.43),.028,z+.09+swing],d=[c[0]+s*.05,.015,c[2]+.07];
      seg(a,b,.07,dark); orb(...b,.055,bodyCol); seg(b,c,.053,light); orb(...c,.04,shellHi); seg(c,d,.035,dark); spike(d,[d[0]+s*.02,.0,d[2]+.06],.022,pale);
    }
  }
}else{
  let four=t==='lizard';
  // shoulders / back ridges
  for(let j=0;j<6;j++){ let z=-.34+j*.11; spike([0,.58,z],[0,.75+(j%3)*.03,z-.02],.12,j%2?pale:shellHi); }
  // legs
  for(let s of [-1,1]){
    if(!ok(s<0?'left':'right'))continue;
    for(let j=0;j<(four?2:1);j++){
      let z=four?-.23+j*.46:-.13,wave=Math.sin(phase+s*1.57+j*2)*.10*clamp(e.speed/(r*.4+.3),0,1);
      let a=[s*.16,.38,z],b=[s*.25,.19,z+wave],c=[s*.31,.045,z+.06+wave],d=[s*.36,.03,z+.17+wave];
      seg(a,b,.15,bodyCol); orb(...b,.07,mid); seg(b,c,.11,dark); orb(...c,.06,shellHi); seg(c,d,.045,dark); for(let n=-1;n<=1;n++)spike([d[0]+n*.03,.028,d[2]+.02],[d[0]+n*.05,.02,d[2]+.14],.022,0xd8c59d);
    }
  }
  // arms/front limbs for kaiju and dragon
  if(!four){
    for(let s of [-1,1]){
      let a=[s*.2,.57,.02],b=[s*.34,.46,.18],c=[s*.40,.37,.34],d=[s*.46,.31,.44];
      seg(a,b,.115,bodyCol); orb(...b,.06,mid); seg(b,c,.085,dark); seg(c,d,.055,mid);
      for(let j=0;j<3;j++)spike([d[0]+(j-1)*.025,.31,.44],[d[0]+(j-1)*.05,.29,.56],.032,pale);
    }
  }
  // tail
  if(ok('tail')){
    let a=[0,.34,-.29];
    for(let j=1;j<=6;j++){
      let b=[Math.sin(phase*.5+j*.4)*j*.015,.32-j*.03,-.29-j*.12];
      seg(a,b,.22-j*.03,bodyCol); if(j<6)orb(...b,.05,mid); a=b;
    }
    spike(a,[0,.14,-1.12],.07,hot);
  }
  if(t==='kaiju'){
    plate(0,.44,.02,.36,.18,.22,shellHi);
    plate(0,.33,.18,.22,.14,.16,mid);
    if(e.boss||e.stage>1){ orb(0,.32,.08,.10,0xf2a36b); spike([0,.42,.08],[0,.58,.18],.06,0xffcf7b); }
  }
}

// wings
if(t==='dragon'||t==='wasp'){
  for(let s of [-1,1]) if(ok(s<0?'wingL':'wingR')){
    let fl=Math.sin(phase*(t==='wasp'?2.2:1.3))*.11, root=[s*.14,.56,-.08], midp=[s*.42,.66+fl,-.04], tip=[s*.82,.63+fl*2,-.22], low=[s*.2,.48,-.38];
    seg(root,midp,.09,dark); seg(midp,tip,.06,dark); seg(root,low,.055,dark);
    for(let j=0;j<4;j++){
      let q=j/3;
      seg([s*(.18+q*.50),.57+fl*q,-.09-q*.03],[s*(.20+q*.38),.48+fl*q,-.37-q*.03],.085-j*.012, j===0?shellHi:pale,'oval');
    }
    if(t==='dragon'){ spike([s*.3,.64+fl*.6,-.12],[s*.62,.84+fl*1.2,-.18],.04,pale); }
  }
}

// boss adornments / weak core
if(e.boss){
  let pulse=.95+.12*Math.sin(sim*2+e.id);
  orb(0,body.y+.08,body.z+.02,.08*pulse,0xffd07a);
  orb(0,body.y+.08,body.z+.02,.045*pulse,0xfff4cb);
  for(let s of [-1,1]) spike([s*.16,body.y+.24,body.z-.06],[s*.34,body.y+.46,body.z-.16],.08,pale);
}

if(!dead){ let y=heightAt(e.x,e.z); put(g,'shadow',e.x,y+.075,e.z,r*1.15,1,r*1.15,0xffffff); }
}
function rayEll(o,d,c,r){let q=o.map((v,i)=>(v-c[i])/r[i]),v=d.map((a,i)=>a/r[i]),A=v.reduce((n,x)=>n+x*x,0),B=q.reduce((n,x,i)=>n+x*v[i],0),C=q.reduce((n,x)=>n+x*x,0)-1,disc=B*B-A*C;if(disc<0)return Infinity;let a=(-B-Math.sqrt(disc))/A,b=(-B+Math.sqrt(disc))/A;return a>.04?a:b>.04?b:Infinity}
function rayBox(o,d,b){let min=[b.x-b.w/2,b.y,b.z-b.l/2],max=[b.x+b.w/2,b.y+b.h,b.z+b.l/2],lo=.03,hi=Infinity;for(let i=0;i<3;i++){if(Math.abs(d[i])<1e-8){if(o[i]<min[i]||o[i]>max[i])return Infinity;continue}let a=(min[i]-o[i])/d[i],c=(max[i]-o[i])/d[i];lo=Math.max(lo,Math.min(a,c));hi=Math.min(hi,Math.max(a,c));if(lo>hi)return Infinity}return lo}
function rayHit(o,d,range,checkWorld=true){let best={t:range,e:null,p:null};if(checkWorld){for(let b of obstacles){if(Math.hypot(b.x-o[0],b.z-o[2])>range+50)continue;let t=rayBox(o,d,b);if(t<best.t)best={t,e:null,p:null}}if(d[1]<.65){for(let t=2;t<best.t;t+=Math.max(2,Math.min(12,t*.023))){let x=o[0]+d[0]*t,z=o[2]+d[2]*t;if(o[1]+d[1]*t<heightAt(clamp(x,0,W-.01),clamp(z,0,H-.01))){best={t,e:null,p:null};break}}}}
for(let e of enemies){if(e.dead||dist(P,e)>range+e.size)continue;let grassland=isGrasslandColossus(e);for(let p of e.spec){if(e.parts[p.id].broken&&(grassland?p.id!=='head':p.id!=='shell'&&p.id!=='head'))continue;let c=partCenter(e,p),rr=[p.sx,p.sy,p.sz].map(v=>Math.max(.09,v*e.size*.53));let t=rayEll(o,d,c,rr);if(t<best.t)best={t,e,p:p.id}}if(e.parts.shell.broken){if(grassland){let t=rayEll(o,d,partCenter(e,GRASSLAND_BODY),GRASSLAND_BODY_RADII.map(v=>v*e.size));if(t<best.t)best={t,e,p:'shell'}}let c=partCenter(e,grassland?GRASSLAND_CORE:{x:0,y:e.spec[0].y+.10,z:-.1});let t=rayEll(o,d,c,(grassland?GRASSLAND_CORE_RADII:[.14,.105,.18]).map(v=>v*e.size));if(t<best.t)best={t,e,p:'core'}}}best.at=o.map((v,i)=>v+d[i]*best.t);return best}
function loot(e){let zr=Z[e.zone],extra=(Math.random()<luckChance()?1:0)+effect('loot'),n=(e.boss?6:1)+extra;addMat('z'+e.zone,n);addMat('shell',(e.boss?6:1)+extra);addMat('fang',e.boss?4:Math.random()<.75?1:0);addMat('bone',e.boss?7:e.zone>0||Math.random()<.45?1:0);if(['dragon','wasp'].includes(e.type))addMat('wing',e.boss?9:2);if(e.boss){addMat('core',1+Math.floor(e.rank/3));addMat('heart',2+e.zone);addMat('plate',Math.max(1,e.zone));}S.species[e.zone+'-'+(e.boss?'boss':e.index)]=(S.species[e.zone+'-'+(e.boss?'boss':e.index)]||0)+1;S.kills[e.zone]++;if(!e.boss)S.quests[e.zone]++;else {S.clears[e.zone]++;let time=Math.max(.1,sim-(e.started||sim));if(!S.best[e.zone]||time<S.best[e.zone])S.best[e.zone]=time;notice(`巨獣討伐！ ${e.name}　巨獣核 +${1+Math.floor(e.rank/3)}`,true);sound.bossKill()}let xp=Math.round((16+e.lv*7.5)*(e.boss?12:1));notice(`${e.name} 討伐　+${xp} XP / ${zr.mat} ×${n}`);gainXP(xp);save()}
function burst(at,col,n=8,s=1){for(let i=0;i<n&&particles.length<240;i++)particles.push({x:at[0],y:at[1],z:at[2],vx:rand(-3,3)*s,vy:rand(0,5)*s,vz:rand(-3,3)*s,life:rand(.25,.7),s:rand(.025,.08)*Math.min(5,s),col})}
function hurtEnemy(e,p,dmg,at){if(e.dead)return;if(!e.started)e.started=sim||.001;e.aggro=true;e.flash=.10;e.hitTime=sim;if(p==='head')dmg*=1.45;if(p==='core')dmg*=2.5;let bodyDmg=isGrasslandColossus(e)?grasslandHitDamage(e,sim,p,dmg):dmg;let part=e.parts[p];if(e.boss&&part&&!part.broken){let partDmg=dmg*(1+effect('breaker'));part.hp=Math.max(0,part.hp-partDmg);if(part.hp<=0){part.broken=true;let mat=p==='shell'?'plate':p==='head'?'horn':p.startsWith('wing')?'wing':p==='tail'?'tail':'limb';addMat(mat,1+Math.floor(e.zone/2));S.parts[mat]=(S.parts[mat]||0)+1;notice(`${e.name}：${partLabels[p]} 破壊！`,true);burst(at,0xbba386,20,Math.min(6,1+e.size*.025));sound.breakPart();if(isGrasslandColossus(e)){let change=breakGrasslandPart(e,sim,p);if(change)notice(change)}else if(p==='shell')notice('甲殻の下の弱点が露出した')}}e.hp=Math.max(0,e.hp-bodyDmg);lastTarget=e;targetPart=p;hitFlash=.15;floaters.push({at:at.slice(),n:Math.round(bodyDmg),life:1.0,crit:bodyDmg>weaponDamage()*1.4});burst(at,p==='core'?0xf6c56d:0xc0b18b,4,1);sound.hit();if(e.hp<=0){e.dead=true;e.respawn=sim+25;deadBodies.push({...e,life:7});if(deadBodies.length>10)deadBodies.shift();loot(e);lastTarget=null;hitFlash=.35}else if(e.boss){let st=e.hp/e.max<.25?3:e.hp/e.max<.5?2:e.hp/e.max<.75?1:0;if(st>e.stage){e.stage=st;e.wind=0;e.attack=.6;notice(`${e.name}：${['通常','怒り','暴走','最終'][st]}形態へ！`,true);sound.roar()}}}
function hurtPlayer(n){if(deadTimer>0||nearBase())return;cancelMount('damage');if(mount>=0){vehicleHP=Math.max(0,vehicleHP-n*.7);S.vehicleHPs[mount]=vehicleHP;if(vehicleHP<=0){S.vehicleBroken=mount;notice('乗り物損傷！ 拠点で修理できます',true);mount=-1;P.vx=P.vz=0;vehicleHP=0;n*=.35}else{lastHit=sim;damageFlash=.5;return}}let val=Math.max(1,n*(100/(100+armorDef()))*(1-effect('guard')));if(P.hp<=val&&skill('second')&&secondCD<=0){P.hp=1;secondCD=effect('second');notice('不屈 発動！',true)}else P.hp=Math.max(0,P.hp-val);lastHit=sim;damageFlash=.75;recall=0;sound.hurt();if(P.hp<=0){deadTimer=2.5;S.deaths++;notice('力尽きた — 拠点へ帰還',true);save()}}
function enemyAttack(e){e.impactTime=sim;e.impactKind=e.attackKind;let t=e.attackKind,grassland=isGrasslandColossus(e)&&grasslandMove(t),range=e.attackR||2,d=Math.hypot(P.x-e.attackX,P.z-e.attackZ),height=P.y-heightAt(P.x,P.z),dmg=Math.max(5,(6+e.lv*.43)*(e.boss?1.8:1)*(1+e.stage*.3));if(e.parts.head?.broken)dmg*=.68;if(t==='射撃' || t==='毒弾'){let from=[e.x,e.y+e.size*.50+e.flight,e.z],to=grassland?[e.attackX,e.attackY,e.attackZ]:[P.x,P.y+1,P.z],v=norm(to.map((p,i)=>p-from[i])),speed=e.boss?Math.max(18,e.size*.12):9;projectiles.push({x:from[0],y:from[1],z:from[2],vx:v[0]*speed,vy:v[1]*speed,vz:v[2]*speed,r:e.boss?clamp(e.size*.035,.3,10):.24,life:Math.min(9,dist(P,e)/speed+3),damage:dmg,col:e.zone>=6?0xd89d6a:0xadca7d});sound.roar()}else if(d<range&&height<(grassland?e.attackHeight:Math.max(3,range*.12)))hurtPlayer(dmg);if(t!=='射撃'&&t!=='毒弾'){burst([e.attackX,heightAt(e.attackX,e.attackZ)+.2,e.attackZ],0xc8aa7a,Math.min(22,Math.floor(5+range)),Math.min(5,1+range*.07));sound.impact(e.boss)}e.attack=Math.max(.5,(e.boss?3.7:1.7)/(1+e.stage*.25));e.wind=0;e.attackKind='';if(grassland)startGrasslandRecovery(e,sim,grasslandAttackProfile(e,grassland).recovery,'攻撃後')}
function updateEnemies(dt){let safe=nearBase();for(let e of enemies){if(e.dead)continue;let d=dist(e,P);if(d>Math.max(300,e.size*.7+160)){e.aggro=false;continue}e.flash=Math.max(0,e.flash-dt);let eRange=e.boss?Math.max(12,e.size*.55+28):Math.max(14,e.size*4+8);if(!safe&&d<eRange)e.aggro=true;if(safe&&d<40)e.aggro=false;let canFly=['dragon','wasp'].includes(e.type)&&!e.parts.wingL?.broken&&!e.parts.wingR?.broken;e.phase+=dt*(e.aggro?4:1.2);e.flight=lerp(e.flight,canFly?(e.boss?e.size*.035:Math.min(3,e.size*.25))*(1+.35*Math.sin(e.phase)):0,Math.min(1,dt*3));if(e.wind>0){e.wind-=dt;if(e.wind<=0)enemyAttack(e);continue}let grassland=isGrasslandColossus(e);if(grassland&&isGrasslandRecovering(e,sim)){e.speed=0;e.attack=Math.max(.48,e.attack-dt);continue}let dest=e.aggro&&!safe?P:{x:e.homeX+Math.sin(sim*.14+e.id*6)*Math.min(10,e.size*2),z:e.homeZ+Math.cos(sim*.17+e.id*9)*Math.min(10,e.size*2)};let dx=dest.x-e.x,dz=dest.z-e.z,dd=Math.hypot(dx,dz),yaw=Math.atan2(dx,dz);e.yaw+=Math.atan2(Math.sin(yaw-e.yaw),Math.cos(yaw-e.yaw))*Math.min(1,dt*(e.boss?1.2:5));let leg=(e.parts.left?.broken?.5:1)*(e.parts.right?.broken?.5:1),speed=(e.boss?Math.min(17,2.5+e.size*.025):Math.min(13,1.35+e.zone*.9+e.index*.35))*leg*(1+e.stage*.18);let attackDist=e.boss?Math.max(7,e.size*.43+8):Math.max(1.4,e.size*.55+1.0);let ranged=e.boss||['wasp','scorpion','dragon'].includes(e.type);e.attack-=dt;if(e.aggro&&!safe&&e.attack<=0&&(d<attackDist||ranged&&d<eRange*.9)){if(grassland){Object.assign(e,lockGrasslandAttack(e,P,pickGrasslandMove(e,d,e.lastGrasslandMove)));sound.roar();continue}let kinds=e.boss?['踏みつけ','毒弾',...(!e.parts.tail?.broken&&e.parts.tail?['尾のなぎ払い']:[]),...(e.stage>=2?['衝撃波']:[])]:ranged&&d>attackDist?['毒弾']:['突進'];e.attackKind=kinds[Math.floor(Math.random()*kinds.length)];e.attackR=e.boss?Math.min(55,Math.max(4,e.size*.055+3)*(e.attackKind==='衝撃波'?1.5:1)):Math.max(1.3,e.size*.65+1);e.attackX=P.x;e.attackZ=P.z;e.wind=e.windTotal=e.boss?1.5/(1+e.stage*.13):.64;e.speed=0;if(e.boss)sound.roar();continue}let targetDist=e.aggro?(grassland?GRASSLAND_CHASE_DISTANCE:attackDist*.77):1;if(dd>targetDist){let nx=clamp(e.x+dx/dd*speed*dt,2,W-2),nz=clamp(e.z+dz/dd*speed*dt,2,H-2);if(!inTown(nx,nz,6)&&(!collision(nx,nz,e.y,.25)||e.boss)){e.x=nx;e.z=nz;e.speed=speed}else{let a=yaw+Math.PI*.5;e.x=clamp(e.x+Math.sin(a)*speed*dt,2,W-2);e.z=clamp(e.z+Math.cos(a)*speed*dt,2,H-2)}}else e.speed=0;e.y=lerp(e.y,heightAt(e.x,e.z),Math.min(1,dt*4));if(e.boss&&Math.hypot(e.x-e.homeX,e.z-e.homeZ)>Math.max(150,e.size*.22)&&!e.aggro){e.x=lerp(e.x,e.homeX,dt*.2);e.z=lerp(e.z,e.homeZ,dt*.2)}}
for(let p of projectiles){p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.life-=dt;if(Math.hypot(p.x-P.x,p.y-P.y-1,p.z-P.z)<p.r+.55){hurtPlayer(p.damage);p.life=0;burst([p.x,p.y,p.z],p.col,8,2)}if(p.y<heightAt(clamp(p.x,0,W-.01),clamp(p.z,0,H-.01)))p.life=0}projectiles=projectiles.filter(p=>p.life>0)}

class Sound{constructor(){this.ctx=null;this.step=0;this.beat=0;this.next=0;this.lastBot=0}start(){try{if(!this.ctx){let AC=window.AudioContext||window.webkitAudioContext;this.ctx=new AC();let c=this.ctx;this.master=c.createGain();this.master.gain.value=cfg.volume*.55;let comp=c.createDynamicsCompressor();comp.threshold.value=-19;comp.ratio.value=6;comp.attack.value=.005;comp.release.value=.12;this.master.connect(comp);comp.connect(c.destination);this.noise=c.createBuffer(1,c.sampleRate*2,c.sampleRate);let x=this.noise.getChannelData(0);for(let i=0;i<x.length;i++)x[i]=Math.random()*2-1;this.wind=c.createBufferSource();this.wind.buffer=this.noise;this.wind.loop=true;this.windF=c.createBiquadFilter();this.windF.type='lowpass';this.windF.frequency.value=380;this.windGain=c.createGain();this.windGain.gain.value=0;this.wind.connect(this.windF).connect(this.windGain).connect(this.master);this.wind.start()}this.ctx.resume();this.next=this.ctx.currentTime+.12}catch(e){console.warn(e)}}volume(){if(this.ctx)this.master.gain.setTargetAtTime(cfg.volume*.55,this.ctx.currentTime,.05)}bus(p=0){let c=this.ctx;if(!c)return null;let n=c.createStereoPanner();n.pan.value=clamp(p,-1,1);n.connect(this.master);return n}tone(f,ff,d,v,type='sine',delay=0,pan=0){if(!this.ctx||state!=='play')return;let c=this.ctx,t=c.currentTime+delay,o=c.createOscillator(),g=c.createGain(),p=this.bus(pan);o.type=type;o.frequency.setValueAtTime(Math.max(10,f),t);o.frequency.exponentialRampToValueAtTime(Math.max(10,ff),t+d);g.gain.setValueAtTime(.001,t);g.gain.exponentialRampToValueAtTime(Math.max(.001,v),t+.006);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g).connect(p);o.start(t);o.stop(t+d+.01);o.onended=()=>{o.disconnect();g.disconnect();p.disconnect()}}noiseHit(f,d,v,pan=0,delay=0,type='bandpass'){if(!this.ctx||state!=='play')return;let c=this.ctx,t=c.currentTime+delay,o=c.createBufferSource(),g=c.createGain(),p=this.bus(pan),b=c.createBiquadFilter();o.buffer=this.noise;b.type=type;b.frequency.value=f;b.Q.value=.7;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(b).connect(g).connect(p);o.start(t,Math.random()*.5,d+.01);o.onended=()=>{o.disconnect();g.disconnect();b.disconnect();p.disconnect()}}shot(id,pan,v){if(!this.ctx)return;let t=this.ctx.currentTime;if(v<.3&&t-this.lastBot<.045)return;if(v<.3)this.lastBot=t;let k=1+Math.min(1.7,id*.16);this.noiseHit(id>=6?900:id===4?1450:2350,.12*k,.29*v,pan);this.noiseHit(220,.19*k,.23*v,pan,0,'lowpass');this.tone(id>=6?460:135,42,.13*k,.19*v,'triangle',0,pan);this.tone(id>=6?2400:700,id>=6?280:170,.045*k,.09*v,'sine',0,pan);this.noiseHit(3600,.1,.055*v,pan,.065)}beep(f,d,v){this.tone(f,f*.9,d,v)}reload(){this.noiseHit(2200,.055,.11,0);this.noiseHit(1300,.08,.13,0,.16);this.tone(520,180,.07,.035,'triangle',.32)}jump(){this.tone(140,410,.28,.12,'sine');this.noiseHit(700,.15,.08,0)}land(){this.noiseHit(180,.14,.15,0,0,'lowpass');this.tone(75,35,.13,.14,'sine')}pause(){if(this.ctx){this.windGain.gain.setTargetAtTime(0,this.ctx.currentTime,.04);this.ctx.suspend()}}update(dt,speed,onGround){if(!this.ctx)return;let c=this.ctx,r=clamp(speed/(120/3.6),0,1);this.windGain.gain.setTargetAtTime(.22*r,c.currentTime,.08);this.windF.frequency.setTargetAtTime(300+2700*r,c.currentTime,.09);this.step-=dt;if(onGround&&speed>.7&&this.step<=0){this.step=Math.max(.10,.46-speed*.009);this.noiseHit(260+speed*2,.075,.045+.05*r,Math.sin(P.phase)*.18);this.tone(75,45,.07,.035,'sine')}if(c.currentTime>=this.next){this.next=c.currentTime+.235;let i=this.beat++%16,root=[55,55,65.406,49][Math.floor(this.beat/16)%4];if(i%4===0){this.tone(92,35,.18,.055+.045*r,'sine');this.tone(root,root*.99,.28,.046,'triangle')}if(i%4===2){this.noiseHit(1150,.12,.035+.035*r,0);this.tone(170,70,.08,.03,'triangle')}this.noiseHit(6200,.045,.013+r*.025,0);if(i%2===0){let f=root*4*[1,1.5,1.2,1.8][(i/2)%4];this.tone(f,f,.20,.016+r*.022,'sine')}if(i%4===0&&r>.35)this.tone(root*2,root*1.98,.18,.038*r,'sawtooth')}}}

Object.assign(Sound.prototype,{level(){[440,554,659,880].forEach((f,i)=>this.tone(f,f,.26,.10,'triangle',i*.105))},hit(){this.tone(1100,520,.035,.045,'sine')},breakPart(){this.noiseHit(720,.24,.25);this.noiseHit(3000,.18,.14);this.tone(110,32,.28,.22,'triangle')},bossKill(){[130.8,196,261.6,392,523.2].forEach((f,i)=>this.tone(f,f,.8,.075,'triangle',i*.16))},roar(){this.tone(85,29,.6,.12,'sawtooth');this.noiseHit(300,.5,.14,0,0,'lowpass');this.tone(180,60,.43,.06,'triangle')},impact(boss){this.tone(boss?78:140,28,boss?.45:.16,.16,'sine');this.noiseHit(boss?350:750,.22,.13,0,0,'lowpass')},hurt(){this.tone(155,76,.12,.12,'triangle');this.noiseHit(780,.1,.11)}});
// Locally installed Tone.js: synths are reused instead of allocating per sound.
class ToneSound extends Sound{constructor(){super();this.ready=false;this.toneIndex=0;this.noiseIndex=0}start(){if(!this.ready){try{let T=window.Tone;this.masterTone=new T.Gain(cfg.volume*.42).toDestination();this.limiter=new T.Limiter(-1).connect(this.masterTone);this.comp=new T.Compressor(-20,4).connect(this.limiter);this.voices=Array.from({length:20},()=>new T.Synth({oscillator:{type:'triangle'},envelope:{attack:.006,decay:.12,sustain:.08,release:.13}}).connect(this.comp));this.noises=Array.from({length:12},()=>{let f=new T.Filter(1800,'bandpass').connect(this.comp),n=new T.NoiseSynth({noise:{type:'white'},envelope:{attack:.004,decay:.12,sustain:0,release:.08}}).connect(f);return {f,n}});this.ready=true;T.start();this.next=T.now()+.15}catch(e){console.warn(e);this.ready=false;super.start()}}else window.Tone.start()}volume(){if(this.ready)this.masterTone.gain.rampTo(cfg.volume*.42,.1);else super.volume()}tone(f,ff,d,v,type='sine',delay=0,pan=0){if(!this.ready){super.tone(f,ff,d,v,type,delay,pan);return}if(state!=='play')return;try{let voice=this.voices[this.toneIndex++%this.voices.length],t=window.Tone.now()+delay;voice.oscillator.type=type;voice.triggerAttackRelease(Math.max(20,f),Math.max(.025,d),t,clamp(v*2,0,.8));voice.frequency.rampTo(Math.max(20,ff),d,t)}catch{}}noiseHit(f,d,v,pan=0,delay=0,type='bandpass'){if(!this.ready){super.noiseHit(f,d,v,pan,delay,type);return}if(state!=='play')return;try{let a=this.noises[this.noiseIndex++%this.noises.length];a.f.type=type;a.f.frequency.value=f;a.n.triggerAttackRelease(Math.max(.03,d),window.Tone.now()+delay,clamp(v*1.5,0,.8))}catch{}}shot(id,pan,v){this.noiseHit(id>5?1200:2300,.13+id*.012,.27*v);this.noiseHit(220,.19,.22*v,pan,0,'lowpass');this.tone(id>5?420:135,42,.16,.18*v,'triangle');this.tone(900,160,.08,.075*v,'sine');this.noiseHit(3600,.1,.055*v,pan,.07)}pause(){if(!this.ready)super.pause()}update(dt,speed,onGround){if(!this.ready){super.update(dt,speed,onGround);return}let T=window.Tone,r=clamp(speed/(MOTION_REFERENCE_KMH/3.6),0,1);this.step-=dt;if(onGround&&speed>.7&&this.step<=0){this.step=Math.max(.1,.46-speed*.009);this.noiseHit(260+speed*2,.075,.06);this.tone(75,45,.07,.04)}if(T.now()>=this.next){this.next=T.now()+.27;let i=this.beat++%16,root=[55,55,65.406,49][Math.floor(this.beat/16)%4];if(i%4===0){this.tone(92,35,.18,.07+.05*r);this.tone(root,root,.25,.052,'triangle')}if(i%4===2)this.noiseHit(1150,.12,.05);if(i%2===0)this.tone(root*4*[1,1.5,1.2,1.8][i/2%4],root*4,.22,.025,'sine');this.noiseHit(6200,.035,.016+r*.02)}}}
const sound=window.Tone?new ToneSound():new Sound();
const eye=()=>[P.x,P.y+(mount>=0?mount===3?2.4:mount===BICYCLE?1.66:1.85:1.66),P.z],direction=(yaw=P.yaw,pitch=P.pitch)=>[Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch)];
const storedAmmo=new Map();
function selectWeapon(id){
 const w=WEAPON_BY_ID.get(id);if(!w||!S.ownedWeapons[id]||S.weaponId===id)return;
 storedAmmo.set(S.weaponId,ammo);S.weapon=w.i;S.weaponId=id;
 ammo=storedAmmo.get(id)??w.mag;reloading=0;shootTimer=Math.max(shootTimer,.18);
 save();notice(w.name+' 装備');hud();
}
const forgeHint=$('forgeHint'), hotbar=$('huntQuick');
let forgeSelection=emptyForgeSelection(), pickedQuick=null, hotbarSignature='';
const showForgeHint=()=>{forgeHint.hidden=state!=='play'||mount>=0||deadTimer>0||Boolean(residentPartner)||!nearForge()};
function entryLabel(value){
 if(!value)return '空き';
 const [type,id]=value.split('/');
 return type==='weapon'?WEAPON_BY_ID.get(id)?.name??'空き':type==='vehicle'?VEH[id]?.name??'空き':SHOP.find(a=>a.key===id)?.name??'空き';
}
function entryCount(value){return value?.startsWith('item/')?S.items[value.split('/')[1]]||0:null}
function slotKey(i){return i===9?'0':String(i+1)}
function renderHotbar(){
 showForgeHint();
 hotbar.hidden=state!=='play';
 const signature=JSON.stringify([S.quickActive,S.quickSlots,S.items]);
 if(signature===hotbarSignature)return;
 hotbarSignature=signature;
 hotbar.innerHTML=S.quickSlots.map((value,i)=>{
  const text=entryLabel(value),count=entryCount(value);
  return `<button type="button" data-action="play-slot:${i}" title="${i+1}枠（キー${slotKey(i)}）: ${text}。同じ枠を再度押すか、Xで使用。" aria-label="クイックスロット ${i+1}: ${text}" class="${i===S.quickActive?'on':''}"><span class="quick-num">${i+1}</span><span>${text}${count===null?'':' ×'+count}</span></button>`;
 }).join('');
}
function selectQuick(i){
 // Weapons switch immediately. Tools and vehicles require an explicit second press or X.
 const alreadySelected=S.quickActive===i;
 activateQuick(i,alreadySelected);
}
function activateQuick(i,use){
 if(!Number.isInteger(i)||i<0||i>=SLOT_COUNT||state!=='play'||deadTimer>0||residentPartner)return;
 S.quickActive=i;
 const value=parseSlot(S.quickSlots[i],S.ownedWeapons,S.vehicles);
 if(value){
  const [kind,id]=value.split('/');
  if(kind==='weapon'){if(use&&mount>=0)tryMount();selectWeapon(id)}
  else if(use&&kind==='item')useTownItem(id);
  else if(use&&kind==='vehicle')tryMount(Number(id));
 }
 renderHotbar();save();
}
function cycleQuick(delta){activateQuick(nextQuickSlot(S.quickSlots,S.quickActive,delta),false)}
function setQuickSlot(index,entry,swapFrom=null){
 if(!Number.isInteger(index)||index<0||index>=SLOT_COUNT)return false;
 if(entry!==null&&!parseSlot(entry,S.ownedWeapons,S.vehicles))return false;
 if(swapFrom!==null&&Number.isInteger(swapFrom)&&swapFrom>=0&&swapFrom<SLOT_COUNT&&S.quickSlots[swapFrom]===entry){
  S.quickSlots[swapFrom]=S.quickSlots[index];
 }
 S.quickSlots[index]=entry;save();return true;
}
forgeHint.onclick=()=>{if(state==='play'&&nearForge()&&mount<0)openMenu('gear')};
hotbar.addEventListener('wheel',e=>{if(state==='play'){e.preventDefault();cycleQuick(e.deltaY)}},{passive:false});
function startReload(){if(mount>=0||reloading>0||ammo===activeWeapon().mag)return;reloadTotal=reloading=reloadTime();sound.reload()}
function fireWeapon(){if(mount>=0||deadTimer>0||reloading>0||shootTimer>0)return;if(ammo<=0){startReload();return}const w=activeWeapon();ammo--;shootTimer=rate();muzzle=.085;recoil=Math.min(.22,recoil+(w.i===4?.11:w.i===6?.14:.032));sound.shot(w.i,0,1);let o=eye(),base=direction(),range=w.range,used=new Map(),dmg=weaponDamage()*(1+(aim?effect('focus'):0));for(let i=0;i<w.pellets;i++){let spread=w.spread*(aim?.42:1)*(1+P.speed*.013),d=direction(P.yaw+rand(-spread,spread),clamp(P.pitch+rand(-spread,spread),-1.52,1.52)),hit=rayHit(o,d,range);let critical=Math.random()<critChance(),amt=dmg*(critical?2:1)*(1+(hit.e?.boss?effect('overkill'):0));if(hit.e)hurtEnemy(hit.e,hit.p,amt,hit.at);else if(hit.t<range)burst(hit.at,0xbaa990,3,.7);if(w.i===6){for(let e of enemies)if(!e.dead&&e!==hit.e&&Math.hypot(e.x-hit.at[0],e.y+e.size*.3-hit.at[1],e.z-hit.at[2])<8+e.size*.3)hurtEnemy(e,'shell',amt*.52,[e.x,e.y+e.size*.32,e.z]);burst(hit.at,0xe6b775,22,2.4)}if(w.i===8&&hit.e){let next=rayHit(hit.at.map((v,j)=>v+d[j]*(hit.e.size*.72+1)),d,Math.max(0,range-hit.t));if(next.e&&next.e!==hit.e)hurtEnemy(next.e,next.p,amt*.65,next.at)}if(i<3&&trails.length<45)trails.push({a:o.map((v,j)=>v+d[j]*.85),b:hit.at,life:w.i>=7?.13:.065,col:w.color,width:w.i>=7?.11:.026})}if(ammo<=0)startReload()}
let mountAttempt=null;
const mountStatus=$('mountStatus'),mountCountdown=$('mountCountdown'),mountProgress=$('mountProgressFill');
const MOUNT_REASON={
 movement:'動いたため乗車を中止しました',damage:'被弾したため乗車を中止しました',
 inactive:'操作を中断したため乗車を中止しました',
 location:'この乗り物は陸上でのみ使用できます',
 unavailable:'乗り物が損傷しています。拠点へ帰還してください',
};
function mountMotionKey(code){return ['KeyW','KeyA','KeyS','KeyD','Space'].includes(code)}
function mountConditions(id){
 const v=VEH[id],land=v?.kind==='land';
 return {active:state==='play'&&workspaceActive&&!residentPartner&&!deadTimer&&!recall&&P.hp>0,
  available:Boolean(v&&S.vehicles[id]&&(S.vehicleHPs[id]>0||nearBase())),
  accessible:!land||!waterAt(P.x,P.z)||onDeck(P.x,P.z,P.y),
  movingInput:keys.KeyW||keys.KeyA||keys.KeyS||keys.KeyD||keys.Space||jumpPending||dashTime>0||Math.hypot(joyX,joyY)>.06,
  ground:P.ground,x:P.x,y:P.y,z:P.z,vx:P.vx,vy:P.vy,vz:P.vz};
}
function updateMountStatus(){
 mountStatus.hidden=!mountAttempt;
 if(!mountAttempt)return;
 const text=`${VEH[mountAttempt.id].name}に乗車準備… ${mountAttempt.remaining.toFixed(1)} 秒`;
 if(mountCountdown.textContent!==text)mountCountdown.textContent=text;
 mountProgress.style.transform=`scaleX(${1-mountAttempt.remaining/MOUNT_SECONDS})`;
}
function cancelMount(reason){
 if(!mountAttempt)return;
 mountAttempt=null;updateMountStatus();
 if(reason)notice(MOUNT_REASON[reason]);
}
function tryMount(requested){
 if(state!=='play'||!workspaceActive||residentPartner||deadTimer>0||P.hp<=0)return;
 let id=requested??S.veh;
 if(mount>=0){
  const same=requested==null||requested===mount;
  const moving=Math.hypot(P.vx,P.vy,P.vz)>.10||!P.ground;
  mount=-1;P.y=Math.max(P.y,heightAt(P.x,P.z));P.vx=P.vz=P.vy=0;
  notice('降車しました');sound.beep(330,.12,.06);
  if(same)return;
  if(moving){notice('停車してから新しい乗り物に乗ってください');return}
 }
 if(recall>0||mountAttempt)return;
 if(!S.vehicles[id]){
  id=VEHICLE_ORDER.find(i=>S.vehicles[i]);
  if(id===undefined){notice('拠点の乗り物工房で乗り物を製造してください');return}
 }
 const result=startMountAttempt(null,id,mountConditions(id));
 if(result.phase==='cancel'){
  notice(result.reason==='movement'?'足を止めてから乗車してください':MOUNT_REASON[result.reason]);return;
 }
 S.veh=id;mountAttempt=result.attempt;updateMountStatus();
 if(waitingForMouse())lock();
}
function tickMountAttempt(dt){
 if(!mountAttempt)return;
 const result=advanceMountAttempt(mountAttempt,dt,mountConditions(mountAttempt.id));
 if(result.phase==='cancel'){cancelMount(result.reason);return}
 if(result.phase==='pending'){mountAttempt=result.attempt;updateMountStatus();return}
 mount=result.id;mountAttempt=null;updateMountStatus();
 vehicleHP=nearBase()?VEH[mount].hp:S.vehicleHPs[mount];
 P.vx=P.vz=P.vy=0;P.y=Math.max(P.y,heightAt(P.x,P.z));reloading=0;fire=false;
 notice(VEH[mount].name+' に乗車');sound.beep(220,.22,.08);save();
}
function repair(){delete S.vehicleBroken;S.vehicleHPs=VEH.map(v=>v.hp);vehicleHP=mount>=0?VEH[mount].hp:0;save()}
function goBase(reason='拠点に帰還しました'){cancelMount();P.x=HOME.x;P.z=HOME.z+4;P.y=heightAt(P.x,P.z);P.vx=P.vz=P.vy=0;P.yaw=0;P.pitch=-.04;P.hp=maxHP();P.ground=true;mount=-1;deadTimer=0;recall=0;reloading=0;storedAmmo.clear();ammo=activeWeapon().mag;lastTarget=null;targetPart=null;repair();worldDirty=true;updateWorld(true);notice(reason,true);save()}
function warpTo(i){let zr=Z[i];if(!S.discovered.includes(i))return;cancelMount('inactive');P.x=zr.x;P.z=zr.z+4;P.y=heightAt(P.x,P.z);P.vx=P.vz=P.vy=0;P.yaw=0;P.pitch=-.04;mount=-1;recall=0;lastTarget=null;worldDirty=true;updateWorld(true);ensureBosses();save();notice(zr.name+' に転送',true);resume()}
function beginRecall(){if(recall>0||deadTimer>0)return;cancelMount('inactive');recall=2.5;notice('拠点帰還：2.5秒間ダメージを受けないこと')}
function abilityHeal(){if(!skill('heal')){notice('スキル「応急処置」を解放してください');return}if(healCD>0){notice('応急処置：再使用まで '+Math.ceil(healCD)+'秒');return}if(P.hp>=maxHP())return;P.hp=Math.min(maxHP(),P.hp+maxHP()*effect('heal'));healCD=20;sound.level();notice('応急処置 +'+Math.round(effect('heal')*100)+'% HP',true)}
let gunAimBlend=0,gunSpin=0,gunSwayX=0;let dashTime=0,glideHoldTime=0,gliding=false;
const GLIDE_HOLD_SECONDS=.15;
function footMovementFactor(){
 return (aim?.66:1)*(keys.ControlLeft||keys.ControlRight?.45:1)*(waterAt(P.x,P.z)&&!onDeck(P.x,P.z,P.y)?.48:1);
}
function footDashActive(){return mount<0&&dashTime>0}
function abilityDash(){
 if(mount>=0||deadTimer>0||recall>0||dashCD>0)return;
 if(!skill('dash')){notice('スキルツリーで「ダッシュ」を解放できます');return}
 cancelMount('movement');dashCD=effect('dash');dashTime=.5;
 const f=direction(P.yaw,0),v=footSpeedWithModifiersKmh(footMovementFactor(),true)/3.6;
 P.vx=f[0]*v;P.vz=f[2]*v;P.vy=Math.max(0,P.vy);sound.jump();
}
function stepPlayer(dt){gliding=false;let z=zoneAt(P.x,P.z),i=z.i;if(!S.discovered.includes(i)&&dist(P,z)<85){S.discovered.push(i);notice(`転送地点発見：${z.name}`,true);save()}if(nearBase()){P.hp=maxHP();if(mount>=0)vehicleHP=VEH[mount].hp;S.vehicleHPs=VEH.map(v=>v.hp);delete S.vehicleBroken}if(deadTimer>0){deadTimer-=dt;if(deadTimer<=0)goBase('拠点に帰還 — 成長・素材はそのまま');return}
healCD=Math.max(0,healCD-dt);dashCD=Math.max(0,dashCD-dt);secondCD=Math.max(0,secondCD-dt);dashTime=Math.max(0,dashTime-dt);if(recall>0){recall-=dt;if(recall<=0){goBase();return}}
let healRate=fieldHealRate(effect('fieldRegen'),sim-lastHit);if(healRate>0)P.hp=Math.min(maxHP(),P.hp+healRate*dt);let max=travelMaxKmh(VEH[mount]?.speed,S.pace),landVehicle=VEH[mount]?.kind==='land',footDash=footDashActive(),vmax=(mount>=0?max*((keys.ShiftLeft||keys.ShiftRight)?1:.67):footSpeedWithModifiersKmh(footMovementFactor(),footDash))/3.6,forward=(keys.KeyW?1:0)-(keys.KeyS?1:0)+joyY,side=(keys.KeyD?1:0)-(keys.KeyA?1:0)+joyX,mag=Math.hypot(forward,side);if(mag>1){forward/=mag;side/=mag}let f=direction(P.yaw,0),r=[Math.cos(P.yaw),0,Math.sin(P.yaw)],tx=(f[0]*forward+r[0]*side)*vmax,tz=(f[2]*forward+r[2]*side)*vmax;if(footDash){tx=f[0]*vmax;tz=f[2]*vmax}let accel=(mount>=0?2.1:6.5),k=1-Math.exp(-accel*dt);P.vx=lerp(P.vx,tx,k);P.vz=lerp(P.vz,tz,k);let s=Math.hypot(P.vx,P.vz),cap=(footDash?footSpeedWithModifiersKmh(1,true):max)/3.6;if(s>cap){P.vx*=cap/s;P.vz*=cap/s}let n=Math.max(1,Math.ceil(s*dt/.6)),dx=P.vx*dt/n,dz=P.vz*dt/n;for(let j=0;j<n;j++){let nx=clamp(P.x+dx,1,W-1),nz=clamp(P.z+dz,1,H-1);if(mount===3||(!(landVehicle&&waterAt(nx,P.z)&&!onDeck(nx,P.z,P.y))&&!collision(nx,P.z,P.y,mount>=0?.8:.30)))P.x=nx;else P.vx=0;if(mount===3||(!(landVehicle&&waterAt(P.x,nz)&&!onDeck(P.x,nz,P.y))&&!collision(P.x,nz,P.y,mount>=0?.8:.30)))P.z=nz;else P.vz=0}P.speed=Math.hypot(P.vx,P.vz);let lake=onDeck(P.x,P.z,P.y)?null:waterAt(P.x,P.z),terrain=heightAt(P.x,P.z),ground=floorAt(P.x,P.z,P.y+Math.max(.22,-P.vy*dt));if(lake){if(VEH[mount]?.kind==='hover'||VEH[mount]?.kind==='air'){terrain=Math.max(terrain,lake.y);ground=Math.max(ground,lake.y)}else if(mount<0){terrain=Math.max(terrain,lake.y-1.1);ground=Math.max(ground,lake.y-1.1)}}let prevGround=P.ground;
if(mount===3){
 let asc=(keys.Space||jumpPending?1:0)-(keys.ControlLeft||keys.ControlRight?1:0);
 P.y=clamp(P.y+asc*28*dt,terrain+2,terrain+240);P.vy=0;P.ground=false;jumpPending=false;
}else{
 if(jumpPending){
  if(mount<0&&(P.ground||skill('double')&&P.jumps<2)){
   P.jumps=P.ground?1:P.jumps+1;
   P.vy=Math.sqrt(2*9.81*jumpHeight());P.ground=false;sound.jump();
  }
  jumpPending=false;
 }
 if(mount>=0){
  const float=mount===2?.75:0;
  P.y=lerp(P.y,Math.max(terrain,ground)+float,Math.min(1,dt*8));P.ground=true;P.vy=0;
 }else{
  if(P.ground&&P.y<=terrain+.8){P.y=Math.max(P.y,terrain);ground=Math.max(ground,terrain)}
  if(!P.ground||P.y>ground+.12){
   P.vy-=9.81*dt;
   // The second press can become a hold; a quick jump tap never starts gliding.
   glideHoldTime=!P.ground&&P.jumps===2&&keys.Space&&skill('hover')?glideHoldTime+dt:0;
   gliding=glideHoldTime>=GLIDE_HOLD_SECONDS&&P.vy<0;
   if(gliding)P.vy=Math.max(-effect('hover'),P.vy);
   P.y+=P.vy*dt;
   if(P.y<=ground&&P.vy<=0){P.y=ground;P.vy=0;P.ground=true;P.jumps=0}
  }else{P.y=ground;P.ground=true;P.vy=0;P.jumps=0}
 }
}
if(P.ground||mount>=0){glideHoldTime=0;gliding=false}if(!prevGround&&P.ground&&mount<0)sound.land();P.phase+=dt*(2+P.speed*1.65);if(P.speed>.6&&P.ground&&mount<0&&Math.random()<dt*Math.min(22,P.speed*2))burst([P.x,lake?lake.y:P.y+.08,P.z],lake?0xbcd9e1:0xa89c7a,1,.25);if(lake&&mount===2&&P.speed>2&&Math.random()<dt*Math.min(50,P.speed))burst([P.x,lake.y+.08,P.z],0xc4e3e6,3,.4);
shootTimer=Math.max(0,shootTimer-dt);if(reloading>0){reloading-=dt;if(reloading<=0){reloading=0;ammo=activeWeapon().mag;sound.beep(530,.055,.04)}}if(fire)fireWeapon();muzzle=Math.max(0,muzzle-dt);recoil*=Math.exp(-dt*12);gunAimBlend=lerp(gunAimBlend,aim?1:0,1-Math.exp(-dt*16));gunSpin=(gunSpin+dt*(S.weapon===5&&fire?21:2.1))%TAU;gunSwayX*=Math.exp(-dt*13);hitFlash=Math.max(0,hitFlash-dt);damageFlash=Math.max(0,damageFlash-dt*1.6);if(toastTime>0){toastTime-=dt;if(toastTime<=0)$('notif').style.opacity=0}sound.update(dt,P.speed,P.ground&&mount<0)}
function tick(dt){residentLife.update(dt,P,null);sim+=dt;S.play+=dt;ENV.clock=sim;S.buffs??={stim:0};if(S.buffs.stim>0)S.buffs.stim=Math.max(0,S.buffs.stim-dt);stepPlayer(dt);spawnUpdate(dt);if(deadTimer<=0)updateEnemies(dt);tickMountAttempt(dt);for(let p of particles){p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.vy-=9.81*dt;p.life-=dt}particles=particles.filter(p=>p.life>0);for(let t of trails)t.life-=dt;trails=trails.filter(t=>t.life>0);for(let a of floaters){a.life-=dt;a.at[1]+=dt*.7}floaters=floaters.filter(a=>a.life>0).slice(-30);for(let a of deadBodies)a.life-=dt;deadBodies=deadBodies.filter(a=>a.life>0&&dist(a,P)<500);saveT+=dt;if(saveT>=10){saveT=0;save()}}
function scoped(){return mount<0&&aim&&S.weapon===4}function camera(){let o=eye(),d=direction(),r=clamp(P.speed/(MOTION_REFERENCE_KMH/3.6),0,1);if(P.ground&&mount<0)o[1]+=Math.sin(P.phase*2)*.018*r;let fov=scoped()?2*Math.atan(Math.tan(cfg.fov*Math.PI/360)/5)*180/Math.PI:aim&&mount<0?cfg.fov*.80:cfg.fov+Math.min(12,r*7);return{eye:o,target:o.map((v,i)=>v+d[i]),fov}}
// v1.1: high-detail first-person presentation. All shapes/textures are original and procedural.
function weaponBevel(tile,bevel=.09){let m=new MeshData();let ring=(z,s)=>[[-.5+bevel,-.5], [.5-bevel,-.5],[.5,-.5+bevel],[.5,.5-bevel],[.5-bevel,.5],[-.5+bevel,.5],[-.5,.5-bevel],[-.5,-.5+bevel]].map(([x,y])=>[x*s,y*s,z]);let a=ring(-.5,.84),b=ring(-.46,1),c=ring(.46,1),d=ring(.5,.84);for(let j=0;j<8;j++){let k=(j+1)%8;m.quad(a[j],a[k],b[k],b[j],tile,[.90,.90,.90]);m.quad(b[j],b[k],c[k],c[j],tile);m.quad(c[j],c[k],d[k],d[j],tile,[.92,.92,.92]);m.tri([0,0,-.5],a[k],a[j],tile,[[.5,.5],[0,1],[1,1]]);m.tri([0,0,.5],d[j],d[k],tile,[[.5,.5],[0,1],[1,1]])}return m.finish()}
function weaponTube(tile,n=24,hollow=false){let m=new MeshData();let pt=(a,r,z)=>[Math.cos(a)*r,Math.sin(a)*r,z];for(let i=0;i<n;i++){let a=i/n*TAU,b=(i+1)/n*TAU,p=pt(a,.5,-.5),q=pt(b,.5,-.5),r=pt(b,.5,.5),s=pt(a,.5,.5);m.quad(p,q,r,s,tile);let ri=hollow?.31:0,ia=pt(a,ri,.5),ib=pt(b,ri,.5),ja=pt(a,ri,-.5),jb=pt(b,ri,-.5);if(hollow){m.quad(s,r,ib,ia,tile,[.85,.85,.85]);m.quad(q,p,ja,jb,tile);m.quad(ia,ib,jb,ja,10,[.16,.16,.16]);}else{m.tri([0,0,.5],s,r,tile,[[.5,.5],[0,1],[1,1]]);m.tri([0,0,-.5],q,p,tile,[[.5,.5],[0,1],[1,1]])}}return m.finish()}
function weaponTaper(tile){let m=new MeshData();let rings=[[-.5,.40,.35],[-.32,.48,.45],[.27,.50,.46],[.5,.27,.30]];for(let j=0;j<rings.length-1;j++)for(let i=0;i<12;i++){let p=(r,t)=>[Math.cos(t)*r[1],Math.sin(t)*r[2],r[0]],a=i*TAU/12,b=(i+1)*TAU/12;m.quad(p(rings[j],a),p(rings[j],b),p(rings[j+1],b),p(rings[j+1],a),tile)}for(let i=0;i<12;i++)for(let k of [0,rings.length-1]){let r=rings[k],a=i*TAU/12,b=(i+1)*TAU/12;m.tri([0,0,r[0]],[Math.cos(a)*r[1],Math.sin(a)*r[2],r[0]],[Math.cos(b)*r[1],Math.sin(b)*r[2],r[0]],tile,[[.5,.5],[0,1],[1,1]])}return m.finish()}
Object.assign(GEO,{wSteel:weaponBevel(12),wPaint:weaponBevel(15),wPoly:weaponBevel(10),wRubber:weaponBevel(5,.15),wCloth:weaponTaper(6),wGlove:weaponTaper(3),wLens:weaponTube(14,32),wBore:weaponTube(12,32,true),wRing:weaponTube(12,24,true),wScrew:weaponTube(12,12),wGlow:weaponBevel(13),wGold:weaponTube(8,16),wBio:weaponTaper(15),wFlash:weaponTaper(13)});
// First-person anchors are camera offsets, not physical dimensions. Each visual
// gets its own fit while the game uses the original inventory and combat rules.
const FOREARM_VIEW_MODELS={
 'm1911':{scale:.64,base:[.005,-.127,.712],wrist:[.052,-.293,.510],support:[-.067,-.268,.521],flash:[1.028,-.071]},
 'ak':{scale:.63,base:[.014,-.143,.765],wrist:[.061,-.248,.634],support:[-.114,-.197,.944],flash:[1.175,-.078]},
 'm4':{scale:.57,base:[.003,-.145,.817],wrist:[.057,-.269,.624],support:[-.116,-.187,.981],flash:[1.211,-.114]},
 'm24':{scale:.57,base:[.003,-.156,.784],wrist:[.054,-.226,.589],support:[-.115,-.181,.967],flash:[1.249,-.083]},
 'glock17':{scale:.58,base:[.002,-.151,.699],wrist:[.052,-.274,.548],support:[-.074,-.242,.665],flash:[.972,-.111]},
 'revolver':{scale:.55,base:[.002,-.178,.698],wrist:[.053,-.274,.512],support:[-.072,-.237,.596],flash:[.962,-.135]},
 'vector':{scale:.58,base:[.006,-.179,.767],wrist:[.067,-.272,.571],support:[-.107,-.254,.804],flash:[1.050,-.103]},
 'm870':{scale:.56,base:[.001,-.211,.802],wrist:[.071,-.309,.618],support:[-.119,-.260,.781],flash:[1.096,-.173]},
 'm1014':{scale:.55,base:[.016,-.181,.795],wrist:[.053,-.275,.727],support:[-.114,-.199,.894],flash:[1.042,-.145]},
 'l96':{scale:.6,base:[.005,-.161,.790],wrist:[.052,-.214,.533],support:[-.115,-.208,.916],flash:[1.208,-.112]},
 'p90':{scale:.61,base:[.012,-.109,.732],wrist:[.070,-.224,.785],support:[-.115,-.202,.951],flash:[1.097,-.147]},
 'mp5':{scale:.60,base:[.019,-.101,.727],wrist:[.053,-.251,.578],support:[-.103,-.179,.936],flash:[1.061,-.077]},
 'standard-3':{scale:.64,base:[.018,-.139,.767],wrist:[.066,-.294,.618],support:[-.149,-.201,.854],flash:[1.091,-.154]},
 'standard-4':{scale:.64,base:[.019,-.179,.756],wrist:[.054,-.207,.420],support:[-.095,-.235,.944],flash:[1.232,-.177]},
 'standard-1':{scale:.69,base:[.013,-.128,.757],wrist:[.076,-.275,.640],support:[-.130,-.198,.887],flash:[1.112,-.121]},
 'standard-2':{scale:.68,base:[.015,-.156,.789],wrist:[.057,-.221,.516],support:[-.097,-.238,.916],flash:[1.280,-.215]},
 'standard-5':{scale:.59,base:[.016,-.119,.816],wrist:[.052,-.271,.698],support:[-.145,-.230,.854],flash:[.983,-.073]},
 'standard-6':{scale:.65,base:[.014,-.081,.794],wrist:[.038,-.189,.660],support:[-.118,-.208,.933],flash:[1.153,-.035]},
 'rotor-crag':{scale:.61,base:[.014,-.084,.795],wrist:[.037,-.214,.672],support:[-.141,-.209,.861],flash:[1.022,-.072]},
 'rocket-ember':{scale:.66,base:[.015,-.124,.788],wrist:[.034,-.246,.669],support:[-.088,-.205,.835],flash:[.939,-.036]},
 'rocket-echo':{scale:.535,base:[.006,-.189,.778],wrist:[.028,-.312,.669],support:[-.077,-.365,.783],flash:[.872,-.091]},
 'standard-7':{scale:.62,base:[.008,-.126,.820],wrist:[.035,-.232,.737],support:[-.149,-.212,.914],flash:[1.031,-.088]},
 'standard-8':{scale:.82,base:[.021,-.120,.558],wrist:[.029,.104,.435],support:[-.054,-.164,.874],flash:[1.337,-.233]},
 'rotor-hail':{scale:.66,base:[.012,-.168,.771],wrist:[.026,-.241,.636],support:[-.139,-.191,.860],flash:[1.015,-.122]},
 'rail-thunder':{scale:.80,base:[.003,.007,.644],wrist:[.020,-.145,.493],support:[-.057,-.175,.866],flash:[1.111,.013]},
 'standard-9':{scale:.91,base:[.080,-.091,.651],wrist:[.046,-.209,.867],flash:[1.206,-.014]},
 'laser-mist':{scale:.80,base:[0,.016,.725],wrist:[.035,.044,.517],support:[-.060,-.142,.918],flash:[1.218,.014]},
 'rail-dusk':{scale:.83,base:[0,.020,.542],wrist:[.031,-.112,.451],support:[-.066,-.102,.852],flash:[1.337,.013]},
 'standard-0':{scale:.93,base:[0,.001,.445],wrist:[.021,-.112,.403],support:[-.068,-.132,.467],flash:[.769,.003]},
 'laser-dawn':{scale:.998,base:[0,.036,.534],wrist:[.023,-.127,.424],support:[-.099,-.106,.854],flash:[1.286,.076]},
 'bio-flare':{scale:1.18,base:[.082,-.083,.615],wrist:[.048,-.104,.823],flash:[.80,.104]},
 'bio-night':{scale:1.10,base:[.077,-.091,.641],wrist:[.043,-.112,.842],flash:[.982,.076]},
};
function viewWeapon(cam){if(scoped()||deadTimer>0){renderer.setWeaponModel?.(null);return{};}let g={},f=norm(cam.target.map((v,i)=>v-cam.eye[i])),r=norm([-f[2],0,f[0]]),u=cross(r,f),id=S.weapon,w=activeWeapon();let progress=reloading>0?clamp(1-reloading/reloadTotal,0,1):0,lower=reloading>0?Math.sin(Math.PI*progress):0,aimT=gunAimBlend,move=clamp(P.speed/12.5,0,1),bob=P.ground?Math.sin(P.phase)*.014*move:0,sway=gunSwayX*.014+Math.cos(P.phase*.5)*.006*move,offset=lerp(.265,0,aimT)+sway,vert=lerp(-.27,-.178,aimT)+bob-lower*.11,pitch=recoil*.95+lower*.34,roll=lower*.27+gunSwayX*.023;let fireCycle=clamp(shootTimer/Math.max(.001,rate()),0,1),kick=recoil*(id===4||id===6?1:.70),rr=r,uu=u,ff=f;
const rot=(x,y,z,rx=0,ry=0,rz=0)=>{let a=Math.cos(rx),b=Math.sin(rx),c=Math.cos(ry),d=Math.sin(ry),e=Math.cos(rz),h=Math.sin(rz);let Y=y*a-z*b,Z=y*b+z*a,X=x*c+Z*d;Z=-x*d+Z*c;return [X*e-Y*h,X*h+Y*e,Z]};
const wp=(p)=>{let q=rot(...p,pitch,0,roll);return cam.eye.map((v,i)=>v+rr[i]*(q[0]+offset)+uu[i]*(q[1]+vert)+ff[i]*(q[2]-kick))};
function part(k,x,y,z,ww,h,d,col,rx=0,ry=0,rz=0){let pos=wp([x,y,z]),axes=[[ww,0,0],[0,h,0],[0,0,d]].map(a=>rot(...rot(...a,rx,ry,rz),pitch,0,roll)).map(q=>rr.map((v,i)=>v*q[0]+uu[i]*q[1]+ff[i]*q[2]));(g[k]??=[]).push({key:k,m:[...axes[0],0,...axes[1],0,...axes[2],0,...pos,1],c:rgb(col)})}
const Pn=(...a)=>part('wPaint',...a),Mt=(...a)=>part('wSteel',...a),Pl=(...a)=>part('wPoly',...a),Rb=(...a)=>part('wRubber',...a),Tu=(...a)=>part('wBore',...a),Ri=(...a)=>part('wRing',...a),Sc=(...a)=>part('wScrew',...a),Gl=(...a)=>part('wGlow',...a);const dark=0x333b42,steel=0x8c969e,black=0x22272b,poly=0x343b38,paint=w.legacy?[0x65737b,0x58666c,0x777c60,0x6c5140,0x71808d,0x64717d,0x877a54,0x647a85,0x796d91,0x917057][id]:w.color;
const forearm=Object.hasOwn(FOREARM_VIEW_MODELS,w.id)?FOREARM_VIEW_MODELS[w.id]:null;
let dedicated=false;
if(mount<0&&forearm&&renderer.setWeaponModel){
 // The legacy camera-local forward makes a reflected basis. The GLB instead
 // uses its glTF +Z forward with proper right-handed axes, including for roll.
 const {scale,base}=forearm,pos=wp(base);
 const axes=[[-scale,0,0],[0,scale,0],[0,0,scale]].map(a=>rot(...a,pitch,0,roll))
 .map(q=>rr.map((v,i)=>v*q[0]+uu[i]*q[1]+ff[i]*q[2]));
 dedicated=renderer.setWeaponModel(w.id,[...axes[0],0,...axes[1],0,...axes[2],0,...pos,1]);
}else renderer.setWeaponModel?.(null);
if(mount===BICYCLE){
 offset=0;vert=-.20;pitch=roll=kick=0;
 const teal=0x427e76,chrome=0x70868e;
 Mt(0,-.075,.62,.52,.027,.027,chrome);
 for(const d of [-1,1]){
  Rb(d*.27,-.071,.62,.13,.041,.044,black);
  Mt(d*.245,-.056,.68,.115,.011,.027,steel,0,d*.13,0);
  Mt(d*.052,-.36,.92,.028,.39,.026,teal,-.23,0,0);
 }
 Pn(0,-.23,.60,.054,.33,.10,teal,-.23,0,0);
 Mt(0,-.09,.62,.085,.035,.09,steel);
 Pl(0,-.33,.72,.058,.056,.46,teal,-.37,0,0);
 Ri(0,-.53,1.03,.47,.47,.035,black,0,Math.PI/2,0);
 Sc(0,-.53,1.03,.09,.09,.10,chrome,0,Math.PI/2,0);
 for(let i=0;i<6;i++)Mt(0,-.53,1.03,.007,.40,.006,chrome,P.phase+i*Math.PI/6,0,0);
 Gl(0,-.026,.625,.096,.024,.07,0xd3bd6f);
 return g;
}
if(mount>=0){Pl(0,-.15,.70,.67,.29,.6,0x657e80);for(let s of [-1,1]){Rb(s*.28,.03,.59,.17,.08,.22,black);Mt(s*.20,-.025,.64,.20,.05,.10,steel)}Pn(0,.03,.64,.48,.07,.14,dark);part('wLens',0,.08,.75,.23,.10,.023,0x6eaab5);Gl(0,.085,.736,.08,.025,.006,0x73ecd8);return g}
function screw(x,y,z,s=.015){Sc(x,y,z,s,s,.008,steel,0,Math.PI/2);Pl(x+(x>0?.004:-.004),y,z,.004,s*.70,.002,black)}
function rails(z0,z1,y,wid=.12){Mt(0,y-.012,(z0+z1)/2,wid,.026,z1-z0,dark);let n=Math.ceil((z1-z0)/.034);for(let i=0;i<n;i++)Mt(0,y,z0+(i+.5)*(z1-z0)/n,wid+.015,.018,.016,0x626c72)}
function vents(z0,n,y,width=.10){for(let s of [-1,1])for(let i=0;i<n;i++){let z=z0+i*.050;Pl(s*width,y,z,.008,.028,.027,0x151e22);Mt(s*(width+.003),y-.018,z,.009,.006,.032,0x8b969c)}}
function grip(x,y,z,h=.19,tilt=-.28){Pl(x,y,z,.088,h,.095,poly,tilt);for(let i=0;i<6;i++)Rb(x,y+h*.37-i*h*.145,z+(i-2)*.004,.090,.011,.100,black,tilt)}
function guard(z=.44){Mt(0,-.084,z,.10,.014,.14,dark);Mt(0,-.142,z,.10,.014,.14,dark);Mt(0,-.113,z+.07,.10,.061,.015,dark);Mt(0,-.105,z-.047,.024,.049,.014,steel,.35)}
function magazine(z,y,h,ww=.10,angle=.0){let fall=lower*Math.sin(Math.PI*clamp((progress-.10)/.72,0,1)),cy=y-fall*.31;let cz=z-fall*.07;Pn(0,cy,cz,ww,h,.125,0x475258,angle);for(let j=0;j<4;j++)Mt(0,cy+h*.32-j*h*.21,cz,.103+ww-.10,.009,.129,0x65747a,angle);Rb(0,cy-h*.50,cz,ww+.025,.029,.141,black,angle);if(fall>.38)Mt(0,cy+h*.49,cz,.075,.013,.08,steel,angle);return [0,cy,cz]}
function receiver(z=.59,l=.35,ww=.14){Pn(0,.020,z,ww,.145,l,paint);Mt(0,.092,z,ww*.95,.035,l,steel);Pl(0,-.051,z,ww*.93,.052,l*.96,dark);for(let s of [-1,1]){Mt(s*ww*.51,.025,z, .010,.056,l*.88,dark);for(let j of [-1,1])screw(s*ww*.55,.024,z+j*l*.32,.013);Mt(s*ww*.52,.073,z+.035,.008,.008,l*.70,0x9aa2a2)}Mt(.075,.040,z+.075,.021,.040,.095,0x171d22);Mt(.086,.044,z+.070-fireCycle*.034,.012,.020,.047,steel)}
function stock(z=.22,wid=.12){Pl(0,.020,z,wid,.12,.23,poly);Mt(0,.064,z+.03,wid*.75,.035,.23,dark);Rb(0,.005,z-.12,wid+.01,.18,.038,black);for(let j=0;j<4;j++)Mt(0,.006+j*.030,z-.145,wid,.009,.008,0x505957)}
function irons(zRear,zFront,y=.135){Mt(0,y,zRear,.11,.026,.040,dark);for(let s of [-1,1])Pl(s*.037,y+.020,zRear,.022,.045,.045,black);Mt(0,y,zFront,.065,.025,.038,dark);Mt(0,y+.032,zFront,.012,.045,.013,steel);Gl(0,y+.05,zFront,.013,.008,.01,0xe6f7b7)}
function barrel(z,len,diam=.06,col=steel){Mt(0,.04,z,diam*.96,diam*.96,len,col);Tu(0,.04,z,diam,diam,len,dark);Tu(0,.04,z+len*.47,diam*1.3,diam*1.3,.055,steel);Tu(0,.04,z+len*.53,diam*.82,diam*.82,.014,0x20282c)}
let tip=1.1,tipY=.04,magPos=null,supportZ=.74;
if(dedicated){[tip,tipY]=forearm.flash;}
else if(w.id==='revolver'){
 Pn(0,.007,.48,.115,.115,.28,paint);Mt(0,.08,.56,.10,.039,.26,steel);
 part('wScrew',0,.04,.54,.139,.139,.122,steel);
 barrel(.72,.30,.052);irons(.43,.84,.11);grip(0,-.118,.402,.17,-.31);guard(.49);tip=.89;supportZ=.62;
}
else if(w.id==='p90'){
 Pn(0,.033,.48,.182,.145,.46,paint);Pl(0,-.058,.43,.169,.081,.34,dark);
 Pn(0,.105,.58,.15,.047,.27,steel);barrel(.82,.20,.041);grip(0,-.13,.47,.14,-.36);
 irons(.43,.76,.17);tip=.92;supportZ=.67;
}
else if(w.id==='vector'){
 receiver(.53,.22,.128);Pn(0,-.070,.56,.143,.171,.20,paint);
 stock(.24,.103);barrel(.77,.12,.044);grip(0,-.105,.42,.15,-.13);
 magPos=magazine(.61,-.182,.21,.08,-.22);irons(.46,.67,.143);tip=.86;supportZ=.65;
}
else if(id===0){let slide=fireCycle*.045;Pn(0,.056,.53-slide,.115,.102,.36,paint);Mt(0,.103,.53-slide,.10,.018,.32,steel);Pl(0,-.015,.51,.113,.048,.31,black);Tu(0,.045,.69,.049,.049,.15,steel);Tu(0,.045,.752,.064,.064,.025,dark);for(let s of [-1,1])for(let j=0;j<8;j++)Mt(s*.058,.057,.385+j*.017-slide,.007,.080,.007,dark,0,0,.10);Mt(.059,.062,.545-slide,.009,.044,.092,black);Mt(.064,.060,.55-slide,.010,.019,.044,steel);grip(0,-.145,.425,.215,-.28);guard(.55);magPos=magazine(.423,-.222,.12,.086,-.28);irons(.39-slide,.68-slide,.116);tip=.78;tipY=.045;supportZ=.49;}
else if(id===1){receiver(.56,.30,.139);stock(.235,.104);Pn(0,.028,.79,.134,.115,.25,paint);vents(.70,4,.030,.070);rails(.45,.91,.137,.10);barrel(.98,.24,.046);Tu(0,.04,1.09,.080,.080,.11,black);grip(0,-.13,.45);guard(.56);magPos=magazine(.66,-.176,.25,.091,.12);irons(.45,.89,.16);tip=1.16;supportZ=.84;}
else if(id===2){receiver(.56,.39,.15);stock(.205,.13);Pn(0,.031,.90,.151,.132,.40,paint);rails(.39,1.08,.139,.105);vents(.77,7,.039,.078);barrel(1.20,.31,.051);for(let j=0;j<3;j++)Ri(0,.04,1.12+j*.045,.070,.070,.023,dark);grip(0,-.14,.43);guard(.54);magPos=magazine(.69,-.19,.28,.105,.20);irons(.44,1.07,.163);tip=1.38;supportZ=.94;}
else if(id===3){receiver(.54,.33,.17);stock(.20,.14);Tu(0,.04,1.02,.088,.088,.66,steel);Tu(0,-.055,.94,.077,.077,.57,dark);let pump=lower*.12+fireCycle*.10;Rb(0,-.043,.94-pump,.17,.14,.26,0x705b46);for(let j=0;j<10;j++)Pn(0,-.04,.82+j*.026-pump,.18,.148,.012,0x997651);grip(0,-.15,.43,.20);guard(.55);Mt(0,.102,.54,.16,.028,.28,steel);irons(.43,1.26,.109);tip=1.36;supportZ=.94-pump;}
else if(id===4){receiver(.59,.42,.16);stock(.19,.14);Pn(0,.031,.97,.164,.143,.45,paint);vents(.80,7,.034,.086);rails(.42,1.15,.15,.12);barrel(1.40,.55,.062);Tu(0,.04,1.66,.115,.097,.12,dark);for(let s of [-1,1])for(let j=0;j<3;j++)Pl(s*.059,.04,1.62+j*.033,.010,.032,.015,black);magPos=magazine(.69,-.145,.14,.11,.04);grip(0,-.14,.44);guard(.55);for(let z of [.49,.84]){Mt(0,.193,z,.14,.08,.05,dark);Ri(0,.245,z,.156,.156,.045,steel)}Tu(0,.245,.65,.122,.122,.44,dark);Tu(0,.245,.91,.211,.211,.20,paint);Tu(0,.245,.405,.166,.166,.095,black);part('wLens',0,.245,.365,.131,.131,.009,0x69b5cf);part('wLens',0,.245,1.0,.169,.169,.009,0x8cb8cc);for(let j=0;j<7;j++)Ri(0,.245,.37+j*.010,.171,.171,.007,dark);Sc(0,.33,.65,.08,.10,.055,black,-Math.PI/2);Sc(.084,.245,.65,.073,.073,.08,black,0,Math.PI/2);for(let s of [-1,1])Mt(s*.105,-.067,1.09,.036,.24,.045,steel,.25,0,s*.2);tip=1.72;supportZ=1.02;}
else if(id===5){receiver(.57,.42,.25);Pl(0,-.105,.47,.26,.16,.34,black);for(let s of [-1,1]){Mt(s*.16,.03,.71,.09,.19,.28,steel);for(let j=0;j<5;j++)Rb(s*.17,.03,.61+j*.046,.085,.18,.014,dark)}let spin=gunSpin;for(let j=0;j<6;j++){let a=spin+j*TAU/6,x=Math.cos(a)*.097,y=.04+Math.sin(a)*.097;Tu(x,y,1.12,.045,.045,.66,steel);Tu(x,y,1.44,.061,.061,.085,dark)}for(let z of [.85,1.25,1.42])Ri(0,.04,z,.29,.29,.043,dark);Mt(0,.04,.94,.095,.095,.66,steel);Rb(.19,-.12,.40,.12,.13,.25,black);Rb(-.19,-.10,.77,.12,.13,.22,black);Pn(0,-.22,.55,.31,.17,.28,paint);for(let j=0;j<8;j++)Mt(0,-.20,.44+j*.029,.30,.024,.013,dark);tip=1.49;supportZ=.77;}
else if(id===6){Pn(0,.08,.62,.23,.19,.63,paint);Tu(0,.105,.93,.23,.23,.75,dark);for(let z of [.64,.90,1.16])Ri(0,.105,z,.265,.265,.075,steel);Tu(0,.105,1.34,.28,.28,.11,paint);Tu(0,.105,1.405,.22,.22,.034,black);Mt(0,-.045,.72,.17,.071,.36,steel);grip(0,-.15,.57,.21);guard(.70);Mt(0,.215,.77,.16,.036,.20,dark);irons(.64,1.17,.255);for(let s of [-1,1]){Gl(s*.127,.10,.93,.010,.032,.095,0xe8bc62);for(let i=0;i<4;i++)Mt(s*.14,.10,.78+i*.10,.014,.09,.014,steel)}stock(.24,.15);tip=1.47;tipY=.105;supportZ=.99;}
else if(id===7){receiver(.58,.40,.22);stock(.22,.15);Pn(0,.055,.99,.22,.19,.55,paint);for(let s of [-1,1]){for(let j=0;j<6;j++){Mt(s*.12,.04,.79+j*.083,.041,.18,.053,dark);Gl(s*.143,.04,.79+j*.083,.012,.09,.036,0x54f1ef)}Mt(s*.097,.14,1.12,.07,.055,.50,steel)}Tu(0,.052,1.38,.205,.205,.18,black);Ri(0,.052,1.48,.18,.18,.043,0x8abfc0);part('wLens',0,.052,1.50,.14,.14,.018,0x65e2f2);Gl(0,.052,1.515,.07,.07,.015,0x95ffff);grip(0,-.16,.46);guard(.58);magPos=magazine(.72,-.20,.24,.15,.04);tip=1.54;tipY=.052;supportZ=.99;}
else if(id===8){receiver(.58,.47,.22);stock(.20,.15);for(let s of [-1,1]){Mt(s*.09,.04,1.11,.12,.15,.71,steel);Pn(s*.15,.04,1.10,.055,.19,.69,paint);for(let i=0;i<8;i++){Gl(s*.18,.045,.82+i*.079,.009,.10,.035,0xc5a4ff);Mt(s*.18,.045,.86+i*.079,.014,.14,.016,dark)}Mt(s*.10,.04,1.51,.12,.19,.14,dark)}Gl(0,.04,1.12,.030,.030,.70,0xc9b0ff);Mt(0,.155,.91,.17,.06,.23,dark);for(let z of [.77,1.34])Ri(0,.04,z,.31,.30,.055,steel);grip(0,-.15,.43);guard(.55);magPos=magazine(.68,-.19,.19,.12,.02);tip=1.60;supportZ=1.05;}
else{for(let j=0;j<6;j++){let z=.45+j*.155,scale=1-.055*j;part('wBio',0,.04,z,.27*scale,.21*scale,.22,paint);for(let s of [-1,1]){part('wBio',s*.107*scale,.09,z,.11,.14,.22,0x69554b,0,s*.15);Gl(s*.155*scale,.045,z,.009,.032,.085,0xffbc70);part('wBio',s*.08,.18,z,.05,.09,.15,0xbda489,-.3,0,s*.18)}}part('wBio',0,-.14,.46,.10,.22,.16,0x6d4c3f,-.25);part('wBio',0,-.13,.74,.15,.21,.27,0x614b3d);Tu(0,.04,1.33,.19,.17,.15,0x6e5040);Ri(0,.04,1.42,.18,.15,.045,0xc9a47e);Gl(0,.04,1.445,.08,.07,.019,0xffa960);tip=1.47;supportZ=.87;}
// Gloved hands and sleeves move with weapon; left hand tracks the magazine during reload.
function arm(x,y,z,endx,endy,endz,side){let d=[endx-x,endy-y,endz-z],len=Math.hypot(...d),yaw=Math.atan2(d[0],d[2]),pitch=-Math.atan2(d[1],Math.hypot(d[0],d[2]));part('wCloth',(x+endx)/2,(y+endy)/2,(z+endz)/2,.142,.145,len,0x627064,pitch,yaw);part('wGlove',endx,endy,endz,.105,.102,.153,0x434b43,pitch*.35,yaw*.35,side*.18);for(let j=0;j<4;j++){part('wGlove',endx-side*.043,endy+.025-j*.022,endz+.04,.052,.021,.073,0x4b534b,0,-side*.42);Rb(endx-side*.044,endy+.025-j*.022,endz+.056,.038,.016,.027,0x343e37)}part('wGlove',endx+side*.043,endy+.047,endz+.01,.042,.044,.085,0x535c53,-.3,side*.42)}
if(dedicated){
 arm(.232,-.233,.10,...forearm.wrist,1);
 if(forearm.support)arm(-.38,-.31,.10,...forearm.support,-1);
}else{arm(.30,-.29,.10,.055,-.124,id===5?.44:.43,1);let grab=magPos&&reloading>0?Math.sin(Math.PI*clamp((progress-.06)/.9,0,1)):0;arm(-.38,-.31,.10,lerp(-.085,-.025,grab),lerp(-.075,magPos?magPos[1]-.045:-.13,grab),lerp(supportZ,magPos?magPos[2]:supportZ,grab),-1);}
if(muzzle>0){let a=clamp(muzzle/.085,0,1),scale=.75+a*.48;part('wFlash',0,tipY,tip+.075,.10*scale,.10*scale,.20*scale,id>=7?w.color:0xffdc87);part('wFlash',0,tipY,tip+.14,.035*scale,.035*scale,.35*scale,0xfff7cc);for(let j=0;j<4;j++){let t=j*TAU/4+sim*17;part('wFlash',Math.cos(t)*.055*scale,tipY+Math.sin(t)*.055*scale,tip+.065,.055*scale,.032*scale,.16*scale,0xffbc66,0,0,t)}}return g}

function renderDynamic(cam){let g={};let visual=renderer.creatures;
refreshGrasslandFind();
drawGrasslandFindProps(g);
if(P.x<830&&P.z<700&&P.z>350)for(const p of valleyMeadowMotion(P.x,P.z,sim,cfg.quality)){
 const y=heightAt(p.x,p.z)+p.h;
 for(const side of [-1,1])put(g,'oval',p.x+side*.052,y+.018,p.z,.104,.016,.16,p.color,p.yaw,0,side*p.flap);
}
const around=dist(P,HOME)<180;
renderer.updateResidents?.(residentLife.agents,around);
if(around&&renderer.updateResidents)for(const a of residentLife.agents){
 if(renderer.isResidentReady(a.id)&&dist(P,a)<75)put(g,'shadow',a.x,a.y+.043,a.z,.75,1,.69,0xffffff);
}
visual?.begin();
const drawCreature=(e,dead=false)=>{
 const d=dist(P,e);
 if(!visual?.draw(e,d,sim,dead)){enemyModel(g,e,dead);return;}
 if(!dead)put(g,'shadow',e.x,heightAt(e.x,e.z)+.075,e.z,e.size*1.15,1,e.size*1.15,0xffffff);
};
for(let e of enemies)if(!e.dead&&dist(P,e)<Math.max(630,e.size+350))drawCreature(e);
for(let e of deadBodies)drawCreature(e,true);
visual?.end();for(let p of projectiles)put(g,'oval',p.x,p.y,p.z,p.r*2,p.r*2,p.r*2,p.col);for(let p of particles)put(g,'solid',p.x,p.y,p.z,p.s,p.s,p.s,p.col,sim*4);for(let tr of trails)limb(g,'solid',tr.a,tr.b,tr.width,tr.width,tr.col);renderer.setDynamic(g);renderer.weapon??={};renderer.update(viewWeapon(cam),renderer.weapon,renderer.gl.DYNAMIC_DRAW)}
function project(p,m,w,h,margin=1.15){let [x,y,z]=p,X=m[0]*x+m[4]*y+m[8]*z+m[12],Y=m[1]*x+m[5]*y+m[9]*z+m[13],D=m[3]*x+m[7]*y+m[11]*z+m[15];if(D<=.01)return null;let a=X/D,b=Y/D;if(Math.abs(a)>margin||Math.abs(b)>margin)return null;return[(a*.5+.5)*w,(-b*.5+.5)*h,D]}
function drawGrasslandCue(c,e,m,w,h,s){
  if(!e.aggro||dist(P,e)>48)return;
  const groundPoint=(x,z)=>project([x,heightAt(x,z)+.12,z],m,w,h,3);
  const traceCircle=(x,z,r)=>{
    let connected=false,visible=0;
    c.beginPath();
    for(let i=0;i<=60;i++){
      let a=i/60*TAU,pt=groundPoint(x+Math.cos(a)*r,z+Math.sin(a)*r);
      if(!pt){connected=false;continue}
      visible++;
      if(connected)c.lineTo(pt[0],pt[1]);else c.moveTo(pt[0],pt[1]);
      connected=true;
    }
    return visible===61;
  };
  c.save();
  if(e.wind>0){
    const progress=clamp(1-e.wind/e.windTotal,0,1);
    c.lineWidth=(2+progress*1.5)*s;
    c.strokeStyle=progress>.72?'#ffe1a6':'#ff9e58';
    c.shadowColor='#6e240b';c.shadowBlur=5*s;
    if(e.attackKind==='毒弾'){
      // The line terminates at the locked point; it does not track the player.
      c.beginPath();let previous=false;
      for(let i=0;i<=16;i++){
        const t=i/16,pt=project([lerp(e.x,e.attackX,t),lerp(e.y+e.size*.50,e.attackY,t),lerp(e.z,e.attackZ,t)],m,w,h,3);
        if(!pt){previous=false;continue}
        if(previous)c.lineTo(pt[0],pt[1]);else c.moveTo(pt[0],pt[1]);
        previous=true;
      }
      c.setLineDash([8*s,7*s]);c.stroke();c.setLineDash([]);
      traceCircle(e.attackX,e.attackZ,.65);c.stroke();
    }else{
      if(traceCircle(e.attackX,e.attackZ,e.attackR)){
        c.fillStyle='rgba(255,119,44,'+(.10+progress*.14)+')';c.fill();
      }
      c.stroke();
      traceCircle(e.attackX,e.attackZ,e.attackR*.91);
      c.lineWidth=1.3*s;c.setLineDash([7*s,10*s]);c.stroke();
    }
  }else if(isGrasslandRecovering(e,sim)||e.parts.shell?.broken){
    const recovering=isGrasslandRecovering(e,sim);
    const at=e.parts.shell?.broken?partCenter(e,{...GRASSLAND_CORE,y:GRASSLAND_CORE.y+.12}):[e.x,e.y+e.size*.43,e.z];
    const pt=project(at,m,w,h);
    if(pt){
      const [x,y]=pt, r=9*s;
      c.shadowColor='#101c20';c.shadowBlur=5;
      c.strokeStyle=e.parts.shell?.broken?'#ffba68':'#a2f4d5';c.lineWidth=2*s;
      c.beginPath();c.moveTo(x,y-r);c.lineTo(x+r,y);c.lineTo(x,y+r);c.lineTo(x-r,y);c.closePath();c.stroke();
      if(recovering){
        c.fillStyle='#c9ffeb';c.font='bold '+Math.round(12*s)+'px Meiryo';c.textAlign='center';c.fillText('反撃の隙',x,y-15*s);
        const remain=clamp((e.recoveryUntil-sim)/(e.recoveryUntil-e.recoveryStart),0,1);
        c.fillStyle='#142b23';c.fillRect(x-27*s,y+14*s,54*s,3*s);c.fillStyle='#a2f4d5';c.fillRect(x-27*s,y+14*s,54*remain*s,3*s);
      }
    }
  }
  c.restore();
}
function drawFX(cam){let cv=$('fx'),c=cv.getContext('2d'),w=cv.width,h=cv.height,s=w/innerWidth,x=w/2,y=h/2;c.clearRect(0,0,w,h);if(state==='title')return;let m=multiply(persp(cam.fov,w/h,.06,5200),look(cam.eye,cam.target));if(damageFlash>0){let gr=c.createRadialGradient(x,y,h*.26,x,y,Math.hypot(x,y));gr.addColorStop(0,'rgba(255,0,0,0)');gr.addColorStop(1,`rgba(199,50,28,${damageFlash*.65})`);c.fillStyle=gr;c.fillRect(0,0,w,h)}for(let e of enemies){if(e.dead)continue;let d=dist(P,e);if(isGrasslandColossus(e))drawGrasslandCue(c,e,m,w,h,s);else if(e.wind>0&&e.attackKind!=='毒弾'&&e.attackKind!=='射撃'&&d<Math.max(200,e.size+50)){c.strokeStyle=`rgba(245,162,70,${.5+Math.sin(sim*12)*.25})`;c.lineWidth=2*s;c.beginPath();let prev=false;for(let i=0;i<=48;i++){let a=i/48*TAU,xx=e.attackX+Math.cos(a)*e.attackR,zz=e.attackZ+Math.sin(a)*e.attackR,pt=project([xx,heightAt(xx,zz)+.09,zz],m,w,h,3);if(!pt){prev=false;continue}if(prev)c.lineTo(pt[0],pt[1]);else c.moveTo(pt[0],pt[1]);prev=true}c.stroke()}if(d>Math.max(85,e.size+400)||d<1)continue;let p=project([e.x,e.y+(e.type==='kaiju'||e.type==='dragon'?.95:.65)*e.size+e.flight+.35,e.z],m,w,h);if(!p)continue;let [xx,yy]=p;c.font=`bold ${e.boss?14*s:11*s}px Meiryo`;c.textAlign='center';c.shadowColor='#101c20';c.shadowBlur=4;c.fillStyle=e.boss?'#ffce87':e.lv>S.lv+8?'#ef8a71':'#e3eadc';c.fillText('Lv.'+e.lv+' '+e.name,xx,yy-5*s);c.shadowBlur=0;let b=e.boss?55*s:22*s;c.fillStyle='#182322d9';c.fillRect(xx-b,yy,b*2,4*s);c.fillStyle=e.boss?'#e2ac64':'#c78062';c.fillRect(xx-b,yy,b*2*clamp(e.hp/e.max,0,1),4*s)}
for(let a of floaters){let p=project(a.at,m,w,h);if(!p)continue;c.globalAlpha=Math.min(1,a.life*2);c.fillStyle=a.crit?'#ffce84':'#f5f5e8';c.font=`bold ${a.crit?19*s:14*s}px Arial`;c.textAlign='center';c.shadowColor='#151916';c.shadowBlur=3;c.fillText(a.n,p[0],p[1]-(1-a.life)*18*s);c.shadowBlur=0;c.globalAlpha=1}
drawGrasslandFindHints(c,cam,m,w,h,s);
if(scoped()){let r=Math.min(h*.44,w*.43);c.fillStyle='#03090af9';c.beginPath();c.rect(0,0,w,h);c.arc(x,y,r,0,TAU,true);c.fill('evenodd');c.strokeStyle='#26332e';c.lineWidth=7*s;c.beginPath();c.arc(x,y,r,0,TAU);c.stroke();c.save();c.beginPath();c.arc(x,y,r-5*s,0,TAU);c.clip();c.lineWidth=1.4*s;c.strokeStyle='#25332d';c.beginPath();c.moveTo(x-r,y);c.lineTo(x+r,y);c.moveTo(x,y-r);c.lineTo(x,y+r);for(let i=-5;i<=5;i++){let d=i*r/12;c.moveTo(x-5*s,y+d);c.lineTo(x+5*s,y+d);c.moveTo(x+d,y-5*s);c.lineTo(x+d,y+5*s)}c.stroke();c.restore();c.fillStyle='#e5f1e2';c.font=`bold ${12*s}px Arial`;c.textAlign='center';c.fillText('5× OPTICAL',x,y-r+25*s)}else if(mount<0){let gap=(aim?4:7+Math.min(6,P.speed*.18))*s,l=7*s;c.strokeStyle='#f1f8e8';c.lineWidth=1.6*s;c.shadowColor='#000';c.shadowBlur=3;c.beginPath();c.moveTo(x-gap-l,y);c.lineTo(x-gap,y);c.moveTo(x+gap,y);c.lineTo(x+gap+l,y);c.moveTo(x,y-gap-l);c.lineTo(x,y-gap);c.moveTo(x,y+gap);c.lineTo(x,y+gap+l);c.stroke();c.shadowBlur=0;c.fillStyle='#fff';c.fillRect(x-.7*s,y-.7*s,1.4*s,1.4*s)}if(hitFlash>0){c.strokeStyle=hitFlash>.22?'#f6c072':'#fff';c.lineWidth=2*s;c.beginPath();for(let i of [-1,1])for(let j of [-1,1]){c.moveTo(x+i*5*s,y+j*5*s);c.lineTo(x+i*12*s,y+j*12*s)}c.stroke()}if(reloading>0){let prog=1-reloading/reloadTotal;c.fillStyle='#101b20c9';c.fillRect(x-60*s,y+43*s,120*s,5*s);c.fillStyle='#e8c689';c.fillRect(x-60*s,y+43*s,120*s*prog,5*s);c.font=`bold ${11*s}px Meiryo`;c.textAlign='center';c.fillText('RELOADING',x,y+37*s)}if(deadTimer>0){c.fillStyle='#0c161baf';c.fillRect(0,0,w,h);c.fillStyle='#f0e2c7';c.font=`bold ${30*s}px Meiryo`;c.textAlign='center';c.fillText('拠点へ帰還中… '+Math.ceil(deadTimer),x,y)}if(recall>0){c.fillStyle='#192922cc';c.fillRect(x-90*s,y+75*s,180*s,6*s);c.fillStyle='#b9d4a4';c.fillRect(x-90*s,y+75*s,180*s*(1-recall/2.5),6*s)}}
function radar(){const c=$('radar').getContext('2d'),w=168,s=w/(mount>=0?560:240),tx=x=>w/2+(x-P.x)*s,tz=z=>w/2+(z-P.z)*s,zr=zoneAt(P.x,P.z);c.fillStyle='#192b2a';c.fillRect(0,0,w,w);c.strokeStyle='#6a897338';for(let i=0;i<4;i++){c.beginPath();c.arc(w/2,w/2,20*(i+1),0,TAU);c.stroke()}for(let p of PATHS){if(p.zone!==zr.i&&Math.abs(Z[p.zone].x-P.x)>CELL&&Math.abs(Z[p.zone].z-P.z)>CELL)continue;c.strokeStyle=p.main?'#ccb68b90':'#9b97726b';c.lineWidth=p.main?2:1;c.beginPath();p.points.forEach((q,i)=>i?c.lineTo(tx(q.x),tz(q.z)):c.moveTo(tx(q.x),tz(q.z)));c.stroke()}for(let [u,v] of WORLD_DESIGN[zr.i].poi){let x=tx(zr.x+u),z=tz(zr.z+v);if(x>=0&&z>=0&&x<w&&z<w){c.fillStyle='#edd3a0';c.fillRect(x-2,z-2,4,4)}}for(let ch of activeChunks)for(let b of ch.boxes){if(Math.abs(b.x-P.x)>w/s/2+30||Math.abs(b.z-P.z)>w/s/2+30)continue;c.fillStyle='#82917f65';c.fillRect(tx(b.x-b.w/2),tz(b.z-b.l/2),Math.max(1,b.w*s),Math.max(1,b.l*s))}for(let e of enemies){if(e.dead)continue;let x=tx(e.x),z=tz(e.z);if(x<0||z<0||x>w||z>w)continue;c.fillStyle=e.boss?'#edb96a':'#df846a';c.beginPath();c.arc(x,z,e.boss?4:2.5,0,TAU);c.fill()}let x=tx(zr.x),z=tz(zr.z);c.fillStyle='#add1a3';if(x>=0&&z>=0&&x<w&&z<w)c.fillRect(x-3,z-3,6,6);if(waypoint){let q=Z[waypoint.i],dx=q.x-P.x,dz=q.z-P.z,l=Math.hypot(dx,dz)||1,k=Math.min(s,73/l);c.fillStyle='#e7c78b';c.beginPath();c.arc(w/2+dx*k,w/2+dz*k,4,0,TAU);c.fill()}c.save();c.translate(w/2,w/2);c.rotate(P.yaw);c.fillStyle='#ecf4e5';c.beginPath();c.moveTo(0,-7);c.lineTo(5,5);c.lineTo(0,3);c.lineTo(-5,5);c.closePath();c.fill();c.restore();c.fillStyle='#c9d8c8';c.font='9px Arial';c.fillText('N',w/2-3,10)}
function renderFirstHuntGuide(zr){
 const guide=$('firstHuntGuide'),recipe=WEAPON_BY_ID.get(FIRST_HUNT_WEAPON);
 if(!guide||!recipe)return;
 const step=firstHuntGuide(S,{playing:state==='play',zone:zr.i,nearTown:inTown(P.x,P.z),nearForge:nearForge(),isDead:deadTimer>0},recipe,matName);
 guide.hidden=!step||step.stage==='complete';
 if(!step)return;
 if(step.stage==='complete'){
  S.firstHuntDone=true;
  save();
  notice('新しい武器で再出撃。次は草原の巨角甲虫に挑もう。');
  return;
 }
 const title=$('firstHuntTitle'),detail=$('firstHuntText');
 const head='初狩り '+(step.step+1)+'/3　'+step.title;
 if(title.textContent!==head)title.textContent=head;
 if(detail.textContent!==step.text)detail.textContent=step.text;
}
function hud(){let zr=zoneAt(P.x,P.z);renderFirstHuntGuide(zr);let w=activeWeapon(),max=mount>=0?VEH[mount].speed:footSpeedWithModifiersKmh(1,footDashActive());$('zoneNum').textContent=String(zr.i+1).padStart(2,'0');$('regionName').textContent=zr.name;let landmark=WORLD_DESIGN[zr.i].poi.find(([x,z])=>Math.hypot(P.x-zr.x-x,P.z-zr.z-z)<38);$('regionName').title=WORLD_DESIGN[zr.i].tag+(landmark?' / '+landmark[3]:'');$('zoneLevel').textContent='推奨 Lv.'+zr.min+(zr.max===9999?' 以上':'–'+zr.max)+(S.clears[zr.i]?' / 上位 '+S.clears[zr.i]:'');$('level').textContent='Lv.'+S.lv;$('xpText').textContent=`${Math.floor(S.xp).toLocaleString()} / ${xpNeed().toLocaleString()} XP`;$('xpFill').style.width=clamp(S.xp/xpNeed()*100,0,100)+'%';$('points').textContent=`能力 ${S.sp} / スキル ${S.kp}`;$('hpText').textContent=`${Math.min(Math.ceil(P.hp),maxHP()).toLocaleString()} / ${maxHP().toLocaleString()}`;$('hpFill').style.width=clamp(P.hp/maxHP()*100,0,100)+'%';$('speed').textContent=Math.round(P.speed*3.6);$('moveLabel').textContent=mount>=0?VEH[mount].name:P.ground?'HUNTER / GROUND':'HUNTER / AIRBORNE';$('maxSpeed').textContent='MAX '+max.toFixed(0)+' km/h';$('vehicleHud').textContent=mount>=0?`車体 ${Math.max(0,Math.ceil(vehicleHP))} / ${VEH[mount].hp}　射撃は降車後`:'ジャンプ '+jumpHeight().toFixed(1)+'m';$('playerStats').textContent=`攻撃 ${Math.round(weaponDamage())}　防御 ${Math.round(armorDef())}　討伐 ${S.kills.reduce((a,b)=>a+b,0)}　KIT ${S.items?.med||0}/${S.items?.stim||0}/${S.items?.repair||0}`;$('weaponName').textContent=w.name+(activeWeaponLevel()>1?' +'+(activeWeaponLevel()-1):'');$('ammo').textContent=mount>=0?'—':String(ammo).padStart(2,'0');$('ammoRest').textContent=reloading>0?' / 装填中':' / ∞';$('weaponStats').textContent=`威力 ${Math.round(weaponDamage())}${w.pellets>1?' × '+w.pellets:''}　射程 ${w.range}m`;$('weaponSlots').textContent='1–0・ホイール：選択 ／ 同じ枠・X：使用';renderHotbar();$('fps').textContent=Math.round(fps)+' FPS';let target=rayHit(eye(),direction(),Math.max(w.range,450),false);let t=target.e||lastTarget;if(t?.dead||t&&dist(t,P)>Math.max(400,t.size+200))t=null;if(!t){let q=enemies.filter(e=>e.boss&&e.aggro&&!e.dead).sort((a,b)=>dist(a,P)-dist(b,P))[0];if(q)t=q}if(t){$('target').style.display='block';$('targetType').textContent=t.boss?'COLOSSUS / '+['通常形態','怒り形態','暴走形態','最終形態'][t.stage]:'TARGET';$('targetName').textContent='Lv.'+t.lv+' '+t.name+(t.boss?`（${t.size}m級）`:'');$('targetHp').style.width=clamp(t.hp/t.max*100,0,100)+'%';$('targetHpText').textContent=Math.ceil(t.hp).toLocaleString()+' / '+t.max.toLocaleString();let p=target.e===t?target.p:targetPart,part=t.parts[p];$('targetPart').textContent=t.boss?(p==='core'?'弱点露出：ダメージ ×2.5':part?`${partLabels[p]}　${part.broken?'破壊済み':Math.ceil(part.hp)+' / '+part.max}`:'部位を狙って破壊せよ'):''}else $('target').style.display='none';let need=3+Math.min(12,S.questClaim[zr.i]*2),q=S.quests[zr.i];$('questSmall').textContent=`${zr.name}の討伐依頼 ${Math.min(q,need)}/${need} 体`+(q>=need?' ／ 拠点で報告':'')+(waypoint?`　目標：${Z[waypoint.i].name} ${Math.round(dist(P,Z[waypoint.i]))}m`:'');let danger=enemies.filter(e=>e.wind>0&&e.aggro&&!e.dead&&dist(e,P)<Math.max(45,e.size*.7+50)).sort((a,b)=>dist(a,P)-dist(b,P))[0];let grasslandBoss=enemies.find(e=>isGrasslandColossus(e)&&e.aggro&&!e.dead&&dist(e,P)<48),bossCue=grasslandBoss&&grasslandBattleCue(grasslandBoss,sim),dangerEl=$('danger');if(bossCue&&(bossCue.mode!=='core'||!danger)){dangerEl.dataset.bossCue=bossCue.mode;dangerEl.textContent=bossCue.label}else{delete dangerEl.dataset.bossCue;dangerEl.textContent=danger?`⚠ ${danger.name}：${danger.attackKind} に注意！`:'';}$('hint').style.display=nearBase()||recall>0?'block':'none';$('hint').textContent=recall>0?'拠点転送まで '+recall.toFixed(1)+'秒':'開拓者の町 — 工房・物資店・訓練所・討伐窓口 [I / Tab / J]  /  F 会話  /  G救急 C興奮剤 L修理';radar()}
const TABS=[['stats','能力'],['skills','スキル'],['gear','鍛冶屋'],['inventory','アイテム'],['armor','防具工房'],['vehicle','乗り物'],['shop','物資店'],['materials','保管庫'],['map','世界地図'],['quest','討伐依頼'],['book','図鑑'],['settings','設定'],['debug','デバッグ']];
function button(label,action,disabled=false,primary=false){return `<button data-action="${action}" ${disabled?'disabled':''} class="${primary?'primary':''}">${label}</button>`}
function costHtml(c){let a=Object.entries(c);return a.length?'<div class="cost">'+a.map(([k,v])=>`<span style="color:${(S.mat[k]||0)>=v?'#b8d6aa':'#e7a895'}">${matName(k)} ${(S.mat[k]||0)}/${v}</span>`).join('　')+'</div>':'<div class="cost">所持・初期装備</div>'}
function costUp(item,level,z){let c={shell:Math.ceil(3+level*2),bone:Math.ceil(1+level)};let k='z'+clamp(z,0,9);c[k]=Math.ceil(2+level*1.5);if(level>=5)c.plate=Math.ceil(level/3);return c}
const skillDialog=$('skillDialog');
const debugResetDialog=$('debugResetDialog');
debugResetDialog.querySelector('form').addEventListener('submit',event=>{
 if(event.submitter?.value!=='reset')return;
 event.preventDefault();
 if(state!=='menu'||tab!=='debug'||debugResetPending||!debugResetDialog.open)return;
 // Replace only the active game's save with its canonical starting data.
 // Do not allow the old pagehide callback to write the previous progress back.
 try{localStorage.setItem(SAVE,JSON.stringify(initial()))}catch{
  debugResetDialog.close('cancel');
  $('debugResult').textContent='セーブをリセットできませんでした。元のセーブは変更していません。';
  return;
 }
 debugResetPending=true;
 $('debugResetConfirm').disabled=true;
 if(inWorkspace)parent.postMessage({channel:WORKSPACE_CHANNEL,type:'reset-game'},location.origin);
 else location.reload();
});
let focusedSkill=null;
function skillIconHtml(node,size=36){
 const src=skillIconAssets[node.id];
 return src?`<img class="skill-art" src="${src}" alt="" aria-hidden="true" width="${size}" height="${size}" data-skill-icon="${node.id}" decoding="async">`:`<span class="skill-symbol" aria-hidden="true">${node.icon}</span>`;
}
function skillGridHtml(){
 const linkHtml=SKILL_NODES.map(node=>{
  const prev=node.parent?SKILL_BY_ID.get(node.parent):GRID_ROOT;
  const open=!node.parent||skill(node.parent);
  return `<line class="skill-${node.family} ${open?'unlocked':''}" x1="${prev.x+.5}" y1="${prev.y+.5}" x2="${node.x+.5}" y2="${node.y+.5}"/>`;
 }).join('');
 const nodeHtml=SKILL_NODES.map(node=>{
  const g=skillGate(node,S.skills,S.lv,S.kp);
  const state=g.rank===g.max?'mastered':g.rank?'learned':g.canSpend?'available':'locked';
  const label=g.rank===g.max?'MAX':g.rank?'Lv.'+g.rank:g.canSpend?'習得可能':'未習得';
  return `<button type="button" class="skill-node skill-${node.family} ${state}" style="grid-column:${node.x+1};grid-row:${node.y+1}" data-action="skill-details:${node.id}" aria-haspopup="dialog" aria-label="${node.name}、${label}">
    ${skillIconHtml(node)}<b>${node.name}</b><small>${label}${g.rank>0?` / Lv.${g.max}`:''}</small></button>`;
 }).join('');
 return `<div class="skill-legend" aria-label="スキルの系統">${Object.entries(SKILL_FAMILIES).map(([key,name])=>`<span class="skill-${key}">${name}</span>`).join('')}</div>
 <div class="skill-viewport" aria-label="スキル盤面"><div class="skill-map"><svg class="skill-lines" viewBox="0 0 ${GRID_COLUMNS} ${GRID_ROWS}" preserveAspectRatio="none" aria-hidden="true">${linkHtml}</svg>
 <div class="skill-origin" style="grid-column:${GRID_ROOT.x+1};grid-row:${GRID_ROOT.y+1}"><span class="skill-symbol" aria-hidden="true">✥</span><b>ハンター</b><small>起点</small></div>${nodeHtml}</div></div>`;
}
function showSkillDetails(key){
 const node=SKILL_BY_ID.get(key);if(tab!=='skills'||!node)return;
 const g=skillGate(node,S.skills,S.lv,S.kp);
 const parent=node.parent&&SKILL_BY_ID.get(node.parent);
 focusedSkill=key;
 skillDialog.innerHTML=`<div class="skill-popup-head"><div class="skill-popup-title">${skillIconHtml(node,48)}<div><div class="eyebrow">${SKILL_FAMILIES[node.family]}</div><h3 id="skillDialogTitle">${node.name}</h3><div class="tiny">現在 Lv.${g.rank} ／ 上限 Lv.${g.max}</div></div></div>
 <form method="dialog"><button aria-label="スキル詳細を閉じる" autofocus>閉じる</button></form></div>
 <div class="skill-effects">
 <p><small>現在の効果</small>${skillEffect(node,g.rank)}</p>
 ${g.rank<g.max?`<p><small>次の効果：Lv.${g.rank+1}</small>${skillEffect(node,g.rank+1)}</p>`:''}
 </div>
 <div class="skill-popup-conditions">必要：ハンター Lv.${node.level}${parent?' ＋ '+parent.name+' Lv.1以上':''}<br>未使用スキルポイント：${S.kp}</div>
 ${button(g.rank===g.max?'強化上限':g.rank?`Lv.${g.rank+1} に強化（1 SP）`:'Lv.1 を習得（1 SP）','skill:'+key,!g.canSpend,true)}`;
 if(!skillDialog.open)skillDialog.showModal();
}
skillDialog.addEventListener('close',()=>{
 if(focusedSkill&&tab==='skills')$('panelBody').querySelector(`[data-action="skill-details:${focusedSkill}"]`)?.focus({preventScroll:true});
 focusedSkill=null;
});
let armorMode='inventory',armorTarget='all';
function armorWorkshopAction(action,key,value){
 if(tab!=='armor')return;
 const kit=armorLoadout();
 let changed=false;
 if(action==='armor-view'&&(key==='inventory'||key==='forge')){
  armorMode=key;menuRender();$('panelBody').scrollTop=0;return;
 }
 if(action==='armor-filter'&&(key==='all'||getArmorSlotKind(key))){
  armorTarget=key;menuRender();$('panelBody').scrollTop=0;return;
 }
 if(action==='armor-forge'){
  const item=armorCatalog.get(key),owned=Boolean(kit.owned[key]);
  changed=forgeArmorItem(item,kit,S.lv,nearBase(),spend);
  if(changed)notice(item.name+(owned?' を強化':' を製造'),true);
 }else if(action==='armor-equip')changed=setArmorSlot(armorCatalog,kit,key,value);
 else if(action==='armor-remove')changed=setArmorSlot(armorCatalog,kit,key,null);
 if(changed){syncLegacyArmor();save();menuRender()}
}
function menuTitle(name,sub=''){ $('panelTitle').textContent=name;$('panelSubtitle').textContent=sub}
function menuRender(){ $('tabs').innerHTML=TABS.map(([k,n])=>`<button data-tab="${k}" class="${tab===k?'on':''}">${n}</button>`).join('');let body=$('panelBody'),atBase=nearBase(),baseNotice=atBase?'<div class="notice">拠点の工房を利用できます。敵から得た素材で製造・強化してください。</div>':'<div class="notice">製造・強化は拠点で利用できます。装備の変更はどこでも可能です。 '+button('拠点に帰還','base')+'</div>';if(tab==='stats'){
 menuTitle('ハンター能力',`Lv.${S.lv}　未使用ポイント ${S.sp}　レベル上限なし`);
 let vals={
  atk:weaponDamage().toFixed(2)+' DMG',def:armorDef().toFixed(1)+' DEF',
  hp:maxHP().toLocaleString()+' HP',jump:jumpHeight().toFixed(3)+' m',
  crit:(critChance()*100).toFixed(2)+'%',luck:(luckChance()*100).toFixed(2)+'%',
 };
 body.innerHTML=`<div class="notice">レベルアップごとに能力ポイント${ABILITY_POINTS_PER_LEVEL}・スキルポイント1。徒歩の基本速度：${FOOT_SPEED_KMH} km/h（固定）。</div><div class="cardgrid">${STAT.map(([k,n,d])=>{
  let disabled=availableStatPoints(k,S.stats,S.sp)<1;
  return `<div class="item"><div class="row between"><h3>${n}</h3><span class="pill">振分 ${S.stats[k]}</span></div><div class="statValue">${vals[k]}</div><div class="desc">${d}</div><div class="row">${button('+1','stat:'+k+':1',disabled,true)}${button('+5','stat:'+k+':5',disabled)}${button('全振り','stat:'+k+':all',disabled)}</div></div>`;
 }).join('')}</div>`;
}
else if(tab==='skills'){
 menuTitle('スキルツリー',`未使用スキルポイント ${S.kp} ／ 1レベルにつき1ポイント`);
 body.innerHTML=`<div class="notice">アイコンを押すと詳細が開きます。つながる手前のスキルをLv.1にすると次へ進めます。</div>${skillGridHtml()}`;
}
else if(tab==='gear'){
 menuTitle('鍛冶屋',`${WEAP.length}カテゴリ・${ARSENAL.length}種類 ／ 討伐素材から武器を製造`);
 body.innerHTML=baseNotice+renderWeaponWorkshop({
  categories:WEAP,weapons:ARSENAL,selection:forgeSelection,equipped:S.weaponId,
  owned:S.ownedWeapons,materials:S.mat,level:S.lv,atBase,
  recipe:weaponForgeRecipe,materialName:matName,materialSource:key=>describeForgeMaterialSource(key,Z),reloadTime,art:weaponArtAssets,
 });
}
else if(tab==='inventory'){
 menuTitle('アイテム','武器・消耗品・乗り物とクイックスロット');
 const itemCard=(entry,title,info,enabled)=>`<button type="button" class="item inventory-card ${pickedQuick===entry?'picked':''}" draggable="${enabled}" data-inventory-entry="${entry}" data-action="pick-quick:${entry}" aria-pressed="${pickedQuick===entry}" ${enabled?'':'disabled'}><h3>${title}</h3><span class="desc">${info}</span></button>`;
 const row=(title,cards)=>`<h3 class="inventory-head">${title}</h3><div class="cardgrid">${cards.join('')||'<p class="workshop-note">まだ所持していません。</p>'}</div>`;
 body.innerHTML=`<div class="notice">下の持ち物を10枠へドラッグ。持ち物を押してから枠を押しても登録できます。${pickedQuick?' 登録する品：'+entryLabel(pickedQuick):''}</div>
 <div class="quick-edit" aria-label="クイックスロット">${S.quickSlots.map((value,i)=>`<div class="quick-edit-wrap"><button type="button" class="quick-edit-slot" draggable="${Boolean(value)}" data-slot="${i}" data-action="assign-quick:${i}" title="キー${slotKey(i)}"><span class="quick-num">${i+1}</span><span>${entryLabel(value)}</span></button>${value?button('解除','clear-quick:'+i).replace('<button','<button aria-label="'+(i+1)+'枠を解除"').replace('class=""','class="quick-clear"'):''}</div>`).join('')}</div>
 ${row('武器',ARSENAL.filter(w=>S.ownedWeapons[w.id]).map(w=>itemCard('weapon/'+w.id,w.name,WEAP[w.i].name+' ／ 強化 +'+(S.ownedWeapons[w.id]-1),true)))}
 ${row('消耗品',SHOP.map(a=>itemCard('item/'+a.key,a.name,'所持 '+(S.items[a.key]||0)+'個',(S.items[a.key]||0)>0)))}
 ${row('乗り物',VEHICLE_ORDER.flatMap(i=>S.vehicles[i]?[itemCard('vehicle/'+i,VEH[i].name,VEH[i].speed+' km/h',true)]:[]))}`;
}
else if(tab==='armor'){
 menuTitle('防具工房','防具インベントリ ／ 9か所に装備');
 body.innerHTML=renderArmorWorkshop({catalog:armorCatalog,kit:armorLoadout(),mode:armorMode,
  target:armorTarget,lv:S.lv,atBase,afford,costHtml,button});
}
else if(tab==='vehicle'){menuTitle('乗り物工房','戦闘は徒歩で、長距離移動は車両で。');body.innerHTML=baseNotice+'<div class="notice">停車してV（またはクイックスロット）で乗車。乗車には3秒かかり、移動・被弾で中止します。降車は即時。燃料無制限。Shiftで全速。ジェットはSpaceで上昇、Ctrlで下降。損傷した車両は拠点で無料修理。</div><div class="cardgrid">'+VEHICLE_ORDER.map(i=>[VEH[i],i]).map(([a,i])=>`<div class="item ${S.veh===i&&S.vehicles[i]?'equipped':S.vehicles[i]?'owned':''}"><h3>${a.name}</h3><div class="statValue">${a.speed} km/h</div><div class="desc">耐久 ${a.hp}　必要 Lv.${a.lv}<br>${a.desc}</div>${costHtml(a.cost)}<div class="row">${S.vehicles[i]?button(S.veh===i?'選択中':'選択','vehicle:'+i,S.veh===i,true):button('製造','craft:vehicle:'+i,!atBase||S.lv<a.lv||!afford(a.cost),true)}</div></div>`).join('')+'</div>'}
else if(tab==='shop'){menuTitle('物資店','町で使える携帯アイテムを購入できます。');body.innerHTML=baseNotice+`<div class="notice">購入品は「アイテム」の消耗品へ。クイックスロットに登録して使えます。</div><div class="cardgrid">${SHOP.map(a=>`<div class="item"><h3>${a.name}</h3><div class="statValue">所持 ${(S.items?.[a.key]||0)}</div><div class="desc">${a.desc}</div>${costHtml(a.cost)}<div class="row">${button('購入','buy:'+a.key,!atBase||!afford(a.cost),true)}</div></div>`).join('')}</div>`}
else if(tab==='materials'){menuTitle('素材保管庫','獲得した素材は自動保管。死亡しても失いません。');body.innerHTML='<div class="cardgrid">'+materialIds.map(k=>`<div class="item material-card"><img data-material-icon="${k}" src="./material-icons/${k}.webp" width="56" height="56" alt="" decoding="async" loading="lazy"><h3>${matName(k)}</h3><div class="statValue">${(S.mat[k]||0).toLocaleString()}</div><div class="desc">${k.startsWith('z')?Z[+k.slice(1)].name+'の敵から入手':'敵の討伐・部位破壊で入手'}</div></div>`).join('')+'</div>'}
else if(tab==='map'){menuTitle('世界地図',`4.48km × 1.792km ／ ${S.discovered.length}/10 転送地点発見`);body.innerHTML=`<div class="notice">地域は最初から自由に進入できます。地域中央の転送地点に近づくと転送が可能になります。未発見地域は目標設定で誘導できます。</div>${grasslandFindsMapNote()}<div class="mapGrid"><div><canvas width="900" height="400" id="worldMap"></canvas><div class="tiny">◆ 拠点 / ○ 転送地点 / ▲ ボス / 白 現在地</div></div><div class="regionList">${Z.map(z=>`<div class="item ${S.discovered.includes(z.i)?'owned':''}" style="padding:8px"><div class="row between"><b>${z.i+1}. ${z.name}</b><span class="tiny">Lv.${z.min}〜</span></div><div class="row">${button('目標設定','way:'+z.i)}${button(S.discovered.includes(z.i)?'転送':'未発見','warp:'+z.i,!S.discovered.includes(z.i),true)}</div></div>`).join('')}</div></div>`;worldMap()}
else if(tab==='quest'){menuTitle('討伐掲示板','地域ごとの繰り返し依頼 ／ 拠点で報告');body.innerHTML='<div class="cardgrid">'+Z.map(z=>{let need=3+Math.min(12,S.questClaim[z.i]*2),n=S.quests[z.i],xp=(40+z.min*6)*need;return `<div class="item ${n>=need?'owned':''}"><h3>${z.name}：生物討伐</h3><div class="desc">通常生物を ${need} 体討伐　報酬 ${xp.toLocaleString()} XP / ${z.mat} ×${need}</div><div class="bar xp"><i style="width:${clamp(n/need*100,0,100)}%"></i></div><div class="row between"><span>${Math.min(n,need)} / ${need} 体</span>${button('報告','quest:'+z.i,!atBase||n<need,true)}</div><div class="tiny">巨獣討伐 ${S.clears[z.i]} 回　最速 ${S.best[z.i]?S.best[z.i].toFixed(1)+'秒':'—'}</div></div>`}).join('')+'</div>'}
else if(tab==='book'){menuTitle('モンスター図鑑',`討伐記録 ${Object.keys(S.species).length}/30種　上位個体は討伐ごとに強化`);body.innerHTML=Z.map(z=>`<div class="titleline" style="margin-top:15px"><h3>${z.name}　Lv.${z.min}〜</h3><span class="pill">素材 ${z.mat}</span></div><div class="cardgrid">${z.names.map((n,i)=>{let count=S.species[z.i+'-'+(i===2?'boss':i)]||0;return `<div class="item"><div class="row between"><h3>${n}</h3><span class="pill">${count?'討伐 '+count:'未討伐'}</span></div><div class="desc">${i===2?z.bossSize+'m級 巨獣 / 甲殻・頭・脚'+(['dragon','wasp'].includes(z.bossType)?'・翼':'')+(['dragon','scorpion','lizard','kaiju'].includes(z.bossType)?'・尾':''):'通常生物'}<br>主な素材：${z.mat}${i===2?'・巨獣核・心臓':'・甲殻・牙'}</div></div>`}).join('')}</div>`).join('')}
else if(tab==='settings'){menuTitle('設定・操作','ゲーム設定は即時反映');body.innerHTML=`<div class="settings"><label>マウス感度<input type="range" id="sensInput" min=".2" max="2.8" step=".1" value="${cfg.sens}"><span id="sensValue">${cfg.sens.toFixed(1)}</span></label><label>視野角<input type="range" id="fovInput" min="55" max="100" value="${cfg.fov}"><span id="fovValue">${cfg.fov}°</span></label><label>音量<input type="range" id="volInput" min="0" max="100" value="${Math.round(cfg.volume*100)}"><span id="volValue">${Math.round(cfg.volume*100)}%</span></label><label>乗り物の速度補正<input type="range" id="paceInput" min="40" max="100" step="5" value="${S.pace||100}"><span id="paceValue">${S.pace||100}%</span></label><label>描画品質<select id="qualityInput"><option value="0" ${cfg.quality===0?'selected':''}>軽量</option><option value="1" ${cfg.quality===1?'selected':''}>標準</option><option value="2" ${cfg.quality===2?'selected':''}>高品質</option></select><span></span></label></div><div class="notice">Raw Input対応ブラウザで有効化を試行。動的スパイクフィルターは常時有効。<br>描画：${renderer.backend} ／ 音響：${window.Tone?'Tone.js':'Web Audio 内蔵'}</div><div class="guide">${[['WASD',`移動（徒歩の基本速度 ${FOOT_SPEED_KMH}km/h）`],['Shift','徒歩：地上・空中ダッシュ（習得後）／乗り物：全速'],['Space','ジャンプ／2段ジャンプ後の長押しで滑空（習得後）／ジェット上昇'],['Ctrl','徒歩：精密歩行 / ジェット下降'],['左 / 右クリック','射撃 / 照準'],['R','装填（残弾0で自動）'],['1〜0・ホイール','クイックスロットを選択（10枠目は0）'],['X / 同じ枠を再押下','選んだアイテムを使用'],['E','応急処置（習得後）'],['V','停車して乗車（3秒）／降車'],['B','拠点帰還'],['Tab / K / I','能力 / スキル / アイテム'],['M / J / Esc','地図 / 依頼 / メニュー']].map(([k,d])=>`<div><b>${k}</b>　${d}</div>`).join('')}</div><div class="titleButtons">${button('手動セーブ','save',false,true)}${button('タイトルへ','title')}</div>`;for(let [id,k,fmt] of [['sens','sens',x=>x.toFixed(1)],['fov','fov',x=>x+'°'],['vol','volume',x=>Math.round(x*100)+'%']])$(id+'Input').oninput=e=>{cfg[k]=+e.target.value/(k==='volume'?100:1);$(id+'Value').textContent=fmt(cfg[k]);sound.volume()};$('paceInput').oninput=e=>{S.pace=+e.target.value;$('paceValue').textContent=S.pace+'%';save()};$('qualityInput').onchange=e=>{cfg.quality=+e.target.value;resize();worldDirty=true;updateWorld(true)}}
else if(tab==='debug'){
 menuTitle('デバッグメニュー','開発版専用');
 body.innerHTML=`<div class="notice">ボタンを押すと、現在のセーブに反映されます。</div>
 <div class="cardgrid">
  <div class="item"><h3>レベル</h3><div class="statValue" id="debugLevel">Lv.${S.lv.toLocaleString()}</div><div class="desc">レベル100回分の能力・スキルポイントも付与します。</div>${button('レベル+100','debug:lv100',false,true)}</div>
  <div class="item"><h3>素材</h3><div class="statValue">全${materialIds.length}種類</div><div class="desc">保管庫に各100個追加します。未入手の素材も対象です。</div>${button('素材全種類+100','debug:mat',false,true)}</div>
 </div>
 <p id="debugResult" class="muted" role="status"></p>
 <div class="debug-reset-block">
  <button type="button" class="debug-reset-danger" data-action="debug:resetSave">セーブをリセット</button>
 </div>`
 + (workspaceDebugReturn ? '' : `<div class="row" style="flex-wrap:wrap">${button('建物一覧を開く','inspect:buildings')}${button('Lv.+10','debug:lv10')}${button('全装備・全車両解放','debug:unlock')}${button('全地域転送解放','debug:regions')}${button('HP全回復','debug:heal')}${button('能力・スキル再振分','debug:resetStats')}</div><h3>巨獣の近くへ移動（発見済みにする）</h3><div class="cardgrid">${Z.map(z=>`<div class="item"><h3>${z.names[2]}</h3><div class="desc">${z.name} / ${z.bossSize}m級</div>${button('ボスへ移動','debug:boss:'+z.i)}</div>`).join('')}</div>`)
}}
function worldMap(){let cv=$('worldMap');if(!cv)return;let c=cv.getContext('2d'),w=cv.width,h=cv.height,scale=Math.min((w-20)/W,(h-32)/H),ox=(w-W*scale)/2,oz=(h-H*scale)/2,tx=x=>ox+x*scale,tz=z=>oz+z*scale;c.fillStyle='#101c21';c.fillRect(0,0,w,h);for(let z of Z){let x=tx(z.x-CELL/2),y=tz(z.z-CELL/2),l=CELL*scale,N=25,step=CELL/N;for(let j=0;j<N;j++)for(let i=0;i<N;i++){let wx=z.x-CELL/2+(i+.5)*step,wz=z.z-CELL/2+(j+.5)*step,hh=heightAt(wx,wz),a=surfaceAt(wx,wz,hh),v=Math.min(1.35,.78+Math.max(0,hh)*.005);let col=a.tile===9?[.27,.52,.58]:a.col;c.fillStyle='rgb('+col.map(vv=>Math.round(clamp(vv*v*184,0,255))).join(',')+')';c.fillRect(x+i*l/N,y+j*l/N,l/N+1,l/N+1)}c.strokeStyle='#d1dbba55';c.strokeRect(x,y,l,l)}for(let p of POOLS){c.fillStyle=p.kind==='ice'?'#9dc9db':p.kind==='lava'?'#db6a36':p.kind==='rift'?'#ae6bbf':'#548c99';c.beginPath();c.arc(tx(p.x),tz(p.z),p.r*scale,0,TAU);c.fill()}for(let ch of CHANNELS){if(!ch)continue;let zr=zoneAt(ch.x,ch.z);c.strokeStyle=ch.kind==='lava'?'#b94d30':ch.kind==='rift'?'#ab65c1':ch.kind==='dry'?'#897561':'#608c99';c.lineWidth=2;c.beginPath();for(let j=0;j<=40;j++){let z=zr.z-396+j*19.8;j?c.lineTo(tx(channelX(ch,z)),tz(z)):c.moveTo(tx(channelX(ch,z)),tz(z))}c.stroke()}c.strokeStyle='#638d98';c.lineWidth=1.7;c.beginPath();for(let vz=VALLEY_WATER_START;vz<=VALLEY_WATER_END;vz+=8){const row=valleyWaterRow(vz);if(vz===VALLEY_WATER_START)c.moveTo(tx(row.x),tz(vz));else c.lineTo(tx(row.x),tz(vz));}c.stroke();for(let p of PATHS){c.strokeStyle=p.main?'#e6c99bce':'#d2b79495';c.lineWidth=p.main?1.6:1;c.beginPath();p.points.forEach((q,i)=>i?c.lineTo(tx(q.x),tz(q.z)):c.moveTo(tx(q.x),tz(q.z)));c.stroke()}for(let z of Z){let x=tx(z.x-CELL/2),y=tz(z.z-CELL/2),l=CELL*scale;for(let [u,v] of WORLD_DESIGN[z.i].poi){c.fillStyle='#f8deac';c.strokeStyle='#283132';let a=tx(z.x+u),b=tz(z.z+v);c.fillRect(a-2,b-2,4,4);c.strokeRect(a-2,b-2,4,4)}c.fillStyle='#111e20e0';c.fillRect(x+3,y+3,l-6,32);c.fillStyle='#f2f1e7';c.textAlign='center';c.font='bold 13px Meiryo';c.fillText(z.name,x+l/2,y+16);c.font='10px Meiryo';c.fillText('Lv.'+z.min+'〜',x+l/2,y+28);c.fillStyle='#ffb16c';c.beginPath();c.moveTo(tx(z.x),tz(bossZ(z))-6);c.lineTo(tx(z.x)-5,tz(bossZ(z))+5);c.lineTo(tx(z.x)+5,tz(bossZ(z))+5);c.fill();c.strokeStyle=S.discovered.includes(z.i)?'#f3f5d2':'#24352b';c.lineWidth=2;c.beginPath();c.arc(tx(z.x),tz(z.z),5,0,TAU);c.stroke()}paintGrasslandFindsOnMap(c,tx,tz);c.fillStyle='#d9edc5';c.save();c.translate(tx(HOME.x),tz(HOME.z));c.rotate(Math.PI/4);c.fillRect(-4,-4,8,8);c.restore();if(waypoint){c.strokeStyle='#eace8f';c.setLineDash([5,5]);c.beginPath();c.moveTo(tx(P.x),tz(P.z));c.lineTo(tx(Z[waypoint.i].x),tz(Z[waypoint.i].z));c.stroke();c.setLineDash([])}c.fillStyle='#fff';c.beginPath();c.arc(tx(P.x),tz(P.z),5,0,TAU);c.fill();c.strokeStyle='#152221';c.stroke();c.font='bold 11px Meiryo';c.fillText('現在地',tx(P.x),tz(P.z)+16);c.textAlign='left';c.font='10px Meiryo';c.fillStyle='#cbd9d3';c.fillText('━━ 道路     ■ 名所     ▲ 巨獣     ○ 転送地点',ox,h-5)}
function weaponForgeRecipe(w,n){return n?costUp(w,n,Math.max(0,Math.floor(w.i-2))):w.cost}
function menuAction(a){let [t,k,v]=a.split(':');
if(t==='debug'&&k==='resetSave'){
 if(tab==='debug'&&state==='menu'&&!debugResetPending&&!debugResetDialog.open)debugResetDialog.showModal();
 return;
}
if(t==='debug'&&(k==='lv100'||k==='mat')){
 if(tab!=='debug'||state!=='menu')return;
 let result;
 if(k==='lv100'){
  const prev=S.lv;
  S.lv+=100;S.sp+=ABILITY_POINTS_PER_LEVEL*100;S.kp+=100;P.hp=maxHP();
  $('debugLevel').textContent='Lv.'+S.lv.toLocaleString();
  result=`Lv.${prev.toLocaleString()} → Lv.${S.lv.toLocaleString()}`;
 }else{
  for(const id of materialIds)addMat(id,100);
  result=`全${materialIds.length}種類の素材を各100個追加しました。`;
 }
 $('debugResult').textContent=result+(save()?'':' セーブに保存できませんでした。');
 hud();
 return;
}
if(t.startsWith('armor-')){armorWorkshopAction(t,k,v);return}
// The older one-piece armor actions cannot bypass slot validation.
if(t==='armor'||(t==='craft'&&k==='armor'))return;
if(t==='debug'&&k==='unlock'){
 const kit=armorLoadout();
 for(const item of armorCatalog.values())kit.owned[item.id]??=1;
 syncLegacyArmor();
}
if(t==='skill-details'){showSkillDetails(k);return}
if(t==='play-slot'){selectQuick(Number(k));return}
if(t==='forge-category'||t==='forge-back'||t==='forge-select'||t==='forge-starter'){
 if(tab!=='gear')return;
 const prev=forgeSelection,next=navigateForge(prev,t,k,WEAP,ARSENAL);
 if(next===prev)return;
 forgeSelection=next;menuRender();
 const scope=$('panelBody');
 const focus=t==='forge-back'?`[data-action="forge-category:${prev.category}"]`:t==='forge-category'?'[data-action^="forge-select:"]':`[data-action="forge-select:${next.weapon}"]`;
 scope.querySelector(focus)?.focus({preventScroll:true});
 if((t==='forge-select'||t==='forge-starter')&&matchMedia('(max-width: 560px)').matches)
  $('forge-details').scrollIntoView({block:'nearest'});
 return;
}
if(t==='forge-weapon'){
 const w=WEAPON_BY_ID.get(k);
 if(tab!=='gear'||forgeSelection.weapon!==k||!w||!nearBase()||S.lv<w.lv)return;
 const n=S.ownedWeapons[k]||0,cost=weaponForgeRecipe(w,n);
 if(!spend(cost))return;
 S.ownedWeapons[k]=n+1;if(w.legacy)S.weapons[w.i]=n+1;
 notice(w.name+(n?' を強化':' を製造'),true);
 save();menuRender();return;
}
if(t==='equip-weapon'){selectWeapon(k);menuRender();return}
if(t==='pick-quick'){
 if(tab==='inventory'&&parseSlot(k,S.ownedWeapons,S.vehicles)&&entryCount(k)!==0){pickedQuick=pickedQuick===k?null:k;menuRender()}return;
}
if(t==='assign-quick'||t==='clear-quick'){
 if(tab==='inventory'&&(t==='clear-quick'||pickedQuick)&&setQuickSlot(+k,t==='clear-quick'?null:pickedQuick)){
  pickedQuick=null;menuRender();
 }
 return;
}
if(t==='inspect'&&k==='buildings'){
 if(inWorkspace&&window.parent!==window)window.parent.postMessage({channel:WORKSPACE_CHANNEL,type:'open-buildings'},location.origin);
 else location.assign(new URL('./building-preview.html',location.href));
 return;
}
if(t==='stat'){
 const available=availableStatPoints(k,S.stats,S.sp);
 const n=v==='all'?available:v==='1'||v==='5'?Math.min(available,+v):0;
 if(n>0){const old=maxHP();S.stats[k]+=n;S.sp-=n;P.hp=Math.min(maxHP(),P.hp+maxHP()-old)}
}else if(t==='skill'){
 const node=SKILL_BY_ID.get(k);
 if(!node)return;
 const g=skillGate(node,S.skills,S.lv,S.kp);
 if(!g.canSpend)return;
 S.skills[k]=g.rank+1;S.kp--;if(k==='vital')P.hp=maxHP();
 const scroll=$('panelBody').querySelector('.skill-viewport')?.scrollLeft??0;
 save();menuRender();
 const viewport=$('panelBody').querySelector('.skill-viewport');if(viewport)viewport.scrollLeft=scroll;
 showSkillDetails(k);
 return;
}else if(t==='craft'&&nearBase()){if(k==='weapon')return;let i=+v,arr=k==='armor'?ARM:VEH,items=k==='armor'?S.armor:S.vehicles,a=arr[i],own=items[i];if(a&&S.lv>=a.lv&&(k!=='vehicle'||!own)){let c=own?costUp(a,own,k==='weapon'?Math.min(9,Math.max(0,i-2)):Math.max(0,i-1)):a.cost;if(spend(c)){items[i]=k==='vehicle'?true:own+1;if(k==='armor'&&!own)S.armorSel=i;if(k==='vehicle')S.veh=i;notice(a.name+(own?' を強化':' を製造'),true)}}}else if(t==='armor'&&S.armor[+k])S.armorSel=+k;else if(t==='vehicle'&&S.vehicles[+k]){if(mount>=0)mount=-1;S.veh=+k}else if(t==='way'){waypoint={i:+k};notice(Z[+k].name+' を目標に設定');resume();return}else if(t==='warp'){warpTo(+k);return}else if(t==='base'){goBase();menuRender();return}else if(t==='quest'&&nearBase()){let i=+k,need=3+Math.min(12,S.questClaim[i]*2);if(S.quests[i]>=need){S.quests[i]-=need;S.questClaim[i]++;addMat('z'+i,need);gainXP((40+Z[i].min*6)*need);notice('討伐依頼達成！',true)}}else if(t==='buy'&&nearBase()){let a=SHOP.find(x=>x.key===k);if(a&&spend(a.cost)){S.items??={med:0,stim:0,repair:0};S.items[k]=(S.items[k]||0)+1;notice(a.name+' を購入',true)}}else if(t==='save'){notice(save()?'保存しました':'保存できませんでした')}else if(t==='title'){save();setState('title');return}else if(t==='debug'){if(k==='lv10'){S.lv+=10;S.sp+=ABILITY_POINTS_PER_LEVEL*10;S.kp+=10;P.hp=maxHP()}else if(k==='unlock'){S.weapons=S.weapons.map(x=>Math.max(1,x));for(const w of ARSENAL)S.ownedWeapons[w.id]||=1;S.armor=S.armor.map(x=>Math.max(1,x));S.vehicles=S.vehicles.map(()=>true)}else if(k==='regions')S.discovered=Z.map(z=>z.i);else if(k==='heal')P.hp=maxHP();else if(k==='resetStats'){S.sp+=Object.values(S.stats).reduce((a,b)=>a+b,0);S.kp+=Object.values(S.skills).reduce((a,b)=>a+b,0);S.stats=initial().stats;S.skills={};P.hp=maxHP()}else if(k==='boss'){let zr=Z[+v];if(!S.discovered.includes(zr.i))S.discovered.push(zr.i);P.x=zr.x;let bz=bossZ(zr),zlo=Math.floor(zr.z/CELL)*CELL+8,zhi=zlo+CELL-16,side=zhi-bz>bz-zlo?1:-1;P.z=clamp(bz+side*Math.min(Math.max(22,zr.bossSize*.58+25),Math.max(zhi-bz,bz-zlo)),zlo,zhi);P.y=heightAt(P.x,P.z);P.yaw=side>0?0:Math.PI;P.pitch=clamp(Math.atan2(zr.bossSize*.35-1.66,Math.abs(P.z-bz)),0,1.3);P.vx=P.vz=P.vy=0;mount=-1;updateWorld(true);ensureBosses();save();resume();return}}save();menuRender()}
const slotBody=$('panelBody');
slotBody.addEventListener('dragstart',e=>{
 if(tab!=='inventory'||!e.dataTransfer)return;
 const item=e.target.closest('[data-inventory-entry],[data-slot]');
 const from=item?.dataset.slot;
 const value=from===undefined?item?.dataset.inventoryEntry:S.quickSlots[+from];
 if(!item||!value||item.disabled||entryCount(value)===0){e.preventDefault();return}
 e.dataTransfer.effectAllowed=from===undefined?'copy':'move';
 e.dataTransfer.setData('application/x-colossus-slot',JSON.stringify({entry:value,from:from===undefined?null:+from}));
});
slotBody.addEventListener('dragover',e=>{
 if(tab!=='inventory'||!e.dataTransfer?.types.includes('application/x-colossus-slot'))return;
 const el=e.target.closest('[data-slot]');if(el){e.preventDefault();el.classList.add('drag-over')}
});
slotBody.addEventListener('dragleave',e=>e.target.closest('[data-slot]')?.classList.remove('drag-over'));
slotBody.addEventListener('dragend',()=>slotBody.querySelectorAll('.drag-over').forEach(el=>el.classList.remove('drag-over')));
slotBody.addEventListener('drop',e=>{
 const el=e.target.closest('[data-slot]');if(tab!=='inventory'||!el||!e.dataTransfer)return;
 el.classList.remove('drag-over');
 const data=e.dataTransfer.getData('application/x-colossus-slot');if(!data)return;
 e.preventDefault();
 try{const {entry,from}=JSON.parse(data);
 if(typeof entry==='string'&&setQuickSlot(+el.dataset.slot,entry,from)){pickedQuick=null;menuRender()}
 }catch{}
});
function resize(){renderer.resize(innerWidth,innerHeight,[.58,.80,Math.min(1,devicePixelRatio||1)][cfg.quality]);let c=$('fx');c.width=Math.max(1,Math.round(innerWidth*Math.min(1.5,devicePixelRatio||1)));c.height=Math.max(1,Math.round(innerHeight*Math.min(1.5,devicePixelRatio||1)))}
function clearInput(){cancelMount('inactive');keys={};fire=aim=jumpPending=false;joyX=joyY=0;glideHoldTime=0;gliding=false}
// The embedded playtest can release the mouse without opening Settings.
const inWorkspace=window.parent!==window&&new URLSearchParams(location.search).get('workspace')==='1';
const usesMouse=()=>!matchMedia('(pointer:coarse)').matches;
let startedWorld=false,workspaceDebugReturn=null;
const resumeHint=$('clickResume');
function waitingForMouse(){return inWorkspace&&usesMouse()&&document.pointerLockElement!==C}
function updateResumeHint(){resumeHint.hidden=!(workspaceActive&&state==='play'&&waitingForMouse())}
function lock(){
 if(!usesMouse()||document.pointerLockElement===C)return;
 const ordinary=()=>{try{C.requestPointerLock()?.catch(()=>{})}catch{}};
 if(inWorkspace){
  C.focus({preventScroll:true});
  // Do not spend the click's user activation on an optional raw-input request.
  ordinary();
  return;
 }
 try{C.requestPointerLock({unadjustedMovement:true})?.catch(ordinary)}catch{ordinary()}
}
function setState(s,capture=true){if(s!=='play'){forgeHint.hidden=true;hotbar.hidden=true;const guide=$('firstHuntGuide');if(guide)guide.hidden=true}if(s!=='play'){closeResidentTalk();residentHint.hidden=true;}state=s;$('title').classList.toggle('hidden',s!=='title');$('menu').classList.toggle('hidden',s!=='menu');$('hud').classList.toggle('on',s!=='title');$('touch').classList.toggle('active',s==='play');if(s==='play'){if(capture||!waitingForMouse())sound.start();if(capture)lock()}else{clearInput();if(document.pointerLockElement===C)document.exitPointerLock();sound.pause();if(s==='title'){startedWorld=false;titleInfo()}}updateResumeHint()}
function openMenu(t='stats'){if(t==='gear'&&tab!=='gear')forgeSelection=emptyForgeSelection();if(t!=='skills'&&skillDialog.open)skillDialog.close();if(t!=='debug'&&debugResetDialog.open)debugResetDialog.close('cancel');tab=t;setState('menu');menuRender()}
function resume(){
 if(workspaceDebugReturn){parent.postMessage({channel:WORKSPACE_CHANNEL,type:'close-debug'},location.origin);return}
 setState('play');hud();
}
export function setWorkspaceDebug(enabled){
 if(!inWorkspace||enabled===Boolean(workspaceDebugReturn))return;
 const tabs=$('tabs'),resumeButton=$('resume');
 $('hud').inert=enabled;
 if(enabled){
  workspaceDebugReturn={state,tab,returnLabel:resumeButton.textContent,scroll:$('panelBody').scrollTop};
  tabs.hidden=true;tabs.classList.add('hidden');
  resumeButton.textContent='ゲームへ戻る';
  openMenu('debug');
  $('panelBody').scrollTop=0;
 }else{
  const previous=workspaceDebugReturn;
  workspaceDebugReturn=null;
  if(debugResetDialog.open)debugResetDialog.close('cancel');
  tabs.hidden=false;tabs.classList.remove('hidden');
  resumeButton.textContent=previous.returnLabel;
  if(previous.state==='menu'){openMenu(previous.tab);$('panelBody').scrollTop=previous.scroll;}
  else{setState(previous.state,false);hud();}
 }
}
function titleInfo(){$('saveInfo').textContent=`保存データ：Lv.${S.lv} / 討伐 ${S.kills.reduce((a,b)=>a+b,0)}体 / ${Math.floor(S.play/60)}分`;$('backendInfo').textContent=`描画 ${renderer.backend} / 音響 ${window.Tone?'Tone.js':'Web Audio 内蔵'}`}
function recoverBlockedStart(){
 if(!collision(P.x,P.z,P.y,.35))return;
 // Old saves in the new monument footprint should reopen in town, not at the grasslands camp.
 const byMonument=obstacles.some(b=>b.structure===pioneerMonument.id&&!b.deck&&
   Math.abs(P.x-b.x)<b.w/2+.35&&Math.abs(P.z-b.z)<b.l/2+.35);
 const z=byMonument?HOME:zoneAt(P.x,P.z);
 P.x=z.x;P.z=z.z+4;P.y=heightAt(P.x,P.z);P.vx=P.vz=P.vy=0;updateWorld(true);
}
function start(){startedWorld=true;updateWorld(true);recoverBlockedStart();if(!enemies.length)seedStart();spawnUpdate(2);setState('play');hud();if(readFirstHuntDone(S))notice('開拓者の町を拠点に、次の狩りに出かけよう')}
$('start').onclick=start;$('titleSettings').onclick=()=>openMenu('settings');$('resume').onclick=resume;$('newGame').onclick=()=>{if(!confirm('保存データを削除して最初から開始しますか？'))return;S=initial();storedAmmo.clear();pickedQuick=null;forgeSelection=emptyForgeSelection();enemies=[];activeBoss.clear();deadBodies=[];projectiles=[];lastTarget=null;goBase();seedStart();save();start()};document.addEventListener('click',e=>{let a=e.target.closest('[data-tab]');if(a){openMenu(a.dataset.tab);return}a=e.target.closest('[data-action]');if(a&&!a.disabled)menuAction(a.dataset.action)});
let lastMouse=0,emaMouse=6;function mouseLook(dx,dy,tm){let dt=clamp(tm-lastMouse,1,80);lastMouse=tm;let m=Math.hypot(dx,dy),threshold=Math.max(75,emaMouse*5+dt*3);if(m>Math.max(450,threshold*3))return;if(m>threshold){dx*=threshold/m;dy*=threshold/m;m=threshold}emaMouse=lerp(emaMouse,m,.12);let sensitivity=cfg.sens*.002*(scoped()?.2:aim?.7:1);gunSwayX=clamp(gunSwayX+dx*.015,-1,1);P.yaw+=dx*sensitivity;P.pitch=clamp(P.pitch-dy*sensitivity,-1.50,1.50)}
if(inWorkspace){
 C.tabIndex=-1;
 $('menu').addEventListener('click',e=>{if(e.target===$('menu')&&startedWorld&&state==='menu')resume()});
 C.addEventListener('click',e=>{
  if(e.button===0&&state==='play'&&workspaceActive&&waitingForMouse())lock();
 });
}
document.addEventListener('pointerlockchange',()=>{
 if(state==='play'&&usesMouse()){
  if(document.pointerLockElement!==C){closeResidentTalk();residentHint.hidden=true;clearInput();if(inWorkspace)sound.pause()}
  else if(inWorkspace&&workspaceActive)sound.start();
 }
 updateResumeHint();
});document.addEventListener('mousemove',e=>{if(state==='play'&&!residentPartner&&document.pointerLockElement===C)mouseLook(e.movementX,e.movementY,performance.now())});C.addEventListener('mousedown',e=>{if(state!=='play'||residentPartner)return;if(document.pointerLockElement!==C&&usesMouse()){if(!inWorkspace)lock();return}if(e.button===0)fire=true;if(e.button===2)aim=true});document.addEventListener('mouseup',e=>{if(e.button===0)fire=false;if(e.button===2)aim=false});C.addEventListener('contextmenu',e=>e.preventDefault());C.addEventListener('wheel',e=>{if(state==='play'&&!residentPartner){e.preventDefault();cycleQuick(e.deltaY)}},{passive:false});
const menuKeys={Tab:'stats',KeyK:'skills',KeyI:'inventory',KeyM:'map',KeyJ:'quest',Escape:'settings'};document.addEventListener('keydown',e=>{
 if(debugResetDialog.open)return;
 if(skillDialog.open){if(e.code==='Escape'){e.preventDefault();skillDialog.close()}return}
 if(workspaceDebugReturn){if(e.code==='Escape'){e.preventDefault();if(!e.repeat)resume()}return}
 if(state==='title')return;
 if(residentPartner){
  if(!e.repeat&&(e.code==='KeyF'||e.code==='Escape'))closeResidentTalk();
  e.preventDefault();return;
 }
 if(e.code==='KeyF'&&state==='play'&&!e.repeat){
  if(nearForge()&&mount<0){e.preventDefault();openMenu('gear');return}
  if(openResidentTalk()||openGrasslandFind())e.preventDefault();
  return;
 }

 if(inWorkspace&&e.code==='Escape'&&state==='play'){
  e.preventDefault();
  if(document.pointerLockElement===C)document.exitPointerLock();
  return;
 }
 if(menuKeys[e.code]){e.preventDefault();if(e.repeat)return;if(state==='menu'){if(tab===menuKeys[e.code]||e.code==='Escape')resume();else openMenu(menuKeys[e.code])}else openMenu(menuKeys[e.code]);return}if(state==='play'&&hotkeySlot(e.code)>=0){e.preventDefault();if(!e.repeat)selectQuick(hotkeySlot(e.code));return}if(state==='play'&&e.code==='KeyX'){e.preventDefault();if(!e.repeat)activateQuick(S.quickActive,true);return}if(state!=='play'||waitingForMouse())return;if(['Space','ControlLeft','ControlRight','ArrowUp','ArrowDown'].includes(e.code))e.preventDefault();keys[e.code]=true;if(mountMotionKey(e.code))cancelMount('movement');if(e.repeat)return;if(e.code==='Space')jumpPending=true;else if(e.code==='KeyV')tryMount();else if(e.code==='KeyR')startReload();else if(e.code==='KeyB')beginRecall();else if(e.code==='KeyE')abilityHeal();else if(mount<0&&(e.code==='ShiftLeft'||e.code==='ShiftRight'))abilityDash();else if(e.code==='KeyG')useTownItem('med');else if(e.code==='KeyC')useTownItem('stim');else if(e.code==='KeyL')useTownItem('repair')});document.addEventListener('keyup',e=>{keys[e.code]=false});window.addEventListener('blur',clearInput);window.addEventListener('resize',resize);window.addEventListener('pagehide',save);
let jid=null,touchLook=null;const joy=$('joy');function joyMove(e){let b=joy.getBoundingClientRect(),x=e.clientX-b.left-b.width/2,y=e.clientY-b.top-b.height/2,r=Math.hypot(x,y);if(r>42){x*=42/r;y*=42/r}joyX=x/42;joyY=-y/42;if(Math.hypot(joyX,joyY)>.06)cancelMount('movement');$('stick').style.transform=`translate(${x}px,${y}px)`}joy.onpointerdown=e=>{e.preventDefault();jid=e.pointerId;joy.setPointerCapture(jid);joyMove(e)};joy.onpointermove=e=>{if(jid===e.pointerId)joyMove(e)};joy.onpointerup=joy.onpointercancel=()=>{jid=null;joyX=joyY=0;$('stick').style.transform=''};for(let [id,down,up] of [['fireT',()=>fire=true,()=>fire=false],['aimT',()=>aim=!aim,()=>{}],['jumpT',()=>{cancelMount('movement');jumpPending=true;keys.Space=true},()=>keys.Space=false],['vehicleT',tryMount,()=>{}],['reloadT',startReload,()=>{}]]){$(id).onpointerdown=e=>{e.preventDefault();$(id).setPointerCapture(e.pointerId);down()};$(id).onpointerup=$(id).onpointercancel=up}C.style.touchAction='none';C.addEventListener('pointerdown',e=>{if(state==='play'&&!residentPartner&&e.pointerType==='touch'){touchLook={id:e.pointerId,x:e.clientX,y:e.clientY};C.setPointerCapture(e.pointerId)}});C.addEventListener('pointermove',e=>{if(!residentPartner&&touchLook?.id===e.pointerId){mouseLook((e.clientX-touchLook.x)*1.7,(e.clientY-touchLook.y)*1.7,performance.now());touchLook.x=e.clientX;touchLook.y=e.clientY}});C.addEventListener('pointerup',()=>touchLook=null);C.addEventListener('pointercancel',()=>touchLook=null);
// Fixed-step simulation, rendering and HUD throttling.
resize();updateWorld(true);seedStart();titleInfo();hud();let last=performance.now(),acc=0,hudT=0,frames=0,workspaceActive=true,raf;function frame(t){if(!workspaceActive)return;let dt=clamp((t-last)/1000,.001,.1);last=t;fps=lerp(fps,1/dt,.035);if(state==='play'&&!waitingForMouse()){acc=Math.min(.1,acc+dt);while(acc>=1/60){if(residentPartner)residentLife.update(1/60,P,residentPartner.id);else tick(1/60);acc-=1/60}updateWorld();hudT+=dt;if(hudT>.12){hud();hudT=0}}else acc=0;refreshResidentTalk();if(state==='play'||frames%3===0){let z=zoneAt(P.x,P.z),target=BIOME_ATMOS[z.i];ENV.sky=ENV.sky.map((v,i)=>lerp(v,target[i],Math.min(1,dt*1.9)));ENV.fog=lerp(ENV.fog,[.03,.16,.08,.12,.09,.12,.19,.22,.25,.19][z.i],Math.min(1,dt*2));ENV.light=ENV.light.map((v,i)=>lerp(v,z.i>=6?[.95,.81,.78][i]:z.i===1?[.85,.92,.85][i]:[1,1,1][i],Math.min(1,dt*2)));let cam=camera();renderDynamic(cam);renderer.render(cam);drawFX(cam)}frames++;raf=requestAnimationFrame(frame)}raf=requestAnimationFrame(frame);

// Suspend the whole simulation without changing the battle, menus or save format.
export function setWorkspaceActive(active){
 if(active===workspaceActive)return;
 workspaceActive=active;
 updateResumeHint();
 if(!active){
  closeResidentTalk();residentHint.hidden=true;cancelAnimationFrame(raf);acc=0;clearInput();jid=null;touchLook=null;$('stick').style.transform='';
  if(document.pointerLockElement===C)document.exitPointerLock();
  sound.pause();
  if(sound.ready)window.Tone.getContext().rawContext.suspend().catch(()=>{});
 }else{
  last=performance.now();acc=0;resize();
  if(state==='play'&&!waitingForMouse())sound.start();
  raf=requestAnimationFrame(frame);
 }
}
// Read-only runtime diagnostics for troubleshooting.
window.CH_TEST={aim:()=>{const h=rayHit(eye(),direction(),activeWeapon().range);return {id:h.e?.id,zone:h.e?.zone,index:h.e?.index,distance:h.t,part:h.p}},snapshot:()=>({workspaceActive,sim,frames,state,mouseCaptured:document.pointerLockElement===C,mobility:{dashActive:footDashActive(),dashCooldown:dashCD,gliding,glideHoldTime},level:S.lv,xp:S.xp,sp:S.sp,kp:S.kp,speed:walkMax(),vehicle:mount,vehicleSpeed:mount>=0?VEH[mount].speed:0,mountRemaining:mountAttempt?.remaining??0,mountVehicle:mountAttempt?.id??null,player:{...P},region:zoneAt(P.x,P.z).i,ammo,reloading,enemyCount:enemies.filter(e=>!e.dead).length,backend:renderer.backend,residentDialogue:residentPartner?.id??null,residents:residentLife.agents.map(a=>({id:a.id,x:a.x,y:a.y,z:a.z,yaw:a.yaw,pace:a.pace,stride:a.stride,ready:renderer.isResidentReady?.(a.id)??false})),creatures:renderer.creatures?.snapshot(),creatureCandidates:enemies.filter(e=>!e.dead).map(e=>({id:e.id,zone:e.zone,boss:e.boss,index:e.index,x:e.x,y:e.y,z:e.z,yaw:e.yaw,size:e.size,hp:e.hp,wind:e.wind,parts:e.parts})),world:{width:W,height:H},pace:S.pace||100,mapRevision:S.mapRevision,terrainFeatures:{paths:PATHS.length,landmarks:WORLD_DESIGN.reduce((n,d)=>n+d.poi.length,0),bridges:CHANNELS.filter(Boolean).length,pools:POOLS.length},weaponTriangles:Object.entries(viewWeapon(camera())).reduce((n,[k,a])=>n+(GEO[k]?.length||0)/33*a.length,0)})};


// Loaded for side effects by the Babylon.js entry.
export {};
