import {bossVisualParts,showBossParts,type BossPart} from "../rendering/BossVisualParts";
import { Engine } from "@babylonjs/core/Engines/engine";
import { Scene } from "@babylonjs/core/scene";
import { ArcRotateCamera } from "@babylonjs/core/Cameras/arcRotateCamera";
import { HemisphericLight } from "@babylonjs/core/Lights/hemisphericLight";
import { DirectionalLight } from "@babylonjs/core/Lights/directionalLight";
import { Vector3 } from "@babylonjs/core/Maths/math.vector";
import { Color3, Color4 } from "@babylonjs/core/Maths/math.color";
import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader";
import type { AssetContainer } from "@babylonjs/core/assetContainer";
import type { AnimationGroup } from "@babylonjs/core/Animations/animationGroup";
import "@babylonjs/loaders/glTF";
import { creatureLodTransport, packedGameCreatureLods } from "../rendering/creature-lod-transport";
import { connectWorkspace } from "../workspace/bridge";
import regionData from "../../data/monster-regions.json";

import species from "../../data/creature-models.json";

// The workspace compares exactly the same LOD files the game uses.
declare const __COLOSSUS_SHARED_GAME_LODS__: boolean;
const useGameLods = typeof __COLOSSUS_SHARED_GAME_LODS__ !== "undefined" && __COLOSSUS_SHARED_GAME_LODS__;
const fileRoot = new URL("./preview-models/", location.href);
const gameLodRoot = new URL("./creatures/", location.href);
type SpeciesId = keyof typeof species;
const versionNames = ["高精細原本", "LOD0・近距離", "LOD1・中距離", "LOD2・遠距離"];
type Unit = (typeof regionData)[number]["monsters"][number] & {
  zone: number; area: string; minLevel: number; maxLevel: number; model?: SpeciesId;
};
const modelByNo = new Map<number,SpeciesId>(Object.entries(species).map(([key,m])=>[m.no,key as SpeciesId]));
const units: Unit[] = regionData.flatMap(r=>r.monsters.map(m=>({
  ...m, zone:r.zone, area:r.name, minLevel:r.minLevel, maxLevel:r.maxLevel, model:modelByNo.get(m.no),
})));
const query = new URLSearchParams(location.search).get("unit");
let selected = units.find(u=>String(u.no)===query||(query!==null&&u.model===query))
            ?? units.find(u=>u.no===2)!;
