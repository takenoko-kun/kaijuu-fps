import {
  ARMOR_SLOTS, ARMOR_TYPES, armorPieceDef, armorRecipe, equippedArmorDefense,
  getArmorSlotKind, type ArmorCatalog, type ArmorRecipe, type ArmorKind, type ArmorKit,
} from "./armor-kit";

export type ArmorWorkshopMode = "inventory" | "forge";
const GLYPHS: Record<ArmorKind, string> = {
  head:"M4 15v-3c0-5 3-8 8-8s8 3 8 8v3h-4v-4H8v4H4Zm3 3h10l2-3M8 11V9m8 2V9",
  body:"m8 4-4 2-2 6 4 2 1-2v8h10v-8l1 2 4-2-2-6-4-2-2 4h-4L8 4Zm4 6v10",
  hand:"M7 20v-4l-3-4c-1-2 1-3 2-2l3 3V5a1 1 0 0 1 2 0v5-6a1 1 0 0 1 2 0v6-5a1 1 0 0 1 2 0v6-4a1 1 0 0 1 2 0v7l-2 6H7Z",
  legs:"M6 4h12l2 16h-6l-2-12-2 12H4L6 4Zm0 3h12",
  feet:"M7 4h7v9l6 2 1 3v2H4v-4l3-4V4Zm-3 13h16m-9-8h3m-3 3h3",
  neck:"M4 4c0 6 3 10 8 12 5-2 8-6 8-12M9 17l3-3 3 3-3 4-3-4Z",
  ring:"M9 3h6l2 3-5 4-5-4 2-3Zm7 7a6 6 0 1 1-8 0",
};
const icon = (kind: ArmorKind) =>
  `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="${GLYPHS[kind]}"/></svg>`;
export const armorDefLabel = (value: number) =>
  value.toLocaleString("ja-JP",{maximumFractionDigits:1});

type Workshop = {
  catalog: ArmorCatalog; kit: ArmorKit; mode: ArmorWorkshopMode; target: string;
  lv: number; atBase: boolean;
  afford: (recipe:ArmorRecipe) => boolean;
  costHtml: (recipe:ArmorRecipe) => string;
  button: (text:string, action:string, disabled?:boolean, primary?:boolean) => string;
};
export function renderArmorWorkshop(data: Workshop) {
  const { catalog, kit, mode, target, lv, atBase, afford, costHtml, button } = data;
  const targetKind = getArmorSlotKind(target);
  const isForge = mode === "forge";
  const pieceList = [...catalog.values()]
    .filter(item => (!targetKind || targetKind === item.kind) && (isForge ? !item.starter : kit.owned[item.id]))
    .sort((a,b) => a.lv - b.lv);
  const title = isForge ? "製造・強化" : "所持防具";
  const selection = ARMOR_SLOTS.find(slot => slot.id === target)?.name ?? "すべて";
  const switcher = (id: ArmorWorkshopMode, name:string) =>
    `<button type="button" data-action="armor-view:${id}" aria-pressed="${id === mode}">${name}</button>`;
  const loadout = ARMOR_SLOTS.map(slot => {
    const id = kit.equipped[slot.id];
    const item = id ? catalog.get(id) : undefined;
    const rank = id ? kit.owned[id] : 0;
    return `<div class="armor-slot armour-${slot.id}${item ? " filled" : ""}">
     <button class="armor-slot-pick" type="button" data-action="armor-filter:${slot.id}" aria-pressed="${target === slot.id}">${icon(slot.kind)}
      <span><b>${slot.name}</b><small>${item ? item.name + (rank>1?" +"+(rank-1):"") : "空き"}</small></span></button>
     ${item ? `<button type="button" class="armor-unequip" data-action="armor-remove:${slot.id}" aria-label="${slot.name}の装備を外す">外す</button>` : ""}
     </div>`;
  }).join("");
  const cards = pieceList.map(item => {
    const rank = kit.owned[item.id] || 0;
    const equipped = ARMOR_SLOTS.find(slot => kit.equipped[slot.id] === item.id);
    const slots = ARMOR_SLOTS.filter(slot => slot.kind === item.kind && (!targetKind || slot.id === target));
    const cost = armorRecipe(item, rank);
    const controls = isForge ?
      costHtml(cost) + '<div class="row">' + button(rank?"強化":"製造", `armor-forge:${item.id}`, !atBase || lv < item.lv || !afford(cost), true) + "</div>" :
      '<div class="row armor-item-actions">' + slots.map(slot => button(equipped?.id === slot.id ? "装備中" :
        slot.name + (item.kind === "hand" || item.kind === "ring" ? (equipped?"へ移す":"に装備") : "に装備"),
        `armor-equip:${slot.id}:${item.id}`, equipped?.id === slot.id, true)).join("") + "</div>";
    return `<article class="item armor-piece ${equipped?"equipped":rank?"owned":""}" data-armor-id="${item.id}">
      <div class="armor-piece-title">${icon(item.kind)}<h3>${item.name}${rank>1?" +"+(rank-1):""}</h3></div>
      <div class="desc">${item.region} ／ ${ARMOR_TYPES[item.kind]}${equipped ? ` ／ ${equipped.name}に装備中` : ""}</div>
      <div class="row between"><strong class="armor-piece-def">防御 ${armorDefLabel(armorPieceDef(item, rank))}${isForge&&rank?` → ${armorDefLabel(armorPieceDef(item,rank+1))}`:""}</strong>${isForge?`<span class="tiny">必要 Lv.${item.lv}</span>`:""}</div>
      ${controls}</article>`;
  }).join("");
  return `<div class="armor-workshop"><aside class="armor-loadout" aria-label="防具の装備枠">
    <div class="armor-loadout-head"><h3>現在の装備</h3><b>装備防御 ${armorDefLabel(equippedArmorDefense(catalog, kit))}</b></div>
    <div class="armor-slot-grid">${loadout}</div>
    <p class="tiny">手と指輪は左右共通です。同じ防具はどちらか一方に装備できます。</p>
   </aside>
   <section class="armor-stock" aria-label="防具インベントリ"><div class="armor-toolbar">
    <div class="armor-views" role="group" aria-label="防具工房の表示">${switcher("inventory","インベントリ")}${switcher("forge","製造・強化")}</div>
    <button type="button" class="armor-clear" data-action="armor-filter:all" aria-pressed="${!targetKind}">すべて表示</button>
   </div>
   <h3>${title} <span class="tiny">${selection} ・ ${pieceList.length} 件</span></h3>
   ${isForge && !atBase ? '<p class="tiny">製造・強化は開拓者の町で行えます。</p>' : ""}
   ${cards ? `<div class="armor-card-list">${cards}</div>` : `<p class="notice">この部位の所持防具はありません。「製造・強化」から作れます。</p>`}
   </section></div>`;
}
