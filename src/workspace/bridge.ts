export const CHANNEL = "colossus-hunter:workspace";
export function connectWorkspace(setActive: (active: boolean) => void, pointer = false) {
  if (window.parent === window || new URLSearchParams(location.search).get("workspace") !== "1") return;
  const tell = (type: "ready" | "pointer", locked?: boolean) =>
    parent.postMessage({channel: CHANNEL, type, locked}, location.origin);
  addEventListener("message", event => {
    if (event.origin !== location.origin || event.source !== parent) return;
    const d = event.data;
    if (d?.channel === CHANNEL && d.type === "active" && typeof d.active === "boolean") setActive(d.active);
  });
  if (pointer) document.addEventListener("pointerlockchange", () => tell("pointer", !!document.pointerLockElement));
  tell("ready");
}
