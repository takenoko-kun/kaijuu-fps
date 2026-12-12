// First grassland valley. All coordinates and collision dimensions are in metres.
// No player state or rendering dependencies; the game and map atlas share these data.
type Point = {x:number; z:number};
type Pair = readonly [number, number];
type Vec = [number, number, number];
type Add = (kind:string,x:number,y:number,z:number,w:number,h:number,l:number,color:number,yaw?:number,pitch?:number,roll?:number,nearOnly?:boolean)=>void;
type Seg = (kind:string,a:Vec,b:Vec,width:number,color:number,nearOnly?:boolean,depth?:number)=>void;
type Solid = (x:number,z:number,w:number,l:number,y:number,h:number,flags?:{deck?:boolean})=>void;
type Height = (x:number,z:number)=>number;
export const VALLEY_BRIDGE = {x:350,z:448,left:331,right:369,halfWidth:3.9,deckY:4.4} as const;
export const VALLEY_GATE = {x:273,z:448} as const;
export const VALLEY_RUIN = {x:399,z:395} as const;
export const VALLEY_TOWER = {x:406,z:510} as const;
export const VALLEY_WATER_START = 193;
export const VALLEY_WATER_END = 775;
export const VALLEY_WATER_STEP = 4;
const B=VALLEY_BRIDGE;
const unit = (n:number)=>Math.max(0,Math.min(1,n));
const ease = (n:number)=>{const t=unit(n);return t*t*(3-2*t);};
const mix = (a:number,b:number,t:number)=>a+(b-a)*t;
const wave = (u:number)=>Math.sin(u);
function bump(x:number,z:number,cx:number,cz:number,xr:number,zr:number,weight:number) {
  const d=((x-cx)/xr)**2+((z-cz)/zr)**2;
  return d>16?0:weight*Math.exp(-d*1.45);
}
export function valleyWaterRow(z:number){
  if(z<VALLEY_WATER_START||z>VALLEY_WATER_END)return null;
  const t=z-B.z;
  const x=B.x+24*wave(t/60)+11*wave(t/27)+5*wave(t/97);
  const fade=ease((z-VALLEY_WATER_START)/32)*ease((VALLEY_WATER_END-z)/38);
  const marsh=bump(0,z,0,734,1,25,6.5);
  const halfW=(6.6+1.30*wave(t/32)+.85*wave(t/15)+marsh)*fade;
  // A slight downstream grade; no discontinuity at chunk seams.
  const y=1.05-(z-VALLEY_WATER_START)*.0035;
  return {x,z,halfW,fade,y};
}
export function valleyWaterAt(x:number,z:number){
  const row=valleyWaterRow(z);
  return row&&row.halfW>0&&Math.abs(x-row.x)<row.halfW ? {kind:'water' as const,y:row.y} : null;
}
export function valleyOnBridge(x:number,z:number,padding=0){
  return x>=B.left-padding&&x<=B.right+padding&&Math.abs(z-B.z)<=B.halfWidth+padding;
}
export function valleyUnderBridge(x:number,z:number){
  return x>B.left+1&&x<B.right-1&&Math.abs(z-B.z)<B.halfWidth+.45;
}
export function valleyRoadHeight(x:number,z:number,y:number){
  const out=Math.max(B.left-x,0,x-B.right);
  const influence=(1-ease((Math.abs(z-B.z)-B.halfWidth)/4.5))*(1-ease(out/23));
  return mix(y,B.deckY,influence);
}
export function valleyTerrain(x:number,z:number,y:number){
  const row=valleyWaterRow(z);
  // Low rocky shelves frame the open meadow. High ground goes beside the
  // route, not across it. The bridge approach and two branch grades stay walkable.
  y+=bump(x,z,307,389,32,26,6.4)+bump(x,z,298,503,26,32,7.6)
      +bump(x,z,400,391,31,30,5.4)+bump(x,z,407,518,39,33,10.0)
      +bump(x,z,485,501,79,38,8.1)+bump(x,z,528,418,54,29,9.6)
      +bump(x,z,771,538,58,32,8.5);
  if(!row||row.halfW<.01||Math.abs(x-row.x)>row.halfW+13) return y;
  const d=Math.abs(x-row.x);
  const cut=row.y-1.65+.98*ease(d/row.halfW)+1.20*ease((d-row.halfW)/3.4);
  return mix(y,cut,(1-ease((d-row.halfW-1.8)/11.2))*row.fade);
}
export function valleyAtBank(x:number,z:number,padding=0){
  const row=valleyWaterRow(z);
  return !!row&&row.halfW>1.3&&Math.abs(x-row.x)<=row.halfW+padding;
}
export function valleyLayout(center:Point,home:Point) {
  const p=(pts:readonly Pair[])=>pts.map(([x,z])=>[x-center.x,z-center.z]);
  // The four cell border junctions and the camp stay fixed; no new map borders.
  const routes=pairs(
    [[448,448],[469,408],[467,369],[475,324],[505,263],[473,171],[448,0]],
    [[448,448],[463,445],[480,447],[504,469],[550,464],[607,421],[665,421],[731,444],[791,467],[850,462],[896,448]],
    [[448,448],[466,445],[480,448],[492,479],[500,513],[490,562],[500,633],[444,719],[448,896]],
    [[0,448],[48,445],[88,449],[home.x,home.z],[267,448],[280,448],[299,458],[315,456],[327,448],[331,448],[343,448],[357,448],[369,448],[379,448],[393,450],[415,445],[448,448]],
    [[379,448],[383,430],[394,416],[408,405],[414,393],[407,386]],
    [[393,450],[390,468],[398,486],[410,495],[414,502]],
    [[448,448],[466,445],[480,448],[502,474],[536,492],[579,539],[608,593],[625,652],[666,696]],
    [[279,448],[269,480],[257,504],[240,523],[220,544]],
  );
  return routes.map(p);
}
function pairs(...v:readonly Pair[][]) {return v;}
export function valleyPOI(center:Point){
  const row=(p:Point,type:string,name:string)=>[p.x-center.x,p.z-center.z,type,name];
  return [row(VALLEY_RUIN,'ruin','風化した石の遺跡'),row(VALLEY_TOWER,'outpost','狩人の見張り台')];
}
export function valleyAvoidAutoSpur(u:number,v:number,center:Point){
  const x=u+center.x,z=v+center.z;
  return (x<425&&z>195&&z<777) || (Math.abs(x-VALLEY_RUIN.x)<.01&&Math.abs(z-VALLEY_RUIN.z)<.01)
    || (Math.abs(x-VALLEY_TOWER.x)<.01&&Math.abs(z-VALLEY_TOWER.z)<.01);
}

