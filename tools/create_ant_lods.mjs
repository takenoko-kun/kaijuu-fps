import fs from 'node:fs';
import path from 'node:path';
import {MeshoptSimplifier as meshopt} from 'meshoptimizer';

const [src, out] = process.argv.slice(2);
if (!src || !out) throw new Error('Usage: node ant-lod-candidate.mjs MASTER.glb OUTPUT_DIR');
await meshopt.ready;
if (!meshopt.supported) throw new Error('Meshopt needs WebAssembly');

const raw=fs.readFileSync(src), jsonEnd=20+raw.readUInt32LE(12);
if(raw.toString('utf8',0,4)!=='glTF' || raw.readUInt32LE(4)!==2 || raw.readUInt32LE(8)!==raw.length || raw.toString('utf8',16,20)!=='JSON' || raw.toString('utf8',jsonEnd+4,jsonEnd+8)!=='BIN\0' || jsonEnd+8+raw.readUInt32LE(jsonEnd)!==raw.length) throw new Error('Unexpected GLB container');
const source=JSON.parse(raw.toString('utf8',20,jsonEnd));
const binary=raw.subarray(jsonEnd+8);
const clips=['Idle','Walk','Run','Attack','Hit','Death'];
if(source.extras?.id!=='green_soldier_ant' || source.nodes?.length!==28 || source.skins?.length || JSON.stringify(source.animations.map(a=>a.name))!==JSON.stringify(clips)) throw new Error('Source does not match the rigid articulated Green Soldier Ant master');
const component={5123:2,5125:4,5126:4}, components={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
function bytesOf(view) {
 const v=source.bufferViews[view];
 if(v.buffer!==0 || v.byteStride) throw new Error('Unexpected source view layout');
 return binary.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);
}
function dataOf(i) {
 const a=source.accessors[i], c=component[a.componentType], w=components[a.type];
 if(!c || !w || a.sparse) throw new Error('Unexpected source accessor '+i);
 const b=bytesOf(a.bufferView).subarray(a.byteOffset||0);
 const arr=a.componentType===5126?new Float32Array(a.count*w):new Uint32Array(a.count*w);
 const fn=a.componentType===5126?'readFloatLE':a.componentType===5123?'readUInt16LE':'readUInt32LE';
 for(let j=0;j<arr.length;j++)arr[j]=b[fn](j*c);
 return arr;
}
const entries=source.meshes.flatMap((m,mesh)=>m.primitives.map((p,primitive)=>{
 if(p.mode!==undefined && p.mode!==4)throw new Error('Not triangles');
 const pos=dataOf(p.attributes.POSITION), normals=dataOf(p.attributes.NORMAL), uv=dataOf(p.attributes.TEXCOORD_0), color=dataOf(p.attributes.COLOR_0), ind=dataOf(p.indices);
 let area=0;
 for(let i=0;i<ind.length;i+=3){
  const a=ind[i]*3,b=ind[i+1]*3,c=ind[i+2]*3;
  let x=pos[b]-pos[a],y=pos[b+1]-pos[a+1],z=pos[b+2]-pos[a+2];
  let u=pos[c]-pos[a],v=pos[c+1]-pos[a+1],w=pos[c+2]-pos[a+2];
  area+=Math.hypot(y*w-z*v,z*u-x*w,x*v-y*u)/2;
 }
 const attrs=new Float32Array(pos.length/3*5);
 for(let i=0;i<pos.length/3;i++) { attrs.set(normals.subarray(i*3,i*3+3),i*5); attrs.set(uv.subarray(i*2,i*2+2),i*5+3);}
 return {mesh,primitive,material:p.material,pos,normals,uv,color,ind,area,attrs};
}));
function choose(target) {
 return source.meshes.flatMap((_m,id)=>{
  const all=entries.filter(e=>e.mesh===id);
  if (target>=4000) return all;
  const node=source.nodes.find(n=>n.mesh===id).name;
  const byArea=all.toSorted((a,b)=>b.area-a.area);
  const material=node.includes('Antenna')?7:node.includes('Mandible')?3:node.includes('Tarsus')?4:node.includes('Tibia')?2:0;
  const main=all.find(e=>e.material===material)||byArea[0];
  const eye=node==='Head_Rig'?all.find(e=>e.material===5):undefined;
  return [...new Set(target===400?[main,eye].filter(Boolean):[main,...byArea.slice(0,2),eye].filter(Boolean))];
 });
}
function budget(kept,target){
 const min=target===400?6:target===1500?10:16;
 let remain=target-kept.length*min;
 const weights=kept.map(e=> Math.pow(e.area,.62)); const sum=weights.reduce((a,b)=>a+b,0);
 const shares=weights.map((w,i)=>{const extra=w/sum*remain;return {i,num:min+Math.floor(extra),left:extra%1};});
 for(const e of shares.toSorted((a,b)=>b.left-a.left).slice(0,target-shares.reduce((s,e)=>s+e.num,0)))e.num++;
 return shares.map(e=>e.num);
}
function simplify(e,n,target){
 let [ix,err]=meshopt.simplifyWithAttributes(e.ind,e.pos,3,e.attrs,5,target===4000?[.1,.1,.1,.12,.12]:[.05,.05,.05,.04,.04],null,n*3,1,['Permissive','Prune']);
 if(ix.length>n*3) {
  const [alt,altErr]=meshopt.simplifySloppy(e.ind,e.pos,3,null,n*3,1);
  if(alt.length>=Math.min(12,n*3) && (ix.length>Math.ceil(n*1.1)*3 || Math.abs(alt.length-n*3)<Math.abs(ix.length-n*3))) {ix=alt;err=altErr;}
 }
 if(ix.length<3 || !Number.isFinite(err)) throw new Error('Simplification removed mesh '+e.mesh+'/'+e.primitive);
 return [ix,err];
}
function pack(target) {
 const g=structuredClone(source), bufs=[];
 g.bufferViews=[];g.accessors=[];
 const kept=choose(target), assigned=budget(kept,target);
 let offset=0,nTris=0,nVerts=0,worst=0;
 function append(bytes, opts={}) {
  const pad=(-offset)&3;
  if(pad)bufs.push(Buffer.alloc(pad));
  offset+=pad; const v=g.bufferViews.length;
  g.bufferViews.push({...opts,buffer:0,byteOffset:offset,byteLength:bytes.length});
  bufs.push(bytes);offset+=bytes.length; return v;
 }
 const savedView=new Map(), savedAcc=new Map();
 function copyView(i){
  if(!savedView.has(i))savedView.set(i,append(bytesOf(i)));
  return savedView.get(i);
 }
 function copyAcc(i){
  if(!savedAcc.has(i)){
   const a=source.accessors[i];savedAcc.set(i,g.accessors.length);
   g.accessors.push({...a,bufferView:copyView(a.bufferView)});
  }
  return savedAcc.get(i);
 }
 for(const a of g.animations)for(const s of a.samplers){s.input=copyAcc(s.input);s.output=copyAcc(s.output);}
 for(let i=0;i<g.images.length;i++)g.images[i].bufferView=copyView(g.images[i].bufferView);
 function put(arr,type,target,includeBounds=false){
  const w=components[type],buf=Buffer.alloc(arr.byteLength),isFloat=arr instanceof Float32Array;
  for(let i=0;i<arr.length;i++){if(isFloat)buf.writeFloatLE(arr[i],i*4);else buf.writeUInt16LE(arr[i],i*2);}
  const a={bufferView:append(buf,{target}),componentType:isFloat?5126:5123,count:arr.length/w,type};
  if(includeBounds){
   a.min=Array(w).fill(Infinity);a.max=Array(w).fill(-Infinity);
   for(let i=0;i<arr.length;i++){const k=i%w;a.min[k]=Math.min(a.min[k],arr[i]);a.max[k]=Math.max(a.max[k],arr[i]);}
  }
  const i=g.accessors.length;g.accessors.push(a);return i;
 }
 for(const m of g.meshes)m.primitives=[];
 for(let j=0;j<kept.length;j++){
  const e=kept[j];const [ix,error]=simplify(e,assigned[j],target);
  const remap=new Map(), old=[];
  const idx=Uint16Array.from(ix,v=>{if(!remap.has(v)){remap.set(v,old.length);old.push(v);}return remap.get(v);});
  const subset=(f,w)=>Float32Array.from(old.flatMap(v=>Array.from(f.subarray(v*w,v*w+w))));
  g.meshes[e.mesh].primitives.push({material:e.material,indices:put(idx,'SCALAR',34963),attributes:{
   POSITION:put(subset(e.pos,3),'VEC3',34962,true),NORMAL:put(subset(e.normals,3),'VEC3',34962),TEXCOORD_0:put(subset(e.uv,2),'VEC2',34962),COLOR_0:put(subset(e.color,3),'VEC3',34962)
  }});
  nTris+=idx.length/3;nVerts+=old.length;worst=Math.max(worst,error);
 }
 if(g.meshes.some(m=>!m.primitives.length))throw new Error('A joint has no visible geometry');
 g.extras={...g.extras,triangles:nTris,vertices:nVerts,guideTarget:target,stage:'animated LOD candidate'};
 bufs.push(Buffer.alloc((-offset)&3));const bin=Buffer.concat(bufs);
 g.buffers=[{byteLength:bin.length}];
 let jb=Buffer.from(JSON.stringify(g));jb=Buffer.concat([jb,Buffer.alloc((-jb.length)&3,0x20)]);
 const header=Buffer.alloc(20),bh=Buffer.alloc(8);
 header.write('glTF');header.writeUInt32LE(2,4);header.writeUInt32LE(28+jb.length+bin.length,8);header.writeUInt32LE(jb.length,12);header.write('JSON',16);
 bh.writeUInt32LE(bin.length);bh.write('BIN\0',4);
 const file=path.join(out,'green_soldier_ant_'+target+'.glb');
 fs.writeFileSync(file,Buffer.concat([header,jb,bh,bin]),{flag:'wx'});
 console.log(JSON.stringify({target,nTris,nVerts,primitives:kept.length,worstError:worst,bytes:fs.statSync(file).size,nodes:g.nodes.length,clips:g.animations.map(a=>a.name)}));
}
fs.mkdirSync(out,{recursive:true});
for(const target of [4000,1500,400])pack(target);
