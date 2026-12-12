import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {compileFunction} from 'node:vm';
import ts from 'typescript';
import {source,world} from './read_world_geometry.mjs';
import * as finds from '../src/world/grassland-discoveries.ts';

const {Z, WORLD_DESIGN, CHUNK, heightAt, pathInfo, generateChunk}=world;
const spots=finds.resolveGrasslandFinds(Z[0],WORLD_DESIGN[0].poi);
assert.deepEqual(spots.map(({name,x,z})=>({name,x,z})),[
 {name:'風化した石の遺跡',x:407,z:387},
 {name:'狩人の見張り台',x:412,z:503},
]);
assert.deepEqual(finds.resolveGrasslandFinds(Z[0],[[0,0,'ruin','草原の見張り門']]),[]);

const [cache,lookout]=spots;
const result=finds.markGrasslandFind(undefined,cache);
assert.deepEqual(result,{records:{ruinCache:true},reward:{id:'z0',count:1}});
assert.equal(finds.markGrasslandFind(JSON.parse(JSON.stringify(result.records)),cache),null);
assert.deepEqual(finds.markGrasslandFind(result.records,lookout),{records:{ruinCache:true,lookout:true},reward:null});
assert.equal(finds.grasslandFindWasMade({ruinCache:1},cache.id),false);
assert.equal(finds.grasslandFindWasMade(Object.create({ruinCache:true}),cache.id),false);
assert.equal(finds.nearbyGrasslandFind(spots,{x:cache.x+4.01,z:cache.z}),undefined);
assert.equal(finds.nearbyGrasslandFind(spots,{x:cache.x+4,z:cache.z})?.id,'ruinCache');

const ast=ts.createSourceFile('runtime.js',source,ts.ScriptTarget.Latest,true,ts.ScriptKind.JS);
const names=['collision','rayBox','grasslandClearSight','grasslandFindTarget','refreshGrasslandFind','openGrasslandFind','grasslandFindsMapNote','paintGrasslandFindsOnMap'];
const gameFns=ast.statements.filter(s=>ts.isFunctionDeclaration(s)&&names.includes(s.name?.text)).map(s=>s.getText(ast)).join('\n');
const keyCode=source.slice(source.indexOf('const menuKeys='),source.indexOf("document.addEventListener('keyup'"));
const helperFns=Object.keys(finds).join(',');
const hook=source.split('\n').find(line=>line.startsWith('grasslandFindHint.onclick='));
const html=readFileSync(new URL('../babylon.html',import.meta.url),'utf8');
assert(html.includes('id="grasslandFindHint" hidden'));
const makeSession=compileFunction(`
 const {${helperFns}}=finds;
 let S=saveData;
 let P={x:0,z:0,y:0,ground:true},state='play',workspaceActive=true,waiting=false,residentPartner=null,mount=-1,deadTimer=0,recall=0,aim=false;
 let mouse=true,notices=[],saves=[],fn;
 const grasslandFindHint={hidden:true,textContent:'',dataset:{}};
 const eye=()=>[P.x,P.y+1.65,P.z],waitingForMouse=()=>waiting,usesMouse=()=>mouse;
 const save=()=>{saves.push(JSON.stringify(S))},notice=(text)=>notices.push(text),matName=()=> '草原の甲殻';
 const addMat=(key,amount)=>{S.mat[key]=(S.mat[key]||0)+amount};
 const nearForge=()=>false,openResidentTalk=()=>false,workspaceDebugReturn=false,debugResetDialog={open:false},skillDialog={open:false};
 const inWorkspace=true,hotkeySlot=()=>-1,mountMotionKey=()=>false,keys={};
 const document={addEventListener:(_,cb)=>{fn=cb}};
 ${gameFns}
 ${keyCode}
 ${hook}
 return {
   refreshGrasslandFind, openGrasslandFind, grasslandFindHint, grasslandFindsMapNote, paintGrasslandFindsOnMap,
   set:(x,z,air=0)=>{P={x,z,y:heightAt(x,z)+air,ground:!air}},
   setMouse:(v)=>mouse=v, setMode:(v)=>state=v,setMount:(v)=>mount=v,setWait:(v)=>waiting=v,setAim:(v)=>aim=v,
   pressF:(repeat=false)=>{let held=false;fn({code:'KeyF',repeat,preventDefault(){held=true}});return held},
   collision,notices,saves,
 };
`,['finds','grasslandFinds','heightAt','obstacles','saveData']);

