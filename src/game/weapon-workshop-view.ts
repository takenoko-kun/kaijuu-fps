// Displays the game catalogue and the existing material-based recipe; does not change economy.
import type { WorkshopWeapon } from "./weapon-workshop";

export type ForgeCategory = { i: number; name: string };
export type ForgeSelection = { category: number | null; weapon: string | null };
type ForgeRegion = { i: number; name: string; names: readonly string[] };
type ForgeModel = {
  categories: readonly ForgeCategory[];
  weapons: readonly WorkshopWeapon[];
  selection: ForgeSelection;
  equipped: string;
  owned: Readonly<Record<string, number>>;
  materials: Readonly<Record<string, number>>;
  level: number;
  atBase: boolean;
  recipe: (weapon: WorkshopWeapon, rank: number) => Record<string, number>;
  materialName: (key: string) => string;
  materialSource: (key: string) => string | undefined;
  reloadTime: (weapon: WorkshopWeapon) => number;
  art: Readonly<Record<string, string>>;
};

export const emptyForgeSelection = (): ForgeSelection => ({ category: null, weapon: null });
const startingWeaponId = "standard-0";
const firstCraftId = "standard-1";

export function navigateForge(selection: ForgeSelection, action: string, key: string,
  categories: readonly ForgeCategory[], weapons: readonly WorkshopWeapon[]): ForgeSelection {
  if (action === "forge-back") return selection.category === null ? selection : emptyForgeSelection();
  if (action === "forge-starter" && selection.category === null) {
    const recommended = weapons.find(w => w.id === firstCraftId);
    if (recommended && categories.some(c => c.i === recommended.i))
      return { category: recommended.i, weapon: recommended.id };
  }
  if (action === "forge-category") {
    const which = categories.find(c => String(c.i) === key);
    return which ? { category: which.i, weapon: null } : selection;
  }
  if (action === "forge-select" && weapons.some(w => w.i === selection.category && w.id === key))
    return { category: selection.category, weapon: key };
  return selection;
}

const standardDescriptions = ["携行しやすく、探索の始めに扱いやすい支給品。", "近距離で動きの速い敵を連射で追いやすい。", "中距離で威力と手数のバランスを取れる主力武器。", "一射で複数の弾が広がる。近距離でまとまって当てやすい。", "長い射程を生かし、遠くから巨獣の部位を狙える。", "連続射撃で攻める重装備。多い装弾数が持ち味。", "範囲攻撃が特徴。まとまった敵や大型の敵を狙いやすい。", "遠くから狙える開拓者のエネルギー兵装。", "高い威力と長い射程を持つ上位の兵装。", "巨獣の素材を取り込んだ、終盤の高威力兵装。"];
const fmt = (value: number) => value.toLocaleString("ja-JP");
const ownedName = (w: WorkshopWeapon, rank: number) => w.name + (rank > 1 ? " +" + (rank - 1) : "");

// Display hints for the existing loot, part breaks, and regional quests in legacy/runtime.js.
// No drop rates or reward logic live here.
export function describeForgeMaterialSource(id: string, regions: readonly ForgeRegion[]): string | undefined {
  const grass = regions.find(r => r.i === 0);
  const grassEnemies = grass?.names.slice(0, 2).join("・");
  const grassHunt = grass && grassEnemies ? `${grass.name}で${grassEnemies}を討伐` : undefined;
  if (/^z(?:0|[1-9]\d*)$/.test(id)) {
    const region = regions.find(r => `z${r.i}` === id);
    if (!region) return;
    const hunt = region.i === 0 && grassHunt ? grassHunt : `${region.name}の敵を討伐`;
    return `${hunt}／町で${region.name}の討伐依頼を報告`;
  }
  switch (id) {
    case "shell": return grassHunt ? `各地の敵を討伐（序盤は${grassHunt}）` : "各地の敵を討伐";
    case "fang": return grassHunt ? `${grassHunt}（確率）／巨獣を討伐` : "通常敵の討伐で確率入手／巨獣を討伐";
    case "bone": return "森林以降の敵・各地の巨獣を討伐／草原の通常敵からはときどき入手";
    case "wing": return "森林の毒羽蟲や雪山の氷翼竜などを討伐／巨獣の翼を破壊";
    case "heart":
    case "core": return "各地の巨獣を討伐";
    case "plate": return "巨獣を討伐、または巨獣の甲殻・胴体を破壊";
    case "limb": return "巨獣の脚を破壊";
    case "tail": return "尾のある巨獣の尾を破壊";
    case "horn": return "巨獣の頭部を破壊";
  }
}

