import { buildings, categoryNames, phaseOf, phaseNames, assetsFrom, filteredBuildings, type Building, type AssetRow } from "./catalogue";
import type { BuildingViewer } from "./building-model";
import { townModelSource, townModelTransport } from "./visual-assets";
import { connectWorkspace } from "../workspace/bridge";

const el = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const root = new URL("./town-buildings/", location.href);
const query = new URLSearchParams(location.search);
const list = el("building-list"), details = el("building-detail");
const search = el<HTMLInputElement>("building-search"), category = el<HTMLSelectElement>("building-category");
const onlyBuilt = el<HTMLInputElement>("revised-only");
const modelPanel = el("model-panel"), conceptPanel = el("concept-panel"), legacy = el("legacy-info");
const concept = el<HTMLImageElement>("concept-image"), conceptLink = el<HTMLAnchorElement>("concept-link");
const photo = el<HTMLImageElement>("preview-image"), canvas = el<HTMLCanvasElement>("model-canvas");
const modelEmpty = el("model-empty"), status = el("model-status"), reset = el<HTMLButtonElement>("view-reset");
const format = new Intl.NumberFormat("ja-JP", { maximumFractionDigits: 1 });
let assets = new Map<string, AssetRow>();
let selected = buildings.find(b => b.id === query.get("building")) ?? buildings[0];
let shown: Building | undefined;
let viewer: BuildingViewer | undefined;
let revision = 0;
let active = true;
let canShow3D = true;
let modelShown = false;
let modelTransfer: AbortController | undefined;
category.add(new Option("すべての分類", ""));
for (const [key,label] of Object.entries(categoryNames)) category.add(new Option(label,key));

reset.addEventListener("click", () => viewer?.reset());
connectWorkspace(on => {
  active = on;
  viewer?.setRunning(active && modelShown);
});
addEventListener("pagehide", event => {
  if (event.persisted) {viewer?.setRunning(false);return;}
  revision++;
  modelTransfer?.abort();
  viewer?.dispose();
  viewer = undefined;
});
addEventListener("pageshow", () => viewer?.setRunning(active && modelShown));

