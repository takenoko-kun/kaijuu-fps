import { WEAPON_CATEGORIES } from '../src/game/weapon-categories.ts';
/** Render thumbnails of the existing in-game cosmetic models only. No gameplay. */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { buildWeaponCatalog } from '../src/game/weapon-workshop.ts';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const src=fs.readFileSync(path.join(root,'src/legacy/runtime.js'),'utf8');
function between(a,b){
  const start=src.indexOf(a), stop=src.indexOf(b,start);
  if(start<0||stop<=start)throw Error('Missing expected game art source section');
  return src.slice(start,stop);
}
const setup=`
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),lerp=(a,b,t)=>a+(b-a)*t,TAU=Math.PI*2,GEO={};
const norm=a=>{const l=Math.hypot(...a)||1;return a.map(x=>x/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const rgb=s=>Array.isArray(s)?s:[((s>>16)&255)/255,((s>>8)&255)/255,(s&255)/255];
const scoped=()=>false,deadTimer=0,BICYCLE=4,mount=-1,reloading=0,reloadTotal=1,gunAimBlend=0,gunSwayX=0,recoil=0,shootTimer=0,gunSpin=0;
const P={speed:0,ground:true,phase:0}, S={weapon:active.i}, activeWeapon=()=>active, rate=()=>active.rate;
`;
const extract=new Function('active',setup+between('class MeshData{','function boxGeo(')+between('function weaponBevel(','function viewWeapon(')+
 between('function viewWeapon(','// Gloved hands and sleeves')+'return g}\n return [GEO,viewWeapon({eye:[0,0,0],target:[0,0,1]})]');
const products=buildWeaponCatalog(WEAPON_CATEGORIES).map(active=>{
  const [geo,group]=extract(active);
  const triangles=[];
  for(const [key,instances] of Object.entries(group)){
    const verts=geo[key];
    if(!verts)throw Error('Missing geometry '+key);
    for(const {m,c} of instances)for(let i=0;i<verts.length;i+=33){
      const p=[i,i+11,i+22].map(j=>{
        const [x,y,z]=verts.subarray(j,j+3);
        return [x*m[0]+y*m[4]+z*m[8]+m[12], x*m[1]+y*m[5]+z*m[9]+m[13],x*m[2]+y*m[6]+z*m[10]+m[14]];
      });
      triangles.push([p,c,key==='wGlow'||key==='wLens']);
    }
  }
  return {id:active.id,triangles};
});
const dest=path.join(root,'src/game/forge-art');
fs.mkdirSync(dest,{recursive:true});
const result=spawnSync('python3',[path.join(root,'tools/render_forge_raster.py'),dest],{input:JSON.stringify(products),encoding:'utf8',maxBuffer:16*1024*1024});
if(result.error||result.status!==0)throw Error(result.stderr||String(result.error));
process.stdout.write(result.stdout);
const art=products.map(({id})=>`  "${id}": new URL("./forge-art/${id}.webp?no-inline", import.meta.url).href,`).join('\n');
fs.writeFileSync(path.join(root,'src/game/weapon-art-assets.ts'),'// Baked cosmetic thumbnails derived from existing game models.\nexport const weaponArtAssets: Readonly<Record<string,string>> = {\n'+art+'\n};\n');
