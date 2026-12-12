import { fetchPackedCreature as fetchPackedGlb } from "../preview/packed-creature";
import type { BuildingViewer } from "../buildings/building-model";
import { weaponArtAssets } from "../game/weapon-art-assets";
import {
  countIntegratedWeaponProduction, countReadyWeaponProduction, countWiredWeaponProduction, filterWeaponProductionEntries, getWeaponProductionSteps,
  weaponProductionCategoryCounts, weaponProductionEntries, type WeaponProductionEntry,
} from "./weapon-production-data";

function element<K extends keyof HTMLElementTagNameMap>(tag: K, className = "", text = "") {
  const result = document.createElement(tag);
  if (className) result.className = className;
  if (text) result.textContent = text;
  return result;
}

function makeCurrentPreview(row: WeaponProductionEntry, compact = false) {
  const picture = element("img");
  picture.width = 640;
  picture.height = 320;
  picture.loading = compact ? "lazy" : "eager";
  picture.decoding = "async";
  picture.alt = compact ? "" : `${row.name}の現行ゲームモデルを撮影した静止画`;
  picture.src = weaponArtAssets[row.id];
  return picture;
}

type Stage = ReturnType<typeof getWeaponProductionSteps>[number];

function createModelPreview(name: string, stages: readonly Stage[]) {
  const models = stages.flatMap(step => step.glb ? [{ ...step, glb: step.glb }] : []);
  if (!models.length) return null;
  const box = element("section", "weapon-production-3d");
  const controls = element("div", "weapon-production-model-controls");
  const open = element("button", "", "3Dプレビューを開く");
  const reset = element("button", "", "視点を戻す");
  const download = element("a", "", "GLBを保存");
  const choose = element("select");
  const chooseLabel = element("label", "", "表示モデル");
  const status = element("p", "weapon-production-model-status");
  const downloadStatus = element("p", "weapon-production-model-status");
  const canvas = element("canvas");
  canvas.setAttribute("aria-label", name + "の3Dプレビュー");
  canvas.hidden = true;
  reset.hidden = true;
  open.type = reset.type = "button";
  open.setAttribute("aria-expanded", "false");
  status.setAttribute("role", "status");
  downloadStatus.setAttribute("role", "status");
  for (const [index, model] of models.entries()) choose.append(new Option(model.label, String(index)));
  const defaultIndex = Math.max(0, models.findIndex(model => model.id === "game"));
  choose.value = String(defaultIndex);
  chooseLabel.hidden = models.length <= 1;
  chooseLabel.append(choose);
  controls.append(chooseLabel, open, reset, download);
  box.append(element("h3", "", "実モデル比較"), controls, canvas, status, downloadStatus);
  let viewer: BuildingViewer | undefined;
  let expanded = false;
  let revision = 0;
  let reader: AbortController | undefined;
  let saving = false;

  function currentModel() { return models[Number(choose.value)] ?? models[defaultIndex]; }

  function syncLink() {
    const model = currentModel();
    download.href = model.glb.src + (model.glb.packed ? ".gz" : "");
    download.download = model.glb.filename + (model.glb.packed ? ".gz" : "");
    downloadStatus.textContent = "";
    download.textContent = model.label + "のGLBを保存";
  }

  function close() {
    revision++;
    reader?.abort();
    reader = undefined;
    expanded = false;
    viewer?.dispose();
    viewer = undefined;
    canvas.hidden = true;
    reset.hidden = true;
    status.textContent = "";
    open.textContent = "3Dプレビューを開く";
    open.setAttribute("aria-expanded", "false");
  }

  async function load() {
    const model = currentModel();
    const ticket = ++revision;
    reader?.abort();
    const request = new AbortController();
    reader = request;
    status.textContent = "3Dモデルを読み込み中…";
    reset.hidden = true;
    try {
      const { BuildingViewer } = await import("../buildings/building-model");
      if (!expanded || ticket !== revision) return;
      canvas.hidden = false;
      viewer ??= new BuildingViewer(canvas);
      viewer.clear();
      const url = new URL(model.glb.src, location.href);
      const bytes = model.glb.packed ? await fetchPackedGlb(url, request.signal) : undefined;
      if (!expanded || ticket !== revision) return;
      const triangles = await viewer.load(url, bytes);
      if (!expanded || ticket !== revision || triangles === undefined) return;
      if (model.measuredTriangles !== undefined && triangles !== model.measuredTriangles) {
        viewer.clear();
        canvas.hidden = true;
        status.textContent = "登録した面数とGLBの面数が一致しません。";
        return;
      }
      reset.hidden = false;
      viewer.setRunning(true);
      status.textContent = `${triangles.toLocaleString("ja-JP")} Tris｜ドラッグで回転、ホイールで拡大縮小。`;
    } catch {
      if (!expanded || ticket !== revision) return;
      viewer?.dispose();
      viewer = undefined;
      canvas.hidden = true;
      status.textContent = model.image
        ? "この環境では3Dを表示できません。上の撮影画像で確認できます。"
        : "この環境では3Dを表示できません。GLBの保存はできます。";
    } finally {
      if (reader === request) reader = undefined;
    }
  }

  download.addEventListener("click", event => {
    const model = currentModel();
    if (!model.glb.packed) return;
    event.preventDefault();
    if (saving) return;
    saving = true;
    downloadStatus.textContent = "GLBを準備中…";
    void (async () => {
      try {
        const data = await fetchPackedGlb(new URL(model.glb.src, location.href));
        const url = URL.createObjectURL(new Blob([new Uint8Array(data)], { type: "model/gltf-binary" }));
        const link = element("a");
        link.href = url;
        link.download = model.glb.filename;
        document.body.append(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 30000);
        if (model === currentModel()) downloadStatus.textContent = "GLBの保存を開始しました。";
      } catch {
        if (model === currentModel()) downloadStatus.textContent = "GLBを準備できませんでした。もう一度お試しください。";
      } finally {
        saving = false;
      }
    })();
  });
  choose.addEventListener("change", () => {
    syncLink();
    if (expanded) void load();
  });
  open.addEventListener("click", () => {
    if (expanded) return close();
    expanded = true;
    open.setAttribute("aria-expanded", "true");
    open.textContent = "3Dプレビューを閉じる";
    void load();
  });
  reset.addEventListener("click", () => viewer?.reset());
  syncLink();
  return { box, close };
}

