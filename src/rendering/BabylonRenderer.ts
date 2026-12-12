import {
  Engine, Scene, FreeCamera, Vector3, Color3, Color4, Mesh,
  VertexData, DynamicTexture, StandardMaterial, Texture, Material,
  HemisphericLight, DirectionalLight
} from "@babylonjs/core";
import "@babylonjs/core/Meshes/thinInstanceMesh";
import { WeaponViewModels, type WeaponModelPose } from "./WeaponViewModels";
import { CreatureVisuals } from "./CreatureVisuals";
import { PioneerResidentVisuals, type ResidentMotion } from "./PioneerResidentVisuals";

import { PioneerBuildingVisuals } from "./PioneerBuildingVisuals";
import { ValleyWaterMaterial } from "./ValleyWater";
import { townFallbackShape } from "../world/pioneer-town.js";

type Instance = { m: ArrayLike<number>; c: ArrayLike<number> };
type Group = Record<string, Instance[]>;
type Store = Record<string, Batch>;
type Batch = { mesh: Mesh; matrices: Float32Array; colors: Float32Array; capacity: number };
type CameraPose = { eye: number[]; target: number[]; fov: number };
type Environment = { sky: number[]; fog: number; sun: number[]; light: number[]; clock: number; day: number };
type Options = {
  canvas: HTMLCanvasElement;
  geometry: Record<string, ArrayLike<number>>;
  atlas: HTMLCanvasElement;
  weaponAtlas: HTMLCanvasElement;
  environment: Environment;
};

/**
 * Transitional renderer for the old procedural geometry/instance contract.
 * World simulation, collisions, UI and saves stay in the legacy runtime.
 * The region-0 GLB actors use the same gameplay contract; physics stays unchanged.
 */
export class BabylonRenderer {
  readonly backend = "Babylon.js (migration)";
  readonly gl = { DYNAMIC_DRAW: 35048, STATIC_DRAW: 35044 };
  readonly static: Store = {};
  readonly dynamic: Store = {};
  readonly weapon: Store = {};
  readonly engine: Engine;
  readonly scene: Scene;
  readonly creatures: CreatureVisuals;
  private readonly residents: PioneerResidentVisuals;
  private readonly buildings: PioneerBuildingVisuals;
  readonly weaponScene: Scene;
  private readonly weaponModels: WeaponViewModels;
  private readonly camera: FreeCamera;
  private readonly weaponCamera: FreeCamera;
  private readonly worldMaterial: StandardMaterial;
  private readonly weaponMaterial: StandardMaterial;
  private readonly shadowMaterial: StandardMaterial;
  private readonly sun: DirectionalLight;
  private terrain?: Mesh;
  private valleyWater?: Mesh;
  private valleyMaterial?: ValleyWaterMaterial;

  constructor(private readonly options: Options) {
    this.engine = new Engine(options.canvas, false, { stencil: true, preserveDrawingBuffer: false }, false);
    this.scene = this.makeScene();
    this.scene.animationsEnabled = false; // The shared game clock scrubs creature clips.
    this.creatures = new CreatureVisuals(this.scene);
    this.residents = new PioneerResidentVisuals(this.scene);
    this.buildings = new PioneerBuildingVisuals(this.scene,(id,enabled)=>{
      const prefix="town-fallback:"+id+":";
      for(const [key,batch] of Object.entries(this.static)){
        if(key.startsWith(prefix))batch.mesh.setEnabled(enabled&&batch.mesh.thinInstanceCount>0);
      }
    });
    this.weaponScene = this.makeScene();
    this.weaponModels = new WeaponViewModels(this.weaponScene);
    this.weaponScene.autoClear = false;
    this.weaponScene.autoClearDepthAndStencil = true;
    this.camera = this.makeCamera(this.scene, "world", 0.06, 5200);
    this.weaponCamera = this.makeCamera(this.weaponScene, "weapon", 0.025, 12);
    this.sun = this.addLights(this.scene);
    this.addLights(this.weaponScene);
    this.worldMaterial = this.material(this.scene, "world", options.atlas);
    this.weaponMaterial = this.material(this.weaponScene, "weapon", options.weaponAtlas);
    this.weaponMaterial.specularColor = new Color3(0.46, 0.46, 0.46);
    this.weaponMaterial.specularPower = 56;
    this.shadowMaterial = new StandardMaterial("shadow", this.scene);
    this.shadowMaterial.disableLighting = true;
    this.shadowMaterial.emissiveColor = new Color3(0.045, 0.055, 0.06);
    this.shadowMaterial.alpha = 0.25;
    this.shadowMaterial.disableDepthWrite = true;
    this.shadowMaterial.backFaceCulling = false;
    this.shadowMaterial.transparencyMode = Material.MATERIAL_ALPHABLEND;
    this.scene.fogMode = Scene.FOGMODE_EXP2;
  }