let current: SpeciesId = selected.model??"ant";
const clips = ["Idle", "Walk", "Run", "Attack", "Hit", "Death"];
const customNames: Record<string,string> = {Roar:"咆哮 / Roar",Flight:"飛行 / Flight",Poison:"毒弾 / Poison",Shockwave:"衝撃波 / Shockwave",Sweep:"尾のなぎ払い / Sweep"};
const partCheckbox: Record<BossPart,string> = {shell:"shell-break",head:"horn-break",left:"left-break",right:"right-break",tail:"tail-break",wingL:"wing-left-break",wingR:"wing-right-break"};
const byId = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const pick = byId<HTMLSelectElement>("clip");
const rate = byId<HTMLSelectElement>("speed");
const play = byId<HTMLButtonElement>("play");
const wire = byId<HTMLInputElement>("wire");
const zoom = byId<HTMLInputElement>("zoom");
const view = { alpha: Math.PI / 3.3, beta: Math.PI / 2.65, radius: species[current].radius as number };
let paused = false, clock = 0;
class Pane {
  readonly canvas: HTMLCanvasElement;
  readonly select: HTMLSelectElement;
  readonly status: HTMLOutputElement;
  readonly engine: Engine;
  readonly scene: Scene;
  readonly camera: ArcRotateCamera;
  content?: AssetContainer;
  active?: AnimationGroup;
  shown?: number;
  shownSpecies?: SpeciesId;
  targetSpecies?: SpeciesId;
  request = 0;
  private fetchController?: AbortController;
  triangles = 0;
  error = "";
  drag?: { id: number; x: number; y: number };
  constructor(side: string, initial: number) {
    this.canvas = byId("view-" + side);
    this.select = byId("variant-" + side);
    this.status = byId("status-" + side);
    this.engine = new Engine(this.canvas, true, { stencil: false }, false);
    this.engine.setHardwareScalingLevel(1 / Math.min(devicePixelRatio || 1, 1.5));
    this.scene = new Scene(this.engine);
    this.scene.useRightHandedSystem = true;
    // Both scenes are scrubbed from one clock; never advance on separate Babylon clocks.
    this.scene.animationsEnabled = false;
    this.scene.clearColor = new Color4(.11, .15, .12, 1);
    this.camera = new ArcRotateCamera("matched", view.alpha, view.beta, view.radius, new Vector3(0,species[current].height,0), this.scene);
    this.camera.minZ = .05;
    this.camera.maxZ = 16000;
    this.camera.fov = .58;
    const soft = new HemisphericLight("fill", new Vector3(.08,1,-.07), this.scene);
    soft.intensity = 1.25;
    soft.groundColor = new Color3(.36,.36,.3);
    const key = new DirectionalLight("key", new Vector3(-.45,-.85,-.53), this.scene);
    key.intensity = 2.65;
    key.diffuse = new Color3(1,.94,.81);
    const rim = new DirectionalLight("rim", new Vector3(.58,-.29,.83), this.scene);
    rim.intensity = 1.4;
    rim.diffuse = new Color3(.66,.87,.83);
    for (const [i, name] of versionNames.entries()) this.select.add(new Option(name, String(i)));
    this.select.value = String(initial);
    this.select.addEventListener("change", () => void this.load(Number(this.select.value)));
    this.canvas.addEventListener("pointerdown", e => {
      if (this.drag) return;
      this.drag = { id: e.pointerId, x: e.clientX, y: e.clientY };
      this.canvas.setPointerCapture(e.pointerId);
    });
    this.canvas.addEventListener("pointermove", e => {
      if (this.drag?.id !== e.pointerId) return;
      view.alpha -= (e.clientX - this.drag.x) * .009;
      view.beta = Math.max(.18, Math.min(2.68, view.beta - (e.clientY - this.drag.y) * .009));
      Object.assign(this.drag, { x: e.clientX, y: e.clientY });
    });
    for (const name of ["pointerup", "pointercancel", "lostpointercapture"]) this.canvas.addEventListener(name, () => {this.drag = undefined;});
    this.canvas.addEventListener("wheel", e => {
      e.preventDefault();
      setZoom(view.radius * Math.exp(e.deltaY * .0012));
    }, { passive: false });
    new ResizeObserver(() => this.engine.resize()).observe(this.canvas);
  }
  async load(i: number) {
    const version = ++this.request, unit = current, spec = species[unit], suffix = ["highpoly",...spec.lods][i];
    if (!suffix) return;
    const file = new URL(spec.stem+"/"+suffix+".glb",i===0||!useGameLods?fileRoot:gameLodRoot);
    this.fetchController?.abort();
    const controller = this.fetchController = new AbortController();
    this.clearPose();
    this.status.value = "読み込み中…";
    this.error = "";
    try {
      const packed = useGameLods && (i === 0 || packedGameCreatureLods);
      const {input,options} = await creatureLodTransport(file,controller.signal,packed);
      if (version !== this.request) return;
      const asset = await LoadAssetContainerAsync(input, this.scene, options);
      if (version !== this.request) { asset.dispose(); return; }
      const triangles = asset.meshes.reduce((sum, mesh) => sum + mesh.getTotalIndices() / 3, 0);
      if (triangles !== spec.counts[i] || ![...clips,...spec.extraClips].every(name => asset.animationGroups.some(g => g.name === name && g.targetedAnimations.length === spec.tracks))) {
        asset.dispose(); throw new Error("モデルの面数または関節アニメーションが一致しません。");
      }
      this.content = asset;
      this.shown = i;
      this.shownSpecies = unit;
      this.triangles = triangles;
      asset.addAllToScene();
      this.chooseClip();
      this.status.value = triangles.toLocaleString("ja-JP") + " Tris";
    } catch (error) {
      if (version !== this.request) return;
      console.error(error);
      this.error = String(error);
      this.status.value = "読込失敗。別モデルを選んでください。";
    } finally {
      if (this.fetchController === controller) this.fetchController = undefined;
    }
  }
  clear() {
    this.request++;
    this.fetchController?.abort();
    this.fetchController = undefined;
    this.clearPose();
  }
  clearPose() {
    this.active?.stop(true);
    this.active = undefined;
    this.content?.dispose();
    this.content = undefined;
    this.shown = this.shownSpecies = undefined;
    this.triangles = 0;
  }
  chooseClip() {
    this.active?.stop(true);
    this.active = this.content?.animationGroups.find(g => g.name === pick.value);
    this.active?.start(true);
    this.active?.pause();
  }
  duration() {
    const group = this.active;
    if (!group) return 1;
    const fps = group.targetedAnimations[0]?.animation.framePerSecond || 60;
    return Math.max(1 / fps, (group.to - group.from) / fps);
  }
  draw(phase: number) {
    if (this.targetSpecies !== current) {
      this.targetSpecies = current;
      this.camera.setTarget(new Vector3(0,species[current].height,0));
      this.camera.minZ=Math.max(.05,species[current].radius*.0012);
    }
    this.camera.alpha = view.alpha; this.camera.beta = view.beta; this.camera.radius = view.radius;
    this.scene.forceWireframe = wire.checked;
    this.parts();
    if (this.active) this.active.goToFrame(this.active.from + phase * (this.active.to - this.active.from));
    this.scene.render();
  }
  parts() {
    if(!this.shownSpecies || !this.content)return;
    showBossParts(this.shownSpecies,part=>byId<HTMLInputElement>(partCheckbox[part]).checked,
      (name,visible)=>{
        // A skin can be drawn by a separate Babylon mesh with the same name.
        for(const node of this.content?.transformNodes??[]){
          if(node.name===name&&node.isEnabled(false)!==visible)node.setEnabled(visible);
        }
        for(const mesh of this.content?.meshes??[]){
          if(mesh.name===name&&mesh.isEnabled(false)!==visible)mesh.setEnabled(visible);
        }
      });
  }
  report() {
    return { species: this.shownSpecies, model: this.shown, triangles: this.triangles, error: this.error,
      groups: this.content?.animationGroups.map(g => [g.name,g.targetedAnimations.length]),
      limb: (this.content && [...this.content.transformNodes, ...this.content.meshes].find(n => n.name === "L_Front_Femur"))?.rotationQuaternion?.asArray() };
  }
}
const number = (n:number) => String(n).padStart(2,"0");
const areaFilter = byId<HTMLSelectElement>("area-filter");
const list = byId("monster-list");
const modelPanel = byId("model-panel");
const empty = byId("unit-empty");
const unsupported = byId("webgl-unavailable");
const groups: HTMLElement[] = [];
const selectButtons = new Map<number,HTMLButtonElement>();
const zoneChoices = new Map(regionData.map(r=>[String(r.zone),r.name]));
const modelCount = units.filter(u=>u.model).length;
byId("catalog-summary").textContent = `全${regionData.length}エリア・${units.length}種　専用3D ${modelCount}/${units.length}`;
for (const r of regionData) {
  areaFilter.add(new Option(r.name,String(r.zone)));
  const sec = document.createElement("section");
  sec.className = "area-group";
  sec.setAttribute("aria-labelledby","area-heading-"+r.zone);
  const h = document.createElement("h3");
  h.id = "area-heading-"+r.zone;
  h.textContent = `${number(r.zone+1)}　${r.name}`;
  sec.append(h);
  for (const u of units.filter(u=>u.zone===r.zone)) {
    const item = document.createElement("button");
    const label = document.createElement("strong");
    const state = document.createElement("span");
    const id = document.createElement("span");
    item.type = "button";
    item.className = "monster-row";
    item.id = "unit-"+(u.model??number(u.no));
    item.dataset.no = String(u.no);
    item.setAttribute("aria-pressed","false");
    label.textContent = u.name;
    id.className = "monster-no";
    id.textContent = "No."+number(u.no);
    state.className = u.model?"unit-state ready":"unit-state planned";
    state.textContent = `${u.kind==="boss"?"ボス":"通常敵"} ・ ${u.model?"3D確認可":"専用3D未制作"}`;
    item.append(label,id,state);
    item.addEventListener("click",()=>showUnit(u));
    sec.append(item);
    selectButtons.set(u.no,item);
  }
  groups.push(sec);
  list.append(sec);
}
function updateFilter() {
  const value=areaFilter.value;
  for(const [i,group] of groups.entries())group.hidden=value!=="all"&&Number(value)!==regionData[i].zone;
  list.scrollTop=0;
  if(value!=="all"&&selected.zone!==Number(value))showUnit(units.find(u=>u.zone===Number(value))!);
  const caption=value==="all"?"全エリア":zoneChoices.get(value);
  const hits=value==="all"?units.length:units.filter(u=>u.zone===Number(value)).length;
  byId("catalog-visible").textContent = caption+" · "+hits+"種を表示";
}
areaFilter.addEventListener("change",updateFilter);