const chunks=new Map();
const boxes=(x,z)=>{
 const output=[],cx=Math.floor(x/CHUNK),cz=Math.floor(z/CHUNK);
 for(let i=cx-1;i<=cx+1;i++)for(let j=cz-1;j<=cz+1;j++){
  if(i<0||j<0)continue;
  const key=i+','+j;
  if(!chunks.has(key))chunks.set(key,generateChunk(i,j).boxes);
  output.push(...chunks.get(key));
 }
 return output;
};
const old={lv:19,mat:{z0:5,fang:4},stats:{hp:12}};
const oldJSON=JSON.stringify(old);
const testSession=(spot,s=JSON.parse(oldJSON))=>makeSession(finds,spots,heightAt,boxes(spot.x,spot.z),s);
const routes=[];
for(const spot of spots){
 const session=testSession(spot);
 const checked=[{x:spot.x,z:spot.z,d:0}],seen=new Set(),step=1;
 let exit;
 for(let i=0;i<checked.length;i++){
  const p=checked[i],path=pathInfo(p.x,p.z);
  if(path&&path.d<=path.w){exit=p;break}
  if(p.d>=36)continue;
  for(const [dx,dz] of [[1,0],[0,1],[-1,0],[0,-1]]){
   const x=p.x+dx*step,z=p.z+dz*step,key=x+','+z,y=heightAt(x,z);
   if(seen.has(key)||session.collision(x,z,y)||Math.abs(y-heightAt(p.x,p.z))>.65)continue;
   seen.add(key);checked.push({x,z,d:p.d+step});
  }
 }
 assert(exit,spot.name+' cannot be reached from an existing trail');
 assert.equal(session.collision(spot.x,spot.z,heightAt(spot.x,spot.z)),false);
 const promptApproaches=[];
 for(const [dx,dz] of [[2,0],[0,2],[-2,0],[0,-2]]){
  const x=spot.x+dx,z=spot.z+dz;
  if(session.collision(x,z,heightAt(x,z)))continue;
  session.set(x,z);session.refreshGrasslandFind();
  if(!session.grasslandFindHint.hidden)promptApproaches.push([x,z]);
 }
 assert(promptApproaches.length>=2,spot.name+' approach prompt is obstructed');
 routes.push({name:spot.name,action:[spot.x,spot.z],nearestSafeTrailPathMetres:exit.d,promptApproaches});
}

const s=JSON.parse(oldJSON);
const desktop=testSession(cache,s);
desktop.set(Z[0].x,Z[0].z);desktop.refreshGrasslandFind();
assert.equal(desktop.grasslandFindHint.hidden,true);
assert.equal(desktop.pressF(),false);
assert.equal(JSON.stringify(s),oldJSON);
desktop.set(cache.x+1,cache.z);desktop.refreshGrasslandFind();
assert.match(desktop.grasslandFindHint.textContent,/^F.*木箱/);
desktop.setAim(true);assert.equal(desktop.openGrasslandFind(),false);desktop.setAim(false);
desktop.setMount(0);assert.equal(desktop.openGrasslandFind(),false);desktop.setMount(-1);
desktop.setWait(true);assert.equal(desktop.openGrasslandFind(),false);desktop.setWait(false);
desktop.set(cache.x+1,cache.z,3);assert.equal(desktop.openGrasslandFind(),false);
desktop.set(cache.x+1,cache.z);
assert.equal(desktop.pressF(true),false);
assert.equal(desktop.pressF(),true);
assert.deepEqual(s.mat,{z0:6,fang:4});
assert.deepEqual(s.stats,old.stats);
assert.equal(desktop.grasslandFindHint.hidden,true);
assert.match(desktop.notices[0],/草原の甲殻 ×1/);
assert.equal(desktop.pressF(),false);
assert.equal(desktop.saves.length,1);

const reloaded=JSON.parse(desktop.saves[0]), onReload=testSession(cache,reloaded);
onReload.set(cache.x+1,cache.z);
assert.equal(onReload.pressF(),false);
assert.equal(reloaded.mat.z0,6);
const mobile=testSession(lookout,reloaded);
mobile.set(lookout.x,lookout.z-2);mobile.setMouse(false);mobile.refreshGrasslandFind();
assert.equal(mobile.grasslandFindHint.dataset.touch,true);
assert.match(mobile.grasslandFindHint.textContent,/^見渡す/);
assert(!mobile.grasslandFindsMapNote().includes(lookout.observation));
mobile.grasslandFindHint.onclick();
assert.equal(reloaded.mat.z0,6);
assert.equal(mobile.saves.length,1);
assert(mobile.grasslandFindsMapNote().includes(lookout.observation));
assert.match(mobile.grasslandFindsMapNote(),/観察済み/);
assert.match(mobile.grasslandFindsMapNote(),/回収済み/);
mobile.setMode('menu');
mobile.refreshGrasslandFind();
assert.equal(mobile.grasslandFindHint.hidden,true);
mobile.grasslandFindHint.onclick();
assert.equal(mobile.saves.length,1);
console.log(JSON.stringify({routes,checked:{keyboardF:true,touchPrompt:true,visibleMapJournal:true,blockedDuringAimMountMenuAndAir:true,oldSaveCompatible:true,reloadNoSecondReward:true,cacheGrasslandCarapace:1}},null,2));
