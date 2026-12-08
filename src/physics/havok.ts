import { Scene, Vector3, HavokPlugin } from "@babylonjs/core";
import HavokPhysics from "@babylonjs/havok";
import wasmUrl from "@babylonjs/havok/lib/esm/HavokPhysics.wasm?url";

/** Opt-in only. Call when a migrated subsystem actually owns physics bodies. */
export async function enableHavok(scene: Scene): Promise<void> {
  if (scene.isPhysicsEnabled()) return;
  const havok = await HavokPhysics({ locateFile: () => wasmUrl });
  scene.enablePhysics(new Vector3(0, -9.81, 0), new HavokPlugin(true, havok));
}