let panes: Pane[] = [];
let webglFailed = false;
let active = true, raf = 0, draws = 0, last = 0, prev = 0;
function setZoom(value: number) {
  view.radius = Math.max(Number(zoom.min), Math.min(Number(zoom.max), value));
  zoom.value = String(view.radius);
}
function resetView() {
  view.alpha = Math.PI/3.3; view.beta = Math.PI/2.65;
  setZoom(species[current].radius);
}
function ensurePanes() {
  if(panes.length||webglFailed)return;
  try{
    panes.push(new Pane("left",0));
    panes.push(new Pane("right",1));
  }catch{
    for(const p of panes)p.engine.dispose();
    panes=[];
    webglFailed=true;
  }
}
function showUnit(u:Unit) {
  selected=u;
  byId("unit-area").textContent = `エリア ${number(u.zone+1)} / ${u.area}`;
  byId("unit-heading").textContent = u.name;
  const lv = u.maxLevel===9999?`Lv.${u.minLevel}〜`:`Lv.${u.minLevel}〜${u.maxLevel}`;
  const role=u.kind==="boss"?"ボス":"通常敵";
  const details=[`No.${number(u.no)}`,role,`エリア目安 ${lv}`];
  if(u.kind==="boss"&&u.size) details.push(u.size.toLocaleString("ja-JP")+"m級");
  if(u.model) {
    const m=species[u.model];
    details.push(`本編組込み済み・${m.joints}ノード・${clips.length+m.extraClips.length}モーション`);
  } else details.push("専用3D未制作");
  byId("unit-details").textContent = details.join(" ／ ");
  document.title = u.name+" | COLOSSUS HUNTER ユニット確認";
  for(const [id,button] of selectButtons)button.setAttribute("aria-pressed",String(id===u.no));
  empty.hidden=!!u.model;
  cancelFrame();
  if(!u.model){
    for(const p of panes)p.clear();
    modelPanel.hidden=true;
    unsupported.hidden=true;
    return;
  }
  const oldModel=current;
  current=u.model;
  const clipBefore=pick.value;
  for(const option of [...pick.options]) if(option.dataset.extra)option.remove();
  for(const name of species[current].extraClips){
    const option=new Option(customNames[name]??name,name);
    option.dataset.extra="true";
    pick.add(option);
  }
  pick.value=clips.includes(clipBefore)||species[current].extraClips.some(name => name === clipBefore)?clipBefore:"Walk";

  const editableParts=bossVisualParts(current);
  byId("boss-detail").hidden=!editableParts;
  for(const label of document.querySelectorAll<HTMLLabelElement>("[data-boss-part]")){
    const part=label.dataset.bossPart as BossPart;
    label.hidden=!editableParts?.some(rule=>rule.part===part);
    if(oldModel!==current)byId<HTMLInputElement>(partCheckbox[part]).checked=false;
  }
  byId("head-break-label").textContent=current==="boss"?"角破壊":"頭部装甲破壊";
  const largeBoss=!!editableParts&&current!=="boss";
  zoom.min=largeBoss?String(species[current].radius*.34):current==="boss"?"3.5":"1.5";
  zoom.max=largeBoss?String(species[current].radius*2):current==="boss"?"20":species[current].fit==="flying"?"9":"6";
  clock=0;resetView();
  modelPanel.hidden=false;
  ensurePanes();
  modelPanel.hidden=webglFailed;
  unsupported.hidden=!webglFailed;
  if(webglFailed)return;
  for(const pane of panes)void pane.load(Number(pane.select.value));
  queueFrame();
}
function phase() {
  const d = (panes.find(p=>p.active)??panes[0])?.duration()??1;
  return ["Attack","Hit","Death","Roar","Poison","Shockwave","Sweep"].includes(pick.value) ? Math.min(1,clock/d) : (clock/d)%1;
}
function cancelFrame() {
  if(!raf)return;
  cancelAnimationFrame(raf);
  raf=0;
}
function queueFrame() {
  if(raf||!active||!selected.model||!panes.length)return;
  for(const pane of panes)pane.engine.resize();
  last=prev=performance.now();
  raf=requestAnimationFrame(renderFrame);
}
function renderFrame(t:number) {
  if(!active||!selected.model){raf=0;return;}
  if(!paused)clock+=Math.min(.12,(t-last)/1000)*Number(rate.value);
  last=t;
  if(t-prev>=24){
    const offset=phase();
    for(const pane of panes)pane.draw(offset);
    prev=t;draws++;
  }
  raf=requestAnimationFrame(renderFrame);
}
pick.addEventListener("change",()=>{clock=0;for(const pane of panes)pane.chooseClip();});
play.addEventListener("click",()=>{
  paused=!paused;
  if(!paused&&phase()>=1)clock=0;
  play.textContent=paused?"再生":"一時停止";
});
zoom.addEventListener("input",()=>setZoom(Number(zoom.value)));
byId("resetView").addEventListener("click",resetView);
byId("replay").addEventListener("click",()=>{clock=0;paused=false;play.textContent="一時停止";});
Object.assign(window,{CH_CREATURE_PREVIEW:()=>({current:selected.model,selectedNo:selected.no,zone:selected.zone,active,draws,
  view:{...view},phase:phase(),wire:wire.checked,running:!paused,clip:pick.value,panes:panes.map(p=>p.report())})});
connectWorkspace(visible=>{
  if(visible===active)return;
  active=visible;
  if(active)queueFrame();else cancelFrame();
});
updateFilter();
showUnit(selected);
