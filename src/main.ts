import "./game/forge-workshop.css";
import "./game/debug-reset.css";
import "./game/material-icons.css";
import "./game/vehicle-mount.css";
import "./game/armor-workshop.css";
import { BabylonRenderer } from "./rendering/BabylonRenderer";
import { installTone } from "./audio/tone";
import { connectWorkspace } from "./workspace/bridge";
import "@babylonjs/loaders/glTF";

async function boot(): Promise<void> {
  installTone();
  Object.assign(window, { CH_CREATE_RENDERER: (options: ConstructorParameters<typeof BabylonRenderer>[0]) => new BabylonRenderer(options) });
  const runtime = await import("./legacy/runtime.js");
  connectWorkspace(runtime.setWorkspaceActive, true, runtime.setWorkspaceDebug);
}
void boot().catch(error => {
  console.error(error);
  const node = document.getElementById("fatal");
  if (node) {
    node.style.display = "block";
    node.textContent = "Babylon.js 移行版の起動に失敗しました。旧版 index.html を利用してください。\n" + String(error);
  }
});
