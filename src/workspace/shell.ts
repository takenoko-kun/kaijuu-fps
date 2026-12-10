import { CHANNEL } from "./bridge";
const ids = ["game", "units", "maps", "buildings"] as const;
type Screen = typeof ids[number];
const sources: Record<Screen, string> = {
  game: "./babylon.html?workspace=1",
  units: "./creature-preview.html?workspace=1&unit=beetle",
  maps: "./map-preview.html",
  buildings: "./building-preview.html?workspace=1",
};
const titles: Record<Screen,string> = {game:"COLOSSUS HUNTER ゲーム",units:"敵モデルの3D比較",maps:"マップ一覧と上空ビュー",buildings:"開拓者の町の建物確認"};
const tabs = Object.fromEntries(ids.map(key => [key, document.querySelector<HTMLButtonElement>("#tab-" + key)!])) as Record<Screen, HTMLButtonElement>;
const panels = Object.fromEntries(ids.map(key => [key, document.querySelector<HTMLElement>("#panel-" + key)!])) as Record<Screen, HTMLElement>;
const frames: Partial<Record<Screen, HTMLIFrameElement>> = {};
let current: Screen;
function send(key: Screen, active: boolean) {
  frames[key]?.contentWindow?.postMessage({channel:CHANNEL,type:"active",active}, location.origin);
}
function choose(key: Screen, moveFocus = false) {
  current = key;
  document.body.classList.remove("locked");
  for (const id of ids) {
    const active = key === id;
    tabs[id].setAttribute("aria-selected", String(active));
    tabs[id].tabIndex = active ? 0 : -1;
    panels[id].hidden = !active;
    if (!active) send(id, false);
  }
  if (!frames[key]) {
    const frame = document.createElement("iframe");
    frame.title = titles[key];
    if (key === "maps") frame.sandbox.add("allow-scripts", "allow-same-origin");
    else frame.allow = key === "game" ? "autoplay; fullscreen" : "fullscreen";
    frame.src = sources[key];
    frames[key] = frame;
    panels[key].append(frame);
  } else send(key, true);
  if (moveFocus) tabs[key].focus();
}
addEventListener("message", event => {
  if (event.origin !== location.origin || event.data?.channel !== CHANNEL) return;
  const key = ids.find(id => frames[id]?.contentWindow === event.source);
  if (!key) return;
  if (key === "game" && current === "game" && event.data.type === "open-buildings") {
    choose("buildings", true);
    return;
  }
  if (event.data.type === "ready") send(key, key === current);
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
choose(ids.find(id => location.hash === "#" + id) ?? "game");