  private makeScene(): Scene {
    const scene = new Scene(this.engine);
    scene.useRightHandedSystem = true;
    scene.skipPointerMovePicking = true;
    return scene;
  }

  private makeCamera(scene: Scene, name: string, minZ: number, maxZ: number): FreeCamera {
    const camera = new FreeCamera(name, new Vector3(0, 1.66, 0), scene);
    camera.minZ = minZ;
    camera.maxZ = maxZ;
    scene.activeCamera = camera;
    // Legacy input is authoritative; never attach Babylon's camera controls.
    return camera;
  }

  private addLights(scene: Scene): DirectionalLight {
    const ambient = new HemisphericLight("ambient", new Vector3(0, 1, 0), scene);
    ambient.groundColor = new Color3(0.48, 0.46, 0.36);
    ambient.intensity = 0.8;
    const sun = new DirectionalLight("sun", new Vector3(0.5, -1, -0.7), scene);
    sun.diffuse = new Color3(1, 0.93, 0.83);
    sun.intensity = 1.15;
    return sun;
  }

  private material(scene: Scene, name: string, source: HTMLCanvasElement): StandardMaterial {
    const texture = new DynamicTexture(name + "-atlas", source, scene, true, Texture.NEAREST_SAMPLINGMODE);
    texture.update(true);
    texture.wrapU = Texture.CLAMP_ADDRESSMODE;
    texture.wrapV = Texture.CLAMP_ADDRESSMODE;
    texture.anisotropicFilteringLevel = 4;
    const material = new StandardMaterial(name, scene);
    material.diffuseTexture = texture;
    material.diffuseColor = Color3.White();
    material.specularColor = new Color3(0.08, 0.08, 0.08);
    material.backFaceCulling = false;
    return material;
  }

  private createMesh(name: string, data: ArrayLike<number>, scene: Scene): Mesh {
    const count = Math.floor(data.length / 11);
    const positions = new Float32Array(count * 3);
    const normals = new Float32Array(count * 3);
    const uvs = new Float32Array(count * 2);
    const colors = new Float32Array(count * 4);
    const indices = count > 65535 ? new Uint32Array(count) : new Uint16Array(count);
    for (let i = 0; i < count; i++) {
      const n = i * 11, p = i * 3, u = i * 2, c = i * 4;
      positions[p] = data[n]; positions[p+1] = data[n+1]; positions[p+2] = data[n+2];
      normals[p] = data[n+3]; normals[p+1] = data[n+4]; normals[p+2] = data[n+5];
      uvs[u] = data[n+6]; uvs[u+1] = data[n+7];
      colors[c] = data[n+8]; colors[c+1] = data[n+9]; colors[c+2] = data[n+10]; colors[c+3] = 1;
      indices[i] = i;
    }
    const mesh = new Mesh(name, scene);
    const vertices = new VertexData();
    vertices.positions = positions; vertices.normals = normals; vertices.uvs = uvs;
    vertices.colors = colors; vertices.indices = indices;
    vertices.applyToMesh(mesh);
    mesh.isPickable = false;
    return mesh;
  }

  setTerrain(data: ArrayLike<number>): void {
    this.terrain?.dispose();
    this.terrain = this.createMesh("terrain", data, this.scene);
    this.terrain.material = this.worldMaterial;
  }

  setValleyWater(data: ArrayLike<number>): void {
    this.valleyWater?.dispose();
    this.valleyWater=undefined;
    if (!data.length) return;
    this.valleyMaterial ??= new ValleyWaterMaterial(this.scene);
    this.valleyWater=this.createMesh("grassland-creek",data,this.scene);
    this.valleyWater.material=this.valleyMaterial;
  }