export function mountWeaponProduction(host: HTMLElement) {
  const group = element("select");
  const query = element("input");
  const list = element("div", "weapon-production-list");
  const detail = element("section", "weapon-production-detail");
  const count = element("span", "weapon-production-matches");
  const filterForm = element("div", "weapon-production-filter");
  const toolbar = element("div", "weapon-production-toolbar");
  const columns = element("div", "weapon-production-columns");
  const heading = element("header", "weapon-production-heading");
  const intro = element("div");
  const totals = weaponProductionEntries.length;
  const integrated = countIntegratedWeaponProduction();
  let selected: string | null = weaponProductionEntries[0]?.id ?? null;
  let closePreview: (() => void) | undefined;
  const closeModel = () => { closePreview?.(); };

  heading.append(intro, element("div", "weapon-production-summary", `新3D ${countReadyWeaponProduction()} / ${totals}　組込 ${countWiredWeaponProduction()}　実画面確認 ${integrated}`));
  intro.append(
    element("h1", "", "武器制作台帳"),
    element("p", "", "左の画像は現行モデル。実在名の12種は、ゲーム用に形を簡略化した外装です。各武器から旧モデルと見比べられます。"),
  );
  const categoryLabel = element("label", "", "カテゴリ");
  group.append(new Option(`すべて（${totals}種）`, ""));
  for (const category of weaponProductionCategoryCounts) {
    group.append(new Option(`${category.name}（${category.count}種）`, String(category.id)));
  }
  categoryLabel.append(group);
  const searchLabel = element("label", "", "武器名・カテゴリ");
  query.type = "search";
  query.autocomplete = "off";
  query.placeholder = "例：ハンドガン";
  searchLabel.append(query);
  count.setAttribute("role", "status");
  filterForm.append(categoryLabel, searchLabel);
  toolbar.append(filterForm, count);
  list.setAttribute("aria-label", "カテゴリ別の武器");
  detail.setAttribute("aria-label", "選択した武器の制作状況");
  columns.append(list, detail);
  host.replaceChildren(heading, toolbar, columns);

  function showDetail(row?: WeaponProductionEntry) {
    closeModel();
    closePreview = undefined;
    detail.replaceChildren();
    if (!row) {
      detail.append(element("p", "", "武器を選ぶと制作状況を確認できます。"));
      return;
    }
    const meta = element("p", "weapon-production-meta", `${row.categoryName} / ${row.standard ? "標準型" : "派生型"}`);
    const figure = element("figure", "weapon-production-figure");
    if (weaponArtAssets[row.id]) figure.append(makeCurrentPreview(row));
    figure.append(element("figcaption", "", weaponArtAssets[row.id] ? "現行ゲームモデルの静止画（比較用）" : "現行モデルの画像は未登録"));
    const stages = element("ol", "weapon-production-stages");
    const steps = getWeaponProductionSteps(row.id);
    for (const step of steps) {
      const item = element("li", "weapon-production-stage");
      const stageHead = element("div", "weapon-production-stage-head");
      const status = element("span", "weapon-production-status", step.statusLabel);
      status.dataset.state = step.status;
      stageHead.append(element("strong", "", step.label), status);
      item.append(stageHead, element("span", "weapon-production-stage-note", step.note));
      if (step.measuredTriangles !== undefined) {
        item.append(element("span", "weapon-production-stage-note", `実測 ${step.measuredTriangles.toLocaleString("ja-JP")} Tris`));
      }
      if (step.image) {
        const stageImage = element("img");
        stageImage.loading = "lazy";
        stageImage.alt = step.image.alt;
        stageImage.src = step.image.src;
        const stageFigure = element("figure", "weapon-production-figure weapon-production-stage-figure");
        stageFigure.append(stageImage, element("figcaption", "", step.image.caption));
        item.append(stageFigure);
      }
      stages.append(item);
    }
    detail.append(meta, element("h2", "", row.name), figure, element("h3", "", "刷新の進捗"), stages);
    const modelPreview = createModelPreview(row.name, steps);
    if (modelPreview) {
      detail.append(modelPreview.box);
      closePreview = modelPreview.close;
    }
  }

  function selectWeapon(row: WeaponProductionEntry) {
    selected = row.id;
    for (const button of list.querySelectorAll("button[data-weapon]")) {
      button.setAttribute("aria-pressed", String((button as HTMLButtonElement).dataset.weapon === row.id));
    }
    showDetail(row);
  }

  function showList() {
    const rows = filterWeaponProductionEntries(group.value ? Number(group.value) : null, query.value);
    count.textContent = `${rows.length} / ${totals}種`;
    list.replaceChildren();
    if (!rows.length) {
      selected = null;
      list.append(element("p", "weapon-production-empty", "条件に合う武器はありません。"));
      showDetail();
      return;
    }
    const active = rows.find(row => row.id === selected) ?? rows[0];
    selected = active.id;
    for (const category of weaponProductionCategoryCounts) {
      const weapons = rows.filter(row => row.categoryId === category.id);
      if (!weapons.length) continue;
      const section = element("section", "weapon-production-group");
      section.append(element("h2", "", category.name));
      for (const row of weapons) {
        const button = element("button", "weapon-production-row");
        button.type = "button";
        button.dataset.weapon = row.id;
        button.setAttribute("aria-pressed", String(row.id === selected));
        if (weaponArtAssets[row.id]) button.append(makeCurrentPreview(row, true));
        button.append(element("strong", "", row.name));
        button.addEventListener("click", () => selectWeapon(row));
        section.append(button);
      }
      list.append(section);
    }
    list.scrollTop = 0;
    showDetail(active);
  }

  group.addEventListener("change", showList);
  query.addEventListener("input", showList);
  showList();
  return closeModel;
}