export function buildValleyBridge(add:Add,seg:Seg,solid:Solid,heightAt:Height) {
  const W=B.right-B.left, X=(B.left+B.right)/2, H=B.deckY, z=B.z, span=10.6;
  const stone=[0xa6987b,0x8e8671,0x998e77,0xb1a384,0x837b68];
  // Thin continuous stone deck. Its floor and parapets are actual game colliders.
  add('brick',X,H-.23,z,W,.46,B.halfWidth*2,0xa39479);
  solid(X,z,W,B.halfWidth*2,H-.46,.46,{deck:true});
  for(let s of [-1,1]){
    const zz=z+s*(B.halfWidth-.25);
    add('brick',X,H+.26,zz,W,.52,.50,0x91836c);
    add('concrete',X,H+.57,zz,W+.10,.13,.66,0xae9d7d);
    solid(X,zz,W,.48,H,.62);
    for(let j=0;j<=W/2;j++){
      const x=B.left+j*2;
      add('brick',x,H+.28,zz,.16,.48,.52,stone[j%stone.length],0,0,0,true);
      if(j%5===0) add('brick',x,H+.40,zz,.67,.8,.70,stone[(j+2)%stone.length]);
    }
    for(let j=0;j<16;j++){
      const a=-1+j/8,b=a+1/8;
      const point=(t:number):Vec=>[B.x+span*t,H-.67-4.40*t*t,zz-s*.19];
      seg('brick',point(a),point(b),.87,stone[(j+s+5)%stone.length],false,.82);
      if(j>0&&j<15){
        const xm=(a+b)*.5,y=point(xm)[1]+.13, fill=Math.max(.04,H-.52-y);
        add('brick',B.x+xm*span,y+fill/2,zz-s*.19,span/8+.08,fill,.67,stone[(j+1)%5]);
      }
    }
  }
  for(let s of [-1,1]){
    const x=B.x+s*(span+2.45), y=Math.min(-.8,heightAt(x,z)-.4);
    add('brick',x,(y+H-.42)/2,z,4.8,H-.42-y,7.3,0x918468);
    for(let k=0;k<4;k++) add('brick',x,H-.58-k*.58,z+s*(3.72-k*.10),4.8,.28,.24,stone[k],0,0,0,true);
  }
  // Narrow irregular paver joints and wheel wear are decorative, not steps.
  for(let i=0;i<27;i++){
    const x=B.left+.7+i*(W-1.4)/26;
    add('concrete',x,H+.012,z,.028,.022,B.halfWidth*2-.62,0x796d58,0,0,0,true);
    for(let s of [-1,1])add('concrete',x,H+.02,z+s*1.31,1.29,.025,.29,stone[(i+s+5)%5],0,0,0,true);
  }
}
export function buildValleyLandmark(kind:'gate'|'ruin'|'tower',add:Add,seg:Seg,solid:Solid,heightAt:Height) {
  const p=kind==='gate'?VALLEY_GATE:kind==='ruin'?VALLEY_RUIN:VALLEY_TOWER;
  const ground=(dx=0,dz=0)=>heightAt(p.x+dx,p.z+dz);
  const base=ground();
  const put=(k:string,dx:number,y:number,dz:number,w:number,h:number,l:number,col:number,ry=0,rx=0,rz=0,near=false)=>
    add(k,p.x+dx,y,p.z+dz,w,h,l,col,ry,rx,rz,near);
  const stone=[0xa9a188,0x92907a,0x827e6b,0xb4a890,0x788473];
  if(kind==='gate'){
    for(const s of [-1,1]){
      const z=s*5.05,y=ground(0,z);
      put('brick',0,y+.52,z,1.45,1.06,1.45,stone[1]);
      put('wood',0,y+2.43,z,.62,4.72,.71,0x725941,0,0,s*.036);
      put('glow',.28,y+2.92,z-s*.32,.21,.30,.19,0xe7b360,0,0,0,true);
      solid(p.x,p.z+z,1.45,1.45,y,4.65);
    }
    put('wood',0,base+5.00,0,.65,.55,11.7,0x755c45);
    put('townTin',0,base+5.48,0,1.68,.94,12.12,0x777c6c);
    put('slat',.37,base+3.95,-4.13,.055,1.38,1.30,0x9d543d,0,0,-.10);
    return;
  }
  if(kind==='ruin'){
    // Broken U-shaped wall, open on the east and west for the cache and its path.
    for(let i=0;i<8;i++){
      const x=-13+i*1.82,z=4+Math.sin(i*.6)*1.2,y=ground(x,z),h=.63+Math.abs(Math.sin(i*1.61))*2.20;
      put('brick',x,y+h/2,z,1.96,h,1.20,stone[i%5],Math.sin(i*.55)*.07);
      solid(p.x+x,p.z+z,1.82,1.12,y,h);
      if(i%2===0)put('rubble',x+.48,y+.13,z-1.11,1.36,.36,.95,stone[(i+2)%5],i*.6,0,0,true);
    }
    const x=-4.3,z=-2.35;
    for(let s of [-1,1]){
      const xx=x+s*3.0,y=ground(xx,z);
      for(let j=0;j<4;j++)put('brick',xx,y+.48+j*.88,z,1.47,.90,1.28,stone[(j+s+5)%5]);
      solid(p.x+xx,p.z+z,1.36,1.18,y,3.55);
    }
    const cy=Math.max(ground(x-3,z),ground(x+3,z))+3.42;
    for(let j=0;j<11;j++){
      const a=j/11*Math.PI,b=(j+1)/11*Math.PI;
      const pt=(t:number):Vec=>[p.x+x+Math.cos(t)*2.99,cy+Math.sin(t)*2.84,p.z+z];
      seg('brick',pt(a),pt(b),.92,stone[j%5],false,1.3);
    }
    for(let j=0;j<7;j++){
      const x=-13+Math.sin(j*1.93)*5.45,z=3+Math.cos(j*2.06)*4.0,y=ground(x,z);
      put('rubble',x,y+.32,z,1.3+j*.14,.7,1.16,stone[j%5],j*.85,0,.19,true);
      if(j%2===0)put('bush',x,y+.42,z,1.43,.73,1.17,0x748d47,j);
    }
    return;
  }
  // Raised timber watchtower, stone footings, outdoor observation ledge.
  const deck=base+7.1,frame=2.14;
  for(let a of [-1,1])for(let b of [-1,1]){
    const x=a*frame,z=b*frame,y=ground(x,z);
    put('brick',x,y+.66,z,1.12,1.33,1.12,stone[(a+b+5)%5]);
    put('wood',x,(y+deck+1.20)/2,z,.48,deck+1.2-y,.48,0x735a3f);
    solid(p.x+x,p.z+z,.94,.94,y,deck-y);
  }
  for(let s of [-1,1]){
    const y1=ground(-frame,s*frame)+1.15,y2=ground(frame,s*frame)+1.15;
    seg('wood',[p.x-frame,y1,p.z+s*frame],[p.x+frame,deck-.55,p.z+s*frame],.30,0x907452);
    seg('wood',[p.x+frame,y2,p.z+s*frame],[p.x-frame,deck-.55,p.z+s*frame],.30,0x8a6c4b);
    put('wood',s*2.68,deck+.93,0,.14,.18,5.48,0x7c6346);
    put('wood',0,deck+.93,s*2.68,5.48,.18,.14,0x7c6346);
    for(const k of [-2,-1,0,1,2])put('wood',k,deck+.52,s*2.68,.10,.94,.13,0x997f5f,0,0,0,true);
  }
  put('wood',0,deck-.20,0,5.46,.39,5.46,0xa38a63);
  put('wood',0,deck+2.47,0,5.2,.27,5.2,0x706045);
  put('townHip',0,deck+3.00,0,6.42,1.43,6.10,0x897463);
  put('wood',-.9,deck+4.27,.70,.10,2.5,.10,0x87755a);
  put('slat',.07,deck+4.75,.70,1.94,.49,.10,0x9f5642,0,0,-.18);
  put('glow',2.59,deck+.55,1.84,.25,.41,.25,0xf1ba62,0,0,0,true);
}
export function valleyPlantings(cx:number,cz:number,chunk:number){
  const list:{x:number;z:number;v:number;kind:'stone'|'reed'|'flower'|'tree'|'shelf'}[]=[];
  const include=(x:number,z:number)=>Math.floor(x/chunk)===cx&&Math.floor(z/chunk)===cz;
  for(let j=0;j<77;j++){
    const z=212+j*7.12;
    const row=valleyWaterRow(z);
    if(!row||row.halfW<2||Math.abs(z-B.z)<14)continue;
    for(const side of [-1,1]){
      const r=(1+wave(j*17.2+side*2.06))/2;
      const x=row.x+side*(row.halfW+1.10+r*4.63);
      if(include(x,z))list.push({x,z,v:r,kind:j%7===0?'tree':j%4===0?'stone':'reed'});
      const xf=x+side*(2.3+r*3.6),zf=z+.9+1.1*r;
      if(j%2===0&&include(xf,zf))list.push({x:xf,z:zf,v:1-r,kind:'flower'});
    }
  }
  for(const [x,z] of [[286,430],[288,480],[312,421],[316,498],[388,414],[414,365],[425,525],[478,485],[508,450],[538,428],[565,490],[626,448],[652,402],[699,464],[748,420],[795,489]]){
    if(include(x,z))list.push({x,z,v:(1+wave(x*.13))/2,kind:'tree'});
  }
  // Distinct silhouettes at each sightline: shady bends, stony banks,
  // an open lookout and a denser tree line at the forest approach.
  const pockets:readonly (readonly [number,number,number,number,number,'tree'|'shelf'|'flower'])[]=[
    [289,428,12,10,7,'tree'],[304,479,16,11,8,'shelf'],[314,417,12,10,6,'shelf'],
    [383,372,13,19,9,'tree'],[421,419,8,7,5,'flower'],[432,530,21,13,7,'shelf'],
    [483,487,15,12,5,'flower'],[544,443,22,14,11,'tree'],[601,446,13,14,7,'shelf'],
    [662,389,28,13,11,'tree'],[737,421,21,11,11,'tree'],[774,492,28,15,12,'tree'],[848,488,31,16,18,'tree'],
  ];
  for(const [x,z,rx,rz,n,kind] of pockets)for(let j=0;j<n;j++){
    const t=j*2.39996+x*.14,r=Math.sqrt((j+.3)/n);
    const a=x+Math.cos(t)*rx*r,b=z+Math.sin(t)*rz*r;
    if(include(a,b))list.push({x:a,z:b,v:.18+.76*Math.abs(wave(j*6.07+z)),kind});
  }
  return list;
}

const MEADOW_MOTION = [[289,422],[313,478],[391,414],[416,479],[500,481],[579,445],[733,426],[811,478]] as const;
export function valleyMeadowMotion(x:number,z:number,t:number,quality:number){
  const result:{x:number;z:number;h:number;flap:number;yaw:number;color:number}[]=[];
  for(const [i,[ax,az]] of MEADOW_MOTION.entries()){
    if(Math.abs(x-ax)>20||Math.abs(z-az)>20)continue;
    for(let j=0;j<(quality>0?3:1);j++){
      const a=t*(.63+j*.13)+i*6.17+j*2.4;
      result.push({x:ax+Math.sin(a)*2.42+Math.sin(a*2.21)*.47,
        z:az+Math.cos(a*.81)*1.96+Math.cos(a*1.38)*.63,
        h:1.04+Math.sin(a*2.7)*.39,flap:Math.sin(t*(16.3+j*2.7)+i)*.94,
        yaw:a+1.08,color:[0xe5c57e,0xd6d2ac,0xb88b57][j]});
    }
  }
  return result;
}
