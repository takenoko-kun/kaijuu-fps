import { pioneerMonument } from "../world/pioneer-town.js";
type Point = {x:number; z:number; kind:string; label:string; type:"boss"|"camp"|"landmark"};
type Region = {id:number; name:string; tag:string; file:string; x:number; z:number;
  minLevel:number; maxLevel:number; accent:string; minHeight:number; maxHeight:number; points:Point[]};
type Atlas = {schema:1;width:number;height:number;cell:number;pixels:number;regions:Region[]};
const element = <T extends HTMLElement>(id:string) => document.getElementById(id) as T;
const list=element<HTMLElement>("map-list"), stage=element<HTMLDivElement>("stage");
const image=element<HTMLImageElement>("terrain"), motion=element<HTMLDivElement>("map-motion");
const pins=element<HTMLDivElement>("pins"), grid=element<HTMLDivElement>("grid");
const loader=element<HTMLDivElement>("loading");
const pinToggle=element<HTMLInputElement>("show-pins"), gridToggle=element<HTMLInputElement>("show-grid");
const zoomIn=element<HTMLButtonElement>("zoom-in"),zoomOut=element<HTMLButtonElement>("zoom-out"),zoomReset=element<HTMLButtonElement>("zoom-reset");
const mapHeading=element<HTMLHeadingElement>("map-heading"), mapInfo=element<HTMLParagraphElement>("map-info");
const markers=element<HTMLDivElement>("points-area"), pointList=element<HTMLUListElement>("point-list");
const monumentView=element<HTMLElement>("monument-view"),monumentImage=element<HTMLImageElement>("monument-image");
const num=(v:number)=>new Intl.NumberFormat("ja-JP").format(v);
const fmt=(v:number)=>String(v).padStart(2,"0");
const clamp=(v:number,a:number,b:number)=>Math.max(a,Math.min(b,v));
const asset=(f:string)=>new URL("./maps/"+f,location.href);
let atlas:Atlas|undefined, current:Region|null=null, picked=-1, loadId=0;
let baseW=0,baseH=0,metresW=1,metresH=1,zoom=1,px=0,py=0;
let pointers=new Map<number,[number,number]>();