function row(b: Building) {
  const phase = phaseOf(assets.get(b.id));
  const button = document.createElement("button");
  button.type = "button";
  button.className = "building-row";
  button.dataset.id = b.id;
  button.setAttribute("aria-controls", "building-detail");
  button.toggleAttribute("aria-current", b === shown);
  if (b === shown) button.setAttribute("aria-current", "true");
  const name = document.createElement("strong");
  name.textContent = b.name;
  const labels = document.createElement("span");
  labels.className = "row-notes";
  const area = document.createElement("span");
  area.textContent = categoryNames[b.category];
  const state = document.createElement("span");
  state.dataset.phase = phase;
  state.textContent = phaseNames[phase];
  labels.append(area,state);
  button.append(name,labels);
  button.onclick = () => {
    selected = b;
    list.querySelector('[aria-current="true"]')?.removeAttribute("aria-current");
    button.setAttribute("aria-current", "true");
    if (shown !== b) {
      shown = b;
      showDetail(b);
    }
  };
  return button;
}
function renderList(force = false) {
  const matches = filteredBuildings(assets,search.value,category.value,onlyBuilt.checked);
  const next = matches.includes(selected) ? selected : matches[0];
  if (force || next !== shown) {
    shown = next;
    if (next) showDetail(next);
    else clearModel();
  }
  details.hidden = !next;
  el("result-count").textContent = matches.length + "件";
  list.replaceChildren(...matches.map(row));
  if (!matches.length) {
    const empty = document.createElement("p");
    empty.className = "empty";
    empty.textContent = "条件に合う建物がありません。";
    list.append(empty);
  }
}
function dataFact(key: string, value: string) {
  const box = document.createElement("div"), term=document.createElement("dt"), text=document.createElement("dd");
  term.textContent=key;
  text.textContent=value;
  box.append(term,text);
  return box;
}
function clearModel() {
  revision++;
  modelTransfer?.abort();
  modelTransfer = undefined;
  viewer?.clear();
  modelShown = false;
  canvas.hidden = true;
  reset.hidden = true;
  photo.hidden = true;
  photo.onerror = null;
  photo.removeAttribute("src");
  modelEmpty.hidden = true;
}
function showDetail(b: Building) {
  clearModel();
  const ticket = revision;
  const asset = assets.get(b.id);
  const phase = phaseOf(asset);
  el("building-category-label").textContent = categoryNames[b.category];
  el("building-name").textContent = b.name;
  const badge = el("building-state");
  badge.textContent = phaseNames[phase];
  badge.dataset.phase = phase;
  el("building-role").textContent = b.role;
  const facts = el("building-facts");
  facts.replaceChildren(dataFact("場所",b.area),
    dataFact("設置寸法",format.format(b.width)+" × "+format.format(b.depth)+" m"));
  if (asset?.triangles) facts.append(dataFact("ゲーム用 三角形",format.format(asset.triangles)));
  if (asset?.masterTriangles) facts.append(dataFact("制作原本 三角形",format.format(asset.masterTriangles)));
  if (asset?.triangles && asset.masterTriangles && asset.masterTriangles > asset.triangles)
    facts.append(dataFact("ポリゴン削減",format.format(100*(1-asset.triangles/asset.masterTriangles))+"%"));
  conceptPanel.hidden = !asset?.concept;
  modelPanel.hidden = !asset?.model && !asset?.preview;
  legacy.hidden = !conceptPanel.hidden || !modelPanel.hidden;
  concept.onerror = null;
  if (asset?.concept) {
    concept.onerror = () => {
      if (ticket !== revision) return;
      conceptPanel.hidden = true;
      legacy.hidden = !modelPanel.hidden;
    };
    concept.alt = b.name + "のデザイン画";
    conceptLink.href = new URL(asset.concept,root).href;
    concept.src = conceptLink.href;
  } else {
    concept.removeAttribute("src");
    conceptLink.removeAttribute("href");
  }
  if (asset?.preview) {
    photo.onerror = () => {
      if (ticket !== revision) return;
      photo.hidden = true;
      modelEmpty.hidden = modelShown;
    };
    photo.alt = b.name + "のゲーム用3Dモデルを撮影した画像";
    photo.src = new URL(asset.preview,root).href;
    photo.hidden = false;
  } else modelEmpty.hidden = false;
  if (!asset?.model) {
    status.textContent = asset?.preview ? "モデルの撮影画像" : "";
    return;
  }
  status.textContent = "3Dモデルを読み込み中…";
  void loadModel(asset.model,asset.packed===true,ticket);
}
async function loadModel(filename: string, packed: boolean, ticket: number) {
  try {
    if (!canShow3D) throw new Error("no WebGL");
    if (!viewer) {
      const { BuildingViewer, UnsupportedWebGL } = await import("./building-model");
      if (ticket !== revision) return;
      try {
        viewer = new BuildingViewer(canvas);
      } catch (error) {
        if (error instanceof UnsupportedWebGL) canShow3D = false;
        throw error;
      }
    }
    if (ticket !== revision) return;
    const transport = townModelTransport(root,filename,packed);
    const transfer = new AbortController();
    modelTransfer = transfer;
    const source = await townModelSource(transport,transfer.signal);
    if (ticket !== revision) return;
    const triangles = await viewer.load(transport.url,typeof source === "string" ? undefined : source);
    if (ticket !== revision || triangles === undefined) return;
    photo.hidden = true;
    modelEmpty.hidden = true;
    canvas.hidden = false;
    reset.hidden = false;
    modelShown = true;
    viewer.setRunning(active);
    status.textContent = "ドラッグ・矢印キーで回転。ホイール・ピンチ・＋／－で拡大縮小。";
  } catch {
    if (ticket !== revision) return;
    modelEmpty.hidden = !photo.hidden;
    status.textContent = photo.hidden ? "この環境では3Dを表示できません。" :
      "この環境では3Dを表示できないため、モデルの撮影画像を表示しています。";
  }
}
for (const input of [search,category,onlyBuilt]) input.addEventListener(input === search ? "input" : "change", () => renderList());
renderList(true);
fetch(new URL("manifest.json",root)).then(async response => {
  assets=assetsFrom(response.ok ? await response.json() : null);
}).catch(() => {}).finally(() => {
  el("progress").textContent = "改良済み " + buildings.filter(b => phaseOf(assets.get(b.id)) === "built").length + " / " + buildings.length + "棟";
  renderList(true);
});
