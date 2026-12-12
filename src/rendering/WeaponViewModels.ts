import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader.js";
import type { AssetContainer } from "@babylonjs/core/assetContainer.js";
import { TransformNode } from "@babylonjs/core/Meshes/transformNode.js";
import { Matrix, Quaternion } from "@babylonjs/core/Maths/math.vector.js";
import type { Scene } from "@babylonjs/core/scene.js";
import "@babylonjs/loaders/glTF/index.js";
import { simpleWeaponModelFiles } from "../game/weapon-simple-visuals";

const VIEW_MODEL_FILES: Readonly<Record<string, string>> = {
  ...simpleWeaponModelFiles,
  "standard-3": "citadel-ward-game.glb",
  "standard-4": "azure-navigator-game.glb",
  "standard-1": "cicada-lantern-game.glb",
  "standard-2": "dawn-reliquary-game.glb",
  "standard-0": "frontier-issued-game.glb",
  "laser-dawn": "laser-dawn-game.glb",
  "laser-mist": "twilight-mist-game.glb",
  "rail-dusk": "afterglow-game.glb",
  "rail-thunder": "storm-crescent-game.glb",
  "standard-9": "jade-nacre-game.glb",
  "standard-7": "verdant-lantern-game.glb",
  "standard-8": "cinnabar-spine-game.glb",
  "rotor-hail": "frost-trefoil-game.glb",
  "rotor-crag": "quarry-keystone-game.glb",
  "rocket-ember": "ember-bloom-game.glb",
  "rocket-echo": "moon-gong-game.glb",
  "standard-5": "bronze-rosette-game.glb",
  "standard-6": "lilac-lantern-game.glb",
  "bio-flare": "ember-heart-game.glb",
  "bio-night": "voidnight-game.glb",
};
type Slot = { frame?: TransformNode; assets?: AssetContainer; loading?: boolean; retryAfter?: number };
export type WeaponModelPose = readonly number[];

/** Only the first-person display scene uses these meshes. The old model remains until the new one is ready. */
export class WeaponViewModels {
  private readonly slots = new Map<string, Slot>();
  private readonly matrix = Matrix.Identity();
  private activeId: string | null = null;
  private disposed = false;
  private readonly scene: Scene;
  private readonly fetchAsset: (url: string, scene: Scene) => Promise<AssetContainer>;
  constructor(
    scene: Scene,
    fetchAsset: (url: string, scene: Scene) => Promise<AssetContainer> =
      (url, scene) => LoadAssetContainerAsync(url, scene, { pluginExtension: ".glb" }),
  ) {
    this.scene = scene;
    this.fetchAsset = fetchAsset;
  }

  update(id: string | null, pose?: WeaponModelPose): boolean {
    if (this.disposed) return false;
    if (!pose || !id || !Object.hasOwn(VIEW_MODEL_FILES, id)) id = null;
    if (id !== this.activeId) {
      if (this.activeId) this.slots.get(this.activeId)?.frame?.setEnabled(false);
      this.activeId = id;
    }
    if (!id || !pose) return false;
    let slot = this.slots.get(id);
    if (!slot) { slot = {}; this.slots.set(id, slot); }
    if (!slot.frame) {
      if (!slot.loading && (slot.retryAfter ?? 0) <= performance.now()) this.load(id, slot);
      return false;
    }
    Matrix.FromArrayToRef(pose, 0, this.matrix);
    const frame = slot.frame;
    this.matrix.decompose(frame.scaling, frame.rotationQuaternion!, frame.position);
    frame.setEnabled(true);
    return true;
  }

  private load(id: string, slot: Slot) {
    slot.loading = true;
    const url = new URL("./weapon-models/" + VIEW_MODEL_FILES[id], location.href).href;
    void this.fetchAsset(url, this.scene).then(assets => {
      if (this.disposed) { assets.dispose(); return; }
      const tris = assets.meshes.reduce((n, mesh) => n + mesh.getTotalIndices() / 3, 0);
      if (tris < 300 || tris > 12000) { assets.dispose(); throw new Error("Weapon display triangle budget outside expected range."); }
      const frame = new TransformNode("weapon-display:" + id, this.scene);
      frame.rotationQuaternion = Quaternion.Identity();
      frame.setEnabled(false); // Do not render at the world origin while awaiting the next frame.
      const roots = [...assets.rootNodes];
      for (const mesh of assets.meshes) {
        mesh.isPickable = false;
        mesh.alwaysSelectAsActiveMesh = true;
      }
      assets.addAllToScene();
      for (const root of roots) root.parent = frame;
      slot.frame = frame;
      slot.assets = assets;
    }).catch(error => {
      slot.retryAfter = performance.now() + 30000;
      console.warn("Weapon display unavailable; kept the original display.", id, error);
    }).finally(() => { slot.loading = false; });
  }

  dispose() {
    this.disposed = true;
    for (const slot of this.slots.values()) {
      slot.assets?.dispose();
      slot.frame?.dispose(false);
    }
    this.slots.clear();
  }
}
