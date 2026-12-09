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
import { connectWorkspace } from "../workspace/bridge";

const fileRoot = new URL("./preview-models/", location.href);
const species = {
  beetle: { id: "01", name: "草原甲虫", prefix: "grassland_beetle", counts: [129680,3946,1435,388], joints: 23, radius: 3.65, height: .43 },
  ant: { id: "02", name: "緑野蟻", prefix: "green_soldier_ant", counts: [195680,3948,1459,377], joints: 28, radius: 3.2, height: .27 },
} as const;
type SpeciesId = keyof typeof species;
const suffixes = ["highpoly", "4000", "1500", "400"] as const;
const versionNames = ["高精細原本", "LOD0・近距離", "LOD1・中距離", "LOD2・遠距離"];
let current: SpeciesId = new URLSearchParams(location.search).get("unit") === "beetle" ? "beetle" : "ant";
const clips = ["Idle", "Walk", "Run", "Attack", "Hit", "Death"];
const byId = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const pick = byId<HTMLSelectElement>("clip");
const rate = byId<HTMLSelectElement>("speed");
const play = byId<HTMLButtonElement>("play");
const wire = byId<HTMLInputElement>("wire");
const zoom = byId<HTMLInputElement>("zoom");
const view = { alpha: Math.PI / 3.3, beta: Math.PI / 2.65, radius: species[current].radius as number };
let paused = false, clock = 0;
const fileBytes = new Map<string, Promise<ArrayBuffer>>();
function bytes(file: string) {
  let cached = fileBytes.get(file);
  if (!cached) {
    cached = fetch(new URL(file, fileRoot)).then(response => {
      if (!response.ok) throw new Error("GLB HTTP " + response.status);
      return response.arrayBuffer();
    }).catch(error => { fileBytes.delete(file); throw error; });
    fileBytes.set(file, cached);
  }
  return cached;
}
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
    void this.load(initial);
  }
  async load(i: number) {
    const version = ++this.request, unit = current, spec = species[unit], suffix = suffixes[i];
    if (!suffix) return;
    const file = spec.prefix + "_" + suffix + ".glb";
    this.active?.stop();
    this.active = undefined;
    this.content?.dispose();
    this.content = undefined;
    this.shown = this.shownSpecies = undefined;
    this.triangles = 0;
    this.status.value = "読み込み中…";
    this.error = "";
    try {
      const asset = await LoadAssetContainerAsync(new Uint8Array(await bytes(file)), this.scene, { pluginExtension: ".glb", name: file });
      if (version !== this.request) { asset.dispose(); return; }
      const triangles = asset.meshes.reduce((sum, mesh) => sum + mesh.getTotalIndices() / 3, 0);
      if (triangles !== spec.counts[i] || !clips.every(name => asset.animationGroups.some(g => g.name === name && g.targetedAnimations.length === spec.joints))) {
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
    }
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
    }
    this.camera.alpha = view.alpha; this.camera.beta = view.beta; this.camera.radius = view.radius;
    this.scene.forceWireframe = wire.checked;
    if (this.active) this.active.goToFrame(this.active.from + phase * (this.active.to - this.active.from));
    this.scene.render();
  }
  report() {
    return { species: this.shownSpecies, model: this.shown, triangles: this.triangles, error: this.error,
      groups: this.content?.animationGroups.map(g => [g.name,g.targetedAnimations.length]),
      limb: (this.content && [...this.content.transformNodes, ...this.content.meshes].find(n => n.name === "L_Front_Femur"))?.rotationQuaternion?.asArray() };
  }
}
function updateSpecies() {
  const spec = species[current];
  byId("unit-heading").textContent = spec.name;
  byId("unit-details").textContent = `No.${spec.id}・草原 ／ ${spec.joints}関節・6モーション ／ 本編には未組み込み`;
  document.title = spec.name + "の3D比較 | COLOSSUS HUNTER";
  for (const id of Object.keys(species)) byId("unit-" + id).setAttribute("aria-pressed", String(id === current));
}
function setZoom(value: number) {
  view.radius = Math.max(1.5, Math.min(6, value));
  zoom.value = String(view.radius);
}
updateSpecies();
setZoom(species[current].radius);
try {
  const panes = [new Pane("left", 0), new Pane("right", 1)];
  pick.addEventListener("change", () => { clock = 0; for (const pane of panes) pane.chooseClip(); });
  play.addEventListener("click", () => { paused = !paused; play.textContent = paused ? "再生" : "一時停止"; });
  zoom.addEventListener("input", () => setZoom(Number(zoom.value)));
  function resetView() {
    view.alpha = Math.PI/3.3; view.beta = Math.PI/2.65; setZoom(species[current].radius);
  }
  for (const id of Object.keys(species) as SpeciesId[]) {
    byId("unit-" + id).addEventListener("click", () => {
      if (current === id) return;
      current = id;
      clock = 0;
      updateSpecies();
      resetView();
      for (const pane of panes) void pane.load(Number(pane.select.value));
    });
  }
  byId("resetView").addEventListener("click", resetView);
  const phase = () => {
    const d = (panes.find(p => p.active) || panes[0]).duration();
    return ["Attack","Hit","Death"].includes(pick.value) ? Math.min(1,clock/d) : (clock/d)%1;
  };
  byId("replay").addEventListener("click", () => { clock = 0; paused = false; play.textContent = "一時停止"; });
  play.addEventListener("click", () => { if (!paused && phase() >= 1) clock = 0; });
  let last = performance.now(), prev = last, active = true, draws = 0, raf = 0;
  function frame(t: number) {
    if (!active) return;
    if (!paused) clock += Math.min(.12, (t - last) / 1000) * Number(rate.value);
    last = t;
    if (t - prev >= 24) {
      const offset = phase();
      for (const pane of panes) pane.draw(offset);
      prev = t;
      draws++;
    }
    raf = requestAnimationFrame(frame);
  }
  Object.assign(window, { CH_CREATURE_PREVIEW: () => ({ current, active, draws, view: {...view}, phase: phase(), wire: wire.checked,
    running: !paused, clip: pick.value, panes: panes.map(p => p.report()) }) });
  connectWorkspace(visible => {
    if (visible === active) return;
    active = visible;
    if (!active) cancelAnimationFrame(raf);
    else {
      for (const pane of panes) pane.engine.resize();
      last = prev = performance.now();
      raf = requestAnimationFrame(frame);
    }
  });
  raf = requestAnimationFrame(frame);
} catch (error) {
  for (const side of ["left","right"]) byId<HTMLOutputElement>("status-"+side).value = "WebGLを起動できません。";
  console.error(error);
}