function repaint(){
  const w=stage.clientWidth,h=stage.clientHeight;
  const ww=zoom*baseW,hh=zoom*baseH;
  if(ww<=w)px=(w-ww)/2;
  else px=clamp(px,w-ww,0);
  if(hh<=h)py=(h-hh)/2;
  else py=clamp(py,h-hh,0);
  motion.style.transform=`translate(${px}px,${py}px) scale(${zoom})`;
  motion.style.setProperty("--inverse",String(1/zoom));
  element<HTMLOutputElement>("zoom-value").value=`${Math.round(zoom*100)}%`;
  zoomOut.disabled=zoom<=1.0001||!atlas;
  zoomIn.disabled=zoom>=3.9999||!atlas;
  zoomReset.disabled=zoom<=1.0001||!atlas;
  const perMetre=ww/metresW;
  const distance=[10,20,25,50,100,200,250,500,1000].reverse().find(n=>n*perMetre<=114)??10;
  element<HTMLSpanElement>("scale-label").textContent=`${num(distance)} m`;
  element<HTMLElement>("scale-rule").style.width=`${distance*perMetre}px`;
}
function fit(reset=false){
  if(!atlas)return;
  const cx=baseW?(stage.clientWidth/2-px)/(baseW*zoom):.5;
  const cy=baseH?(stage.clientHeight/2-py)/(baseH*zoom):.5;
  metresW=current?atlas.cell:atlas.width;
  metresH=current?atlas.cell:atlas.height;
  const scale=Math.max(0,Math.min((stage.clientWidth-20)/metresW,(stage.clientHeight-20)/metresH));
  baseW=scale*metresW;baseH=scale*metresH;
  motion.style.width=`${baseW}px`;motion.style.height=`${baseH}px`;
  if(reset)zoom=1;
  px=stage.clientWidth/2-(reset?.5:cx)*baseW*zoom;
  py=stage.clientHeight/2-(reset?.5:cy)*baseH*zoom;
  repaint();
}
function zoomTo(to:number,x=stage.clientWidth/2,y=stage.clientHeight/2){
  if(!atlas)return;
  const next=clamp(to,1,4),ratio=next/zoom;
  px=x-(x-px)*ratio;py=y-(y-py)*ratio;zoom=next;
  repaint();
}
function aimAt(p:Point,idx:number){
  if(!current)return;
  picked=idx;
  drawPicked();
  const showMonument=p.kind===pioneerMonument.id;
  if(showMonument&&!monumentImage.hasAttribute("src"))
    monumentImage.src=new URL("./town-buildings/"+pioneerMonument.id+"-preview.webp",location.href).href;
  monumentView.hidden=!showMonument;
  zoom=Math.max(2,zoom);
  px=stage.clientWidth/2-(p.x-current.x)/metresW*baseW*zoom;
  py=stage.clientHeight/2-(p.z-current.z)/metresH*baseH*zoom;
  repaint();
}
function drawPicked(){
  for(const button of pins.querySelectorAll<HTMLButtonElement>(".pin")){
    const active=Number(button.dataset.point)===picked;
    button.dataset.picked=String(active);
    button.setAttribute("aria-pressed",String(active));
  }
  for(const button of pointList.querySelectorAll<HTMLButtonElement>("button")){
    button.setAttribute("aria-pressed",String(Number(button.dataset.point)===picked));
  }
}
function mark(){
  if(!atlas)return;
  pins.replaceChildren();pointList.replaceChildren();
  markers.hidden=!current;pinToggle.disabled=!current;
  if(current){
    const region=current;
    for(const [i,p] of region.points.entries()){
      const btn=document.createElement("button");
      btn.type="button";btn.className="pin";btn.dataset.point=String(i);
      const x=(p.x-region.x)/atlas.cell;const z=(p.z-region.z)/atlas.cell;
      btn.style.left=`${x*100}%`;btn.style.top=`${z*100}%`;
      if(x>.69)btn.classList.add("edge");
      btn.title=p.type==="boss"?`ボス：${p.label}`:p.label;
      btn.setAttribute("aria-label",btn.title);
      const mark=document.createElement("b");mark.className=p.type;mark.setAttribute("aria-hidden","true");
      const title=document.createElement("em");title.textContent=p.label;
      btn.append(mark,title);btn.onclick=()=>aimAt(p,i);pins.append(btn);
      const li=document.createElement("li"),jump=document.createElement("button");
      jump.type="button";jump.dataset.point=String(i);jump.textContent=p.label;
      jump.onclick=()=>aimAt(p,i);li.append(jump);pointList.append(li);
    }
    grid.style.setProperty("--gx","11.16%");grid.style.setProperty("--gy","11.16%");
  }else{
    for(const region of atlas.regions){
      const btn=document.createElement("button");
      btn.type="button";btn.className="zone-hit";btn.style.left=`${region.x/metresW*100}%`;
      btn.style.top=`${region.z/metresH*100}%`;btn.style.width=`${atlas.cell/metresW*100}%`;
      btn.style.height=`${atlas.cell/metresH*100}%`;
      const label=document.createElement("span"), idx=document.createElement("small");
      idx.textContent=fmt(region.id+1)+" ";label.append(idx,region.name);
      btn.append(label);btn.onclick=()=>choose(region,true);pins.append(btn);
    }
    grid.style.setProperty("--gx","4%");grid.style.setProperty("--gy","10%");
  }
  layer();drawPicked();
}
function layer(){
  pins.hidden=!!current&&!pinToggle.checked;
  grid.hidden=!gridToggle.checked;
}
function choose(r:Region|null,focusChoice=false){
  if(!atlas)return;
  current=r;picked=-1;monumentView.hidden=true;stage.dataset.map=r?String(r.id):"world";
  for(const entry of list.querySelectorAll<HTMLButtonElement>(".map-choice")){
    const active=entry.dataset.map===stage.dataset.map;
    entry.setAttribute("aria-current",String(active));
    if(active&&focusChoice)entry.focus({preventScroll:true});
  }
  element<HTMLElement>("area-code").textContent=r?`MAP ${fmt(r.id+1)} / ${fmt(atlas.regions.length)}　上空ビュー`:"WORLD / 上空ビュー";
  mapHeading.textContent=r?.name??"世界全体";
  mapInfo.textContent=r?
     `${r.tag}　・　Lv.${r.minLevel}${r.maxLevel===9999?"〜":"–"+r.maxLevel}　・　${atlas.cell} × ${atlas.cell} m　・　標高 ${r.minHeight}〜${r.maxHeight} m`:
     `全${atlas.regions.length}地域　・　${num(atlas.width)} × ${num(atlas.height)} m　・　地図上から地域を選択`;
  fit(true);mark();
  stage.setAttribute("aria-busy","true");
  loader.hidden=false;loader.textContent="地形図を読み込み中…";
  const seq=++loadId;
  const data=new Image();
  data.onload=()=>{
    if(seq!==loadId)return;
    image.src=data.src;
    image.alt=r?`${r.name}を真上から見た地形図`:"本編の全10地域を真上から見た全体図";
    loader.hidden=true;stage.setAttribute("aria-busy","false");
  };
  data.onerror=()=>{
    if(seq!==loadId)return;
    loader.textContent="地形図が読み込めません。地域を選び直してください。";
    stage.setAttribute("aria-busy","false");
  };
  data.src=asset(r?.file??"world.png").href;
}
function button(r:Region|null){
  const b=document.createElement("button");b.className="map-choice";b.type="button";
  b.dataset.map=r?String(r.id):"world";
  const c=document.createElement("i");c.setAttribute("aria-hidden","true");
  if(r)c.style.setProperty("--swatch",r.accent);
  const n=document.createElement("span");n.textContent=r?fmt(r.id+1):"全体";n.setAttribute("aria-hidden","true");
  const title=document.createElement("strong");title.textContent=r?.name??"世界全体";
  b.append(c,n,title);b.onclick=()=>choose(r);return b;
}
new ResizeObserver(()=>fit()).observe(stage);
pinToggle.oninput=layer;gridToggle.oninput=layer;
zoomIn.onclick=()=>zoomTo(zoom*1.32);zoomOut.onclick=()=>zoomTo(zoom/1.32);zoomReset.onclick=()=>fit(true);
stage.onwheel=e=>{
  if(!atlas||e.ctrlKey||(!e.deltaY&& !e.deltaX))return;
  e.preventDefault();const r=stage.getBoundingClientRect();
  zoomTo(zoom*Math.exp(-e.deltaY*(e.deltaMode===1?.055:.0022)),e.clientX-r.left,e.clientY-r.top);
};
stage.ondblclick=e=>{
  if((e.target as HTMLElement).closest("button"))return;
  const r=stage.getBoundingClientRect();zoomTo(zoom*1.6,e.clientX-r.left,e.clientY-r.top);
};
stage.onkeydown=e=>{
  if(e.target!==stage)return;
  const turns:Record<string,[number,number]>={ArrowUp:[0,42],ArrowDown:[0,-42],ArrowLeft:[42,0],ArrowRight:[-42,0]};
  if(turns[e.key]){e.preventDefault();px+=turns[e.key][0];py+=turns[e.key][1];repaint();}
  else if(e.key==="+"||e.key==="="){e.preventDefault();zoomTo(zoom*1.32);}
  else if(e.key==="-"||e.key==="−"){e.preventDefault();zoomTo(zoom/1.32);}
  else if(e.key==="Home"||e.key==="0"){e.preventDefault();fit(true);}
};
stage.onpointerdown=e=>{
  if(!atlas||e.button!==0||(e.target as HTMLElement).closest("button"))return;
  pointers.set(e.pointerId,[e.clientX,e.clientY]);
  stage.setPointerCapture(e.pointerId);stage.classList.add("is-dragging");
};
stage.onpointermove=e=>{
  const old=pointers.get(e.pointerId);if(!old)return;
  const next:[number,number]=[e.clientX,e.clientY];
  const other=[...pointers].find(([id])=>id!==e.pointerId)?.[1];
  if(other){
    const before=Math.hypot(old[0]-other[0],old[1]-other[1]);
    const after=Math.hypot(next[0]-other[0],next[1]-other[1]);
    const r=stage.getBoundingClientRect();
    if(before>4)zoomTo(zoom*after/before,(old[0]+other[0])*.5-r.left,(old[1]+other[1])*.5-r.top);
    px+=(next[0]-old[0])*.5;py+=(next[1]-old[1])*.5;
  }else{px+=next[0]-old[0];py+=next[1]-old[1];}
  pointers.set(e.pointerId,next);repaint();
};
function end(e:PointerEvent){pointers.delete(e.pointerId);if(!pointers.size)stage.classList.remove("is-dragging");}
stage.onpointerup=end;stage.onpointercancel=end;stage.onlostpointercapture=end;
list.onkeydown=e=>{
  if(!["ArrowDown","ArrowUp","Home","End"].includes(e.key))return;
  const items=Array.from(list.querySelectorAll<HTMLButtonElement>("button"));
  const i=items.indexOf(e.target as HTMLButtonElement);
  if(i<0)return;
  e.preventDefault();
  const n=e.key==="Home"?0:e.key==="End"?items.length-1:clamp(i+(e.key==="ArrowDown"?1:-1),0,items.length-1);
  items[n]?.focus();
};
async function load(){
  repaint();
  try{
    const response=await fetch(asset("design.json"));
    if(!response.ok)throw Error("Map catalogue status: "+response.status);
    const data = await response.json() as Atlas;
    if(data.schema!==1||data.regions.length===0)throw Error("Unknown map catalogue");
    atlas=data;
    element("count").textContent=`全${atlas.regions.length}地域`;
    list.append(button(null),...atlas.regions.map(button));
    choose(atlas.regions[0]);
    document.title="マップ確認｜COLOSSUS HUNTER";
  }catch{
    mapHeading.textContent="マップを表示できません";
    loader.textContent="地形データが読み込めませんでした。開発版を更新してから開き直してください。";
    stage.setAttribute("aria-busy","false");
  }
}
void load();
