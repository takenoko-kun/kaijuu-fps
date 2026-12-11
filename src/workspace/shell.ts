import { CHANNEL } from "./bridge";
import { mountWeaponProduction } from "./weapon-production-view";
const views = ["game", "units", "maps", "buildings"] as const;
const ids = [...views, "weapons", "debug"] as const;
type Screen = typeof ids[number];
type View = typeof views[number];
const viewFor = (key: Screen): View | null => key === "weapons" ? null : key === "debug" ? "game" : key;
const sources: Record<View, string> = {
  game: "./babylon.html?workspace=1",
  units: "./creature-preview.html?workspace=1&unit=beetle",
  maps: "./map-preview.html",
  buildings: "./building-preview.html?workspace=1",
};
const titles: Record<View,string> = {game:"COLOSSUS HUNTER ゲーム",units:"敵モデルの3D比較",maps:"マップ一覧と上空ビュー",buildings:"開拓者の町の建物確認"};
const tabs = Object.fromEntries(ids.map(key => [key, document.querySelector<HTMLButtonElement>("#tab-" + key)!])) as Record<Screen, HTMLButtonElement>;
const panels = Object.fromEntries(views.map(key => [key, document.querySelector<HTMLElement>("#panel-" + key)!])) as Record<View, HTMLElement>;
const frames: Partial<Record<View, HTMLIFrameElement>> = {};
const weaponPanel = document.querySelector<HTMLElement>("#panel-weapons")!;
let closeWeaponProductionModel: (() => void) | undefined;
let current: Screen;
function sync(key: View) {
  const target = frames[key]?.contentWindow;
  if (!target) return;
  const active = viewFor(current) === key;
  // The debug tab shares the running game and save rather than booting a second copy.
  if (key === "game") target.postMessage({channel:CHANNEL,type:"debug-view",enabled:current === "debug"}, location.origin);
  target.postMessage({channel:CHANNEL,type:"active",active}, location.origin);
}
function choose(key: Screen, moveFocus = false) {
  current = key;
  const view = viewFor(key);
  const showingWeapons = key === "weapons";
  if (!showingWeapons) closeWeaponProductionModel?.();
  weaponPanel.hidden = !showingWeapons;
  document.body.classList.remove("locked");
  for (const id of ids) {
    tabs[id].setAttribute("aria-selected", String(key === id));
    tabs[id].tabIndex = key === id ? 0 : -1;
  }
  for (const id of views) {
    panels[id].hidden = id !== view;
    if (id !== view) sync(id);
  }
  panels.game.setAttribute("aria-labelledby", key === "debug" ? "tab-debug" : "tab-game");
  // The weapon ledger is an independent read-only DOM view. It works even without WebGL.
  if (view === null) {
    closeWeaponProductionModel ??= mountWeaponProduction(weaponPanel);
    if (moveFocus) tabs[key].focus();
    return;
  }
  if (!frames[view]) {
    const frame = document.createElement("iframe");
    if (view === "maps") frame.sandbox.add("allow-scripts", "allow-same-origin");
    else frame.allow = view === "game" ? "autoplay; fullscreen" : "fullscreen";
    frame.src = sources[view];
    frames[view] = frame;
    panels[view].append(frame);
  } else sync(view);
  frames[view]!.title = key === "debug" ? "デバッグメニュー" : titles[view];
  if (moveFocus) tabs[key].focus();
}
addEventListener("message", event => {
  if (event.origin !== location.origin || event.data?.channel !== CHANNEL) return;
  const key = views.find(id => frames[id]?.contentWindow === event.source);
  if (!key) return;
  if (key === "game" && current === "game" && event.data.type === "open-buildings") {
    choose("buildings", true);
    return;
  }
  if (key === "game" && event.data.type === "reset-game") {
    // Destroy the old runtime only after its reset write has succeeded.
    frames.game?.remove();
    delete frames.game;
    choose("game", true);
    return;
  }
  if (key === "game" && current === "debug" && event.data.type === "close-debug") {
    choose("game", true);
    return;
  }
  if (event.data.type === "ready") sync(key);
  if (key === "game" && current === "game" && event.data.type === "pointer") {
    document.body.classList.toggle("locked", event.data.locked === true);
  }
});
for (const key of ids) {
  tabs[key].addEventListener("click", () => choose(key));
  tabs[key].addEventListener("keydown", e => {
    if (!["ArrowRight","ArrowLeft","Home","End"].includes(e.key)) return;
    e.preventDefault();
    const next = ids[(ids.indexOf(key) + (e.key === "ArrowRight" ? 1 : -1) + ids.length) % ids.length];
    choose(e.key === "Home" ? ids[0] : e.key === "End" ? ids[ids.length - 1] : next, true);
  });
}
addEventListener("pagehide", () => closeWeaponProductionModel?.());
const route = location.hash === "#debug-weapons" ? "#weapons" : location.hash; // Older review links still open the ledger.
choose(ids.find(id => route === "#" + id) ?? "game");