export function renderWeaponWorkshop(m: ForgeModel) {
  const cat = m.categories.find(c => c.i === m.selection.category);
  const list = cat ? m.weapons.filter(w => w.i === cat.i) : [];
  const selected = list.find(w => w.id === m.selection.weapon);
  const recommended = !cat && !m.weapons.some(w => w.id !== startingWeaponId && m.owned[w.id] > 0)
    ? m.weapons.find(w => w.id === firstCraftId && m.categories.some(c => c.i === w.i)) : undefined;
  const navigation = cat ? `
    <button type="button" class="forge-back" data-action="forge-back">カテゴリに戻る</button>
    <h3 id="forge-rail-title">${cat.name}</h3>
    <span class="forge-rail-caption">${list.length}種類</span>
    <div class="forge-rail-list">${list.map(w => {
      const rank = m.owned[w.id] || 0;
      const state = m.equipped === w.id ? "装備中" : rank ? "所持" : "未製造";
      return `<button type="button" class="forge-row" aria-controls="forge-details" aria-pressed="${selected === w}" data-action="forge-select:${w.id}"><strong>${ownedName(w, rank)}</strong><small>必要 Lv.${fmt(w.lv)} <span>${state}</span></small></button>`;
    }).join("")}</div>` : `
    <h3 id="forge-rail-title">武器カテゴリ</h3>
    <div class="forge-rail-list">${m.categories.map(c => `
      <button type="button" class="forge-row forge-category" data-action="forge-category:${c.i}" aria-controls="forge-details"><strong>${c.name}</strong><small>${m.weapons.filter(w => w.i === c.i).length}種</small></button>`).join("")}</div>`;
  const panel = selected ? renderDetails(m, cat!, selected) : `
    <section class="forge-empty" id="forge-details" aria-label="武器詳細">
      <div><p class="eyebrow">PIONEER ARMORY</p><h3>武器の詳細</h3>
      <p class="forge-empty-note">${cat ? "左の一覧から武器を選んでください。" : "まず左の一覧からカテゴリを選んでください。"}</p>
      ${recommended ? `<div class="forge-starter">
        <strong>初めて作るなら ${recommended.name}</strong>
        <p>草原の敵から素材を集められます。製造はLv.${fmt(recommended.lv)}から。</p>
        <button type="button" data-action="forge-starter" aria-controls="forge-details">必要素材を見る</button>
      </div>` : ""}</div>
    </section>`;
  return `<div class="forge-layout"><nav class="forge-rail" aria-labelledby="forge-rail-title">${navigation}</nav>${panel}</div>`;
}

function renderDetails(m: ForgeModel, cat: ForgeCategory, w: WorkshopWeapon) {
  const rank = m.owned[w.id] || 0;
  const equipped = rank > 0 && m.equipped === w.id;
  const materialCosts = Object.entries(m.recipe(w, rank)).filter(([, value]) => value > 0);
  const itemsEnough = materialCosts.every(([id, needed]) => (m.materials[id] || 0) >= needed);
  const block = !m.atBase ? "製造・強化は拠点の鍛冶屋で行えます。" :
    m.level < w.lv ? `ハンターLv.${fmt(w.lv)}以上が必要です。` :
    !itemsEnough ? "素材が足りません。" : "";
  const illustration = m.art[w.id];
  const stats: [string, string][] = [
    ["基礎威力", fmt(Math.round(w.damage * (1 + .16 * Math.max(0, rank - 1)))) + (w.pellets > 1 ? " × " + w.pellets : "")],
    ["装弾数", fmt(w.mag) + " 発"],
    ["射程", fmt(w.range) + " m"],
    ["射撃間隔", w.rate.toFixed(3).replace(/0$/, "") + " 秒"],
    ["装填時間", m.reloadTime(w).toFixed(2) + " 秒"],
  ];
  return `<section class="forge-details" id="forge-details" data-forge-weapon="${w.id}" aria-labelledby="forge-item-title">
    <header class="forge-detail-head"><div><p class="eyebrow">${cat.name}</p><h3 id="forge-item-title">${ownedName(w, rank)}</h3></div><span class="forge-rank">必要 Lv.${fmt(w.lv)}</span></header>
    ${illustration ? `<img class="forge-illustration" src="${illustration}" alt="${w.name}のゲーム内イラスト" width="640" height="320" decoding="async">` : ""}
    <div class="forge-information">
      <div><h4>説明</h4><p class="forge-description">${w.legacy ? standardDescriptions[w.i] ?? w.signature : w.signature}</p></div>
      <div><h4>ゲーム内性能</h4><dl class="forge-stats">${stats.map(([label, value]) => `<div><dt>${label}</dt><dd>${value}</dd></div>`).join("")}</dl></div>
      <div class="forge-recipe">
        <div class="forge-cost-head"><h4>${rank ? "強化費用" : "製造費用"}</h4><span>必要金額：なし（素材のみ）</span></div>
        <ul class="forge-materials" aria-label="必要素材">${materialCosts.map(([id, needed]) => {
          const have = m.materials[id] || 0;
          const shortage = Math.max(0, needed - have);
          const source = m.materialSource(id);
          return `<li class="${shortage ? "forge-short" : ""}"><img src="./material-icons/${id}.webp" alt="" width="28" height="28"><div class="forge-material-info">
            <div class="forge-material-head"><strong>${m.materialName(id)}</strong><span class="forge-material-state">${shortage ? `不足 ${fmt(shortage)}個` : "充足"}</span></div>
            <small>必要 ${fmt(needed)}個 ／ 所持 ${fmt(have)}個</small>
            ${source ? `<small class="forge-material-source">入手先：${source}</small>` : ""}
          </div></li>`;
        }).join("") || "<li>必要素材なし</li>"}</ul>
      </div>
      ${block ? `<p class="forge-block">${block}</p>` : ""}
      <div class="forge-actions">
        ${rank ? `<button type="button" data-action="equip-weapon:${w.id}" ${equipped ? "disabled" : ""}>${equipped ? "装備中" : "装備"}</button>` : ""}
        <button type="button" class="primary" data-action="forge-weapon:${w.id}" ${block ? "disabled" : ""}>${rank ? "強化" : "製造"}</button>
      </div>
    </div>
  </section>`;
}
