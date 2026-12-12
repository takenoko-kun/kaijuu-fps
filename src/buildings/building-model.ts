import { Engine } from "@babylonjs/core/Engines/engine";
import { Scene } from "@babylonjs/core/scene";
import { ArcRotateCamera } from "@babylonjs/core/Cameras/arcRotateCamera";
import { HemisphericLight } from "@babylonjs/core/Lights/hemisphericLight";
import { DirectionalLight } from "@babylonjs/core/Lights/directionalLight";
import { Color3, Color4 } from "@babylonjs/core/Maths/math.color";
import { Vector3 } from "@babylonjs/core/Maths/math.vector";
import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader";
import type { AssetContainer } from "@babylonjs/core/assetContainer";
import "@babylonjs/loaders/glTF";

export class UnsupportedWebGL extends Error {}

export class BuildingViewer {
  private engine: Engine;
  private scene: Scene;
  private camera: ArcRotateCamera;
  private resizeObserver: ResizeObserver;
  private asset?: AssetContainer;
  private request = 0;
  private running = false;
  private home?: { center: Vector3; radius: number; span: number };
  private draw = () => this.scene.render();

  constructor(canvas: HTMLCanvasElement) {
    if (!Engine.isSupported()) throw new UnsupportedWebGL();
    this.engine = new Engine(canvas, true, { preserveDrawingBuffer: false, stencil: false });
    this.engine.setHardwareScalingLevel(1 / Math.min(devicePixelRatio || 1, 1.5));
    this.scene = new Scene(this.engine);
    this.scene.useRightHandedSystem = true;
    this.scene.clearColor = new Color4(.17,.22,.19,1);
    this.camera = new ArcRotateCamera("building-camera", Math.PI*.33, Math.PI*.35, 30, Vector3.Zero(), this.scene);
    this.camera.lowerBetaLimit = .17;
    this.camera.upperBetaLimit = Math.PI*.48;
    this.camera.inertia = .76;
    this.camera.wheelDeltaPercentage = .016;
    this.camera.pinchDeltaPercentage = .012;
    this.camera.panningSensibility = 0;
    this.camera.useNaturalPinchZoom = true;
    this.camera.fov = .63;
    this.camera.inputs.removeByType("ArcRotateCameraKeyboardMoveInput");
    this.camera.attachControl(canvas, false);
    canvas.tabIndex = 0;
    canvas.addEventListener("keydown", e => {
      if (!this.running) return;
      const {alpha,beta,radius} = this.camera;
      const lo = this.camera.lowerRadiusLimit!, hi = this.camera.upperRadiusLimit!;
      if (e.key === "ArrowLeft") this.camera.alpha = alpha + .14;
      else if (e.key === "ArrowRight") this.camera.alpha = alpha - .14;
      else if (e.key === "ArrowUp") this.camera.beta = Math.max(this.camera.lowerBetaLimit!, beta - .09);
      else if (e.key === "ArrowDown") this.camera.beta = Math.min(this.camera.upperBetaLimit!, beta + .09);
      else if (e.key === "+" || e.key === "=") this.camera.radius = Math.max(lo, radius * .90);
      else if (e.key === "-" || e.key === "−") this.camera.radius = Math.min(hi, radius * 1.11);
      else return;
      e.preventDefault();
    });
    const soft = new HemisphericLight("studio-fill", new Vector3(.12,1,.04), this.scene);
    soft.intensity = 1.1;
    soft.groundColor = new Color3(.42,.44,.40);
    const key = new DirectionalLight("studio-key", new Vector3(-.45,-.82,-.65), this.scene);
    key.intensity = 2.15;
    key.diffuse = new Color3(1,.95,.88);
    const rim = new DirectionalLight("studio-rim", new Vector3(.50,-.35,.72), this.scene);
    rim.intensity = 1.10;
    rim.diffuse = new Color3(.83,.90,1);
    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(canvas);
  }

  reset() {
    if (!this.home) return;
    const { center,radius,span } = this.home;
    this.camera.alpha = Math.PI*.33;
    this.camera.beta = Math.PI*.35;
    this.camera.setTarget(center);
    this.camera.radius = radius;
    this.camera.lowerRadiusLimit = span*.32;
    this.camera.upperRadiusLimit = radius*2.45;
    this.camera.minZ = Math.max(.01, span*.003);
    this.camera.maxZ = Math.max(50, radius*7);
    this.camera.inertialAlphaOffset = this.camera.inertialBetaOffset = this.camera.inertialRadiusOffset = 0;
  }

  resize() { if (this.running) this.engine.resize(); }

  setRunning(active: boolean) {
    if (active === this.running) return;
    this.running = active;
    if (active) {
      this.engine.resize();
      this.engine.runRenderLoop(this.draw);
    } else this.engine.stopRenderLoop(this.draw);
  }

  clear() {
    this.request++;
    this.setRunning(false);
    this.asset?.dispose();
    this.asset = undefined;
    this.home = undefined;
  }

  async load(url: URL, bytes?: Uint8Array): Promise<number | undefined> {
    this.clear();
    const request = this.request;
    const asset = await LoadAssetContainerAsync(bytes ?? url.href, this.scene, {
      pluginExtension: ".glb", ...(bytes ? { rootUrl: new URL(".", url).href, name: url.pathname.split("/").at(-1) } : {}),
    });
    if (request !== this.request) {
      asset.dispose();
      return;
    }
    const body = asset.meshes.filter(m => m.getTotalVertices() > 0);
    if (!body.length) {
      asset.dispose();
      throw new Error("立体データがありません。");
    }
    this.asset = asset;
    asset.addAllToScene();
    const lo = new Vector3(Infinity,Infinity,Infinity), hi = new Vector3(-Infinity,-Infinity,-Infinity);
    for (const mesh of body) {
      mesh.computeWorldMatrix(true);
      const box = mesh.getBoundingInfo().boundingBox;
      lo.minimizeInPlace(box.minimumWorld);
      hi.maximizeInPlace(box.maximumWorld);
    }
    const center = lo.add(hi).scale(.5), span = hi.subtract(lo).length();
    if (!Number.isFinite(span) || span < .01) {
      this.clear();
      throw new Error("モデルの大きさを取得できません。");
    }
    this.home = { center, radius: span*1.72, span };
    this.reset();
    return body.reduce((sum, mesh) => sum + (mesh.getTotalIndices() || mesh.getTotalVertices())/3, 0);
  }

  dispose() {
    this.clear();
    this.resizeObserver.disconnect();
    this.scene.dispose();
    this.engine.dispose();
  }
}