  update(group: Group, store: Store, _usage?: number): void {
    const isWeapon = store === this.weapon;
    const scene = isWeapon ? this.weaponScene : this.scene;
    for (const [key, batch] of Object.entries(store)) {
      if (!group[key]?.length) { batch.mesh.setEnabled(false); batch.mesh.thinInstanceCount=0; }
    }
    for (const [key, entries] of Object.entries(group)) {
      const data = this.options.geometry[townFallbackShape(key)];
      if (!entries.length || !data) continue;
      let batch = store[key];
      let needsBuffers = false;
      if (!batch || batch.capacity < entries.length) {
        batch?.mesh.dispose();
        const capacity = Math.max(8, 2 ** Math.ceil(Math.log2(entries.length)));
        const mesh = this.createMesh(key, data, scene);
        mesh.material = isWeapon ? this.weaponMaterial : key === "shadow" ? this.shadowMaterial : this.worldMaterial;
        // Static chunks and dynamic actors use the old runtime's distance filtering.
        mesh.alwaysSelectAsActiveMesh = true;
        batch = store[key] = { mesh, capacity, matrices: new Float32Array(capacity*16), colors: new Float32Array(capacity*4) };
        needsBuffers = true;
      }
      for (let i = 0; i < entries.length; i++) {
        batch.matrices.set(entries[i].m, i*16);
        const c = entries[i].c;
        batch.colors[i*4] = c[0]; batch.colors[i*4+1] = c[1]; batch.colors[i*4+2] = c[2]; batch.colors[i*4+3] = 1;
      }
      if (needsBuffers) {
        batch.mesh.thinInstanceSetBuffer("matrix", batch.matrices, 16, false);
        batch.mesh.thinInstanceSetBuffer("color", batch.colors, 4, false);
      } else {
        batch.mesh.thinInstanceBufferUpdated("matrix");
        batch.mesh.thinInstanceBufferUpdated("color");
      }
      batch.mesh.thinInstanceCount = entries.length;
      batch.mesh.setEnabled(true);
    }
  }

  setStatic(group: Group): void {
    this.update(group, this.static);
    this.residents.sync(group);
    this.buildings.sync(group);
  }
  setDynamic(group: Group): void { this.update(group, this.dynamic); }
  setWeaponModel(id: string | null, pose?: WeaponModelPose): boolean { return this.weaponModels.update(id, pose); }
  updateResidents(motions: ResidentMotion[], nearby: boolean): void { this.residents.update(motions, nearby); }
  isResidentReady(id: string): boolean { return this.residents.ready(id); }
  resize(_width: number, _height: number, scale: number): void {
    this.engine.setHardwareScalingLevel(1 / Math.max(0.25, scale));
    this.engine.resize();
  }

  private pose(camera: FreeCamera, pose: CameraPose, fov: number): void {
    camera.position.set(pose.eye[0], pose.eye[1], pose.eye[2]);
    camera.setTarget(new Vector3(pose.target[0], pose.target[1], pose.target[2]));
    camera.fov = fov * Math.PI / 180;
  }

  render(pose: CameraPose): void {
    const e = this.options.environment;
    this.scene.clearColor = new Color4(e.sky[0], e.sky[1], e.sky[2], 1);
    this.scene.fogColor = new Color3(e.sky[0], e.sky[1], e.sky[2]);
    this.scene.fogDensity = 0.00048 + e.fog * 0.003;
    this.sun.direction.set(-e.sun[0], -e.sun[1], -e.sun[2]);
    this.pose(this.camera, pose, pose.fov);
    if(this.valleyWater) this.valleyMaterial?.frame(pose.eye,e.sky,e.sun,e.clock,e.day,this.scene.fogDensity);
    this.scene.render();
    this.pose(this.weaponCamera, pose, 70);
    this.weaponScene.render();
  }

  dispose(): void {
    this.creatures.dispose();
    this.residents.dispose();
    this.buildings.dispose();
    this.weaponModels.dispose();
    this.scene.dispose();
    this.weaponScene.dispose();
    this.engine.dispose();
  }
}
