// Development snapshots from the actual authored game, without launching a game/save.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {mkdirSync,writeFileSync} from "node:fs";
import {join} from "node:path";
import {deflateSync} from "node:zlib";
import {pioneerMonument,townFallbackShape} from "../src/world/pioneer-town.js";
import {VALLEY_BRIDGE} from "../src/world/grassland-valley.ts";
import {source,world} from "./read_world_geometry.mjs";
import {readFileSync} from "node:fs";

const dest=process.argv[2]??"dist-workspace/maps";
const plan=readFileSync(new URL("../src/world/pioneer-town.js",import.meta.url));
const {CELL,W,H,CHUNK,Z,HOME,bossZ,WORLD_DESIGN,CHANNELS,POOLS,GEO,heightAt,surfaceAt,hash,generateChunk}=world;
assert.equal(Z.length,10);assert.equal(W*H,Z.length*CELL*CELL);
const S=672, stride=11;
const sheets=Array.from({length:Z.length},()=>[]);
const buildings=Array(Z.length).fill(0);
const zoneIndex=(x,z)=>z<CELL?Math.floor(x/CELL):9-Math.floor(x/CELL);
const tiny=new Set(["blades","slat","glow","glass"]);
for(let cz=0;cz<Math.ceil(H/CHUNK);cz++)for(let cx=0;cx<Math.ceil(W/CHUNK);cx++){
  const chunk=generateChunk(cx,cz);
  for(const [rawType,items] of Object.entries(chunk.far)){
    if(rawType.startsWith('town-building:'))continue;
    const type=townFallbackShape(rawType);
    // Residents are small game-only GLBs, not landmarks or terrain.
    if(type.startsWith("pioneer-npc:"))continue;
    assert(GEO[type],"Missing static geometry: "+type);
    if(tiny.has(type))continue;
    for(const item of items){
      const x=item.m[12],z=item.m[14];
      if(x<0||z<0||x>=W||z>=H)continue;
      const region=zoneIndex(x,z);
      sheets[region].push(type===rawType?item:{...item,key:type});
      if(type==="building"||type==="roof"||["townHip","townTin","townLean","townSaw"].includes(type))buildings[region]++;
    }
  }
}
assert(buildings[0]>=11&&buildings[2]>100&&buildings[3]>65,buildings.join());
mkdirSync(dest,{recursive:true});
const table=Uint32Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=(n>>>1)^((n&1)?0xedb88320:0);return n>>>0});
function png(width,height,rgb){
  const chunk=(tag,data)=>{
    const out=Buffer.alloc(12+data.length);
    out.writeUInt32BE(data.length);out.write(tag,4);data.copy(out,8);
    let crc=0xffffffff;
    for(let i=4;i<out.length-4;i++)crc=(crc>>>8)^table[(crc^out[i])&255];
    out.writeUInt32BE((crc^0xffffffff)>>>0,out.length-4);return out;
  };
  const info=Buffer.alloc(13);info.writeUInt32BE(width);info.writeUInt32BE(height,4);info[8]=8;info[9]=2;
  const rows=Buffer.alloc(height*(1+width*3));
  // PNG "Sub" filter preserves exact pixels while shrinking continuous terrain.
  for(let j=0;j<height;j++){
    const r=j*(1+width*3),inRow=j*width*3;rows[r]=1;
    for(let i=0;i<width*3;i++)rows[r+1+i]=(rgb[inRow+i]-(i>2?rgb[inRow+i-3]:0))&255;
  }
  return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk("IHDR",info),chunk("IDAT",deflateSync(rows,{level:8})),chunk("IEND",Buffer.alloc(0))]);
}
const terrainBase={
  0:[137,150,96],1:[76,78,73],2:[150,154,138],8:[208,175,116],
  9:[53,112,132],10:[133,121,115],11:[217,233,232],13:[150,91,122]
};
const fluids={water:[54,116,136],acid:[104,128,62],ice:[139,187,199],lava:[231,96,36],rift:[155,91,195]};
const set=(a,i,r,g,b)=>{a[i*3]=r;a[i*3+1]=g;a[i*3+2]=b};
const range=(v,a,b)=>Math.max(a,Math.min(b,v));
const baseRGB=(n)=>[(n>>>16)&255,(n>>>8)&255,n&255];
const darkening=.78;
const overview=Buffer.alloc(5*218*2*218*3);
const regions=[];
for(const region of Z){
  const x0=region.x-CELL/2,z0=region.z-CELL/2,step=CELL/S,factor=S/CELL;
  const height=new Float32Array((S+2)*(S+2)),rgb=new Uint8ClampedArray(S*S*3),depth=new Float32Array(S*S);
  const shadow=new Float32Array(S*S).fill(-1e5),topMaterial=new Uint8Array(S*S);
  for(let j=-1;j<=S;j++)for(let i=-1;i<=S;i++){
    height[(j+1)*(S+2)+(i+1)]=heightAt(range(x0+(i+.5)*step,0,W-.0001),range(z0+(j+.5)*step,0,H-.0001));
  }
  let lower=Infinity,upper=-Infinity;
  for(let j=0;j<S;j++)for(let i=0;i<S;i++){
    const index=j*S+i,k=(j+1)*(S+2)+i+1,x=x0+(i+.5)*step,z=z0+(j+.5)*step;
    const h=height[k];depth[index]=h;lower=Math.min(h,lower);upper=Math.max(h,upper);
    const dx=(height[k+1]-height[k-1])/(step*2),dz=(height[k+S+2]-height[k-(S+2)])/(step*2);
    const ny=1/Math.hypot(dx,1,dz),dir=(.78+.58*dx+.46*dz)*ny;
    const sample=surfaceAt(x,z,h,ny,true);
    const base=terrainBase[sample.tile]??terrainBase[10];
    const grain=(hash(i,j,741+region.i)-.5)*.027, tint=.82+.29*range(dir,-.23,1.14)+grain;
    let colors=base.map((b,j)=>b*range(sample.col[j],.35,1.35)*tint);
    if(sample.tile===9||sample.tile===13){
      const kind=region.i===0&&sample.tile===9?"water":CHANNELS[region.i]?.kind;
      if(kind&&fluids[kind])colors=fluids[kind].map(c=>c*(.96+grain*4));
      topMaterial[index]=2;
    }
    set(rgb,index,...colors);
  }
  function raster(ax,az,ay,bx,bz,by,cx,cz,cy,cast,col,li,material){
    const area=(bx-ax)*(cz-az)-(bz-az)*(cx-ax);
    if(Math.abs(area)<1e-4)return;
    const xu=range(Math.ceil(Math.min(ax,bx,cx)-.5),0,S), xv=range(Math.floor(Math.max(ax,bx,cx)-.5),-1,S-1);
    const zu=range(Math.ceil(Math.min(az,bz,cz)-.5),0,S), zv=range(Math.floor(Math.max(az,bz,cz)-.5),-1,S-1);
    const ayBy=by-ay,ayCy=cy-ay;
    for(let j=zu;j<=zv;j++)for(let i=xu;i<=xv;i++){
      const x=i+.5-ax,z=j+.5-az;
      const u=(x*(cz-az)-z*(cx-ax))/area, v=((bx-ax)*z-(bz-az)*x)/area;
      if(u< -1e-6||v< -1e-6||u+v>1.000001)continue;
      const h=ay+u*ayBy+v*ayCy,k=j*S+i;
      if(cast){if(h>shadow[k])shadow[k]=h;}
      else if(h>=depth[k]){
        depth[k]=h;topMaterial[k]=material;
        set(rgb,k,col[0]*li,col[1]*li,col[2]*li);
      }
    }
  }
  function drawMesh(item){
    const m=item.m,a=GEO[item.key],key=item.key;
    const liquid=key==="ice"||key==="lake"||key==="energy";
    // Colors retain the authored material tint. Higher elevations win by real Y.
    const color=liquid?(key==="ice"?fluids.ice:key==="lake"?(item.c[0]<.8?fluids.acid:fluids.water):
                         item.c[1]<.35?fluids.lava:fluids.rift):item.c.map(v=>v*223);
    const lScale=(key==="roof"?.93:key==="leaf"||key==="pine"?.82:1);
    for(let v=0;v<a.length;v+=stride*3){
      const q=[];
      for(let u=v;u<v+stride*3;u+=stride){
        const x=a[u],y=a[u+1],z=a[u+2];
        q.push(((m[0]*x+m[4]*y+m[8]*z+m[12])-x0)*factor,
                (m[1]*x+m[5]*y+m[9]*z+m[13]),
               ((m[2]*x+m[6]*y+m[10]*z+m[14])-z0)*factor);
      }
      const [ax,ay,az,bx,by,bz,cx,cy,cz]=q;
      const u=(bx-ax)/factor,vv=(bz-az)/factor,w=by-ay;
      const d=(cx-ax)/factor,e=(cz-az)/factor,f=cy-ay;
      let nx=w*e-vv*f,ny=vv*d-u*e,nz=u*f-w*d;
      const l=Math.hypot(nx,ny,nz)||1;if(ny<0){nx=-nx;ny=-ny;nz=-nz;}
      const lit=lScale*(.75+.24*range((-.48*nx+.80*ny-.35*nz)/l,-.3,1));
      // Flat water/ice surfaces are the authored pool tops, not shadow casters.
      if(!liquid)raster(ax+ay*.57*factor,az+ay*.42*factor,ay,bx+by*.57*factor,bz+by*.42*factor,by,
        cx+cy*.57*factor,cz+cy*.42*factor,cy,true,color,lit,0);
      raster(ax,az,ay,bx,bz,by,cx,cz,cy,false,color,liquid?.96:lit,liquid?2:1);
    }
  }
  for(const item of sheets[region.i])drawMesh(item);
  for(let j=0;j<S;j++)for(let i=0;i<S;i++){
    const k=j*S+i,y=depth[k],x=Math.floor(i+y*.57*factor),z=Math.floor(j+y*.42*factor);
    if(topMaterial[k]!==2&&x>=0&&z>=0&&x<S&&z<S&&shadow[z*S+x]>y+(topMaterial[k]===1?2.2:1.4)){
      rgb[3*k]*=darkening;rgb[3*k+1]*=darkening;rgb[3*k+2]*=(darkening+.03);
    }
  }
  const file=String(region.i+1).padStart(2,"0")+".png";
  writeFileSync(join(dest,file),png(S,S,rgb));
  for(let j=0;j<218;j++)for(let i=0;i<218;i++){
    const k=(Math.floor(j*(S/218))*S+Math.floor(i*(S/218)))*3;
    const h=((Math.floor(region.z/CELL)*218+j)*1090+Math.floor(region.x/CELL)*218+i)*3;
    overview[h]=rgb[k];overview[h+1]=rgb[k+1];overview[h+2]=rgb[k+2];
  }
  const points=WORLD_DESIGN[region.i].poi.map(([x,z,kind,label])=>({x:x+region.x,z:z+region.z,kind,label,type:"landmark"}));
  points.unshift({x:region.x,z:region.z,kind:"camp",label:"前線拠点",type:"camp"},{x:region.x,z:bossZ(region),kind:"boss",label:region.names[2],type:"boss"});
  if(region.i===0)points.unshift(
    {...HOME,kind:"town",label:"開拓者の町",type:"camp"},
    {x:HOME.x+pioneerMonument.x,z:HOME.z+pioneerMonument.z,kind:pioneerMonument.id,label:pioneerMonument.label,type:"landmark"}
  );
  for(const p of points)assert(p.x>=x0&&p.x<x0+CELL&&p.z>=z0&&p.z<z0+CELL,p.label);
  const channel=CHANNELS[region.i];
  if(region.i===0)points.push({x:VALLEY_BRIDGE.x,z:VALLEY_BRIDGE.z,kind:"bridge",label:"風渡りの石橋",type:"landmark"});
  else if(channel)points.push({x:channel.x,z:channel.z,kind:"bridge",label:"橋",type:"landmark"});
  const surface=POOLS.find(p=>p.zone===region.i)?.kind??null;
  regions.push({id:region.i,name:region.name,tag:WORLD_DESIGN[region.i].tag,file,x:x0,z:z0,
    minLevel:region.min,maxLevel:region.max,accent:"#"+baseRGB(region.ground).map(i=>i.toString(16).padStart(2,"0")).join(""),
    minHeight:Math.floor(lower),maxHeight:Math.ceil(upper),points,objects:sheets[region.i].length,buildings:buildings[region.i],surface});
  console.log(String(region.i+1).padStart(2,"0"),region.name,sheets[region.i].length+" static meshes",Math.floor(lower)+" / "+Math.ceil(upper)+" m");
}
writeFileSync(join(dest,"world.png"),png(1090,436,overview));
writeFileSync(join(dest,"design.json"),JSON.stringify({schema:1,width:W,height:H,cell:CELL,pixels:S,
  sourceHash:createHash("sha256").update(source).update(plan).update(readFileSync(new URL("../src/world/grassland-valley.ts",import.meta.url))).digest("hex"),regions}));
