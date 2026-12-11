// Armor inventory and equipment rules, independent of rendering and weapon quickslots.
export const ARMOR_SLOTS = [
  { id: "head", name: "頭", kind: "head" },
  { id: "body", name: "服", kind: "body" },
  { id: "rightHand", name: "右手", kind: "hand" },
  { id: "leftHand", name: "左手", kind: "hand" },
  { id: "legs", name: "ズボン", kind: "legs" },
  { id: "feet", name: "靴", kind: "feet" },
  { id: "neck", name: "ネックレス", kind: "neck" },
  { id: "leftRing", name: "指輪左", kind: "ring" },
  { id: "rightRing", name: "指輪右", kind: "ring" },
] as const;
export type ArmorSlot = typeof ARMOR_SLOTS[number]["id"];
export type ArmorKind = typeof ARMOR_SLOTS[number]["kind"];
const SLOT_KINDS = new Map<string, ArmorKind>(ARMOR_SLOTS.map(slot => [slot.id, slot.kind]));
export const ARMOR_TYPES = {
  head: "頭", body: "服", hand: "手（左右共通）", legs: "ズボン",
  feet: "靴", neck: "ネックレス", ring: "指輪（左右共通）",
} as const satisfies Record<ArmorKind, string>;

export type ArmorRecipe = Record<string, number>;
type PreviousArmor = { name: string; def: number; lv: number; cost: ArmorRecipe };
type Region = { name: string; mat: string };
export type ArmorPiece = PreviousArmor & {
  id: string; kind: ArmorKind; zone: number; region: string;
  legacy?: number; starter?: boolean;
};
export type ArmorCatalog = ReadonlyMap<string, ArmorPiece>;
export type ArmorKit = {
  version: 1;
  owned: Record<string, number>;
  equipped: Record<ArmorSlot, string | null>;
};

const SIDE_PIECES = [
  { kind:"head", noun:"の兜", fraction:.12, material:"bone", qty:2 },
  { kind:"hand", noun:"の籠手", fraction:.07, material:"fang", qty:2 },
  { kind:"legs", noun:"の脚衣", fraction:.13, material:"bone", qty:3 },
  { kind:"feet", noun:"のブーツ", fraction:.08, material:"shell", qty:3 },
  { kind:"neck", noun:"の護符", fraction:.08, material:"fang", qty:4 },
  { kind:"ring", noun:"の指輪", fraction:.05, material:"bone", qty:2 },
] as const;
export const STARTER_ARMOR = "body-0";
function rankOf(value: unknown) {
  return typeof value === "number" && Number.isSafeInteger(value) && value > 0 ? value : 0;
}
export function makeArmorCatalog(legacy: PreviousArmor[], regions: Region[]): ArmorCatalog {
  const result = new Map<string, ArmorPiece>();
  for (const [i, item] of legacy.entries()) {
    const zone = Math.max(0, i - 1);
    const id = `body-${i}`;
    result.set(id, { ...item, id, legacy:i, kind:"body", zone, region:i ? regions[zone].name : "初期装備", starter:i === 0 });
    if (!i) continue;
    const region = regions[zone];
    const source = region.mat.replace(/^.*の/, "");
    for (const part of SIDE_PIECES) {
      const id = `${part.kind}-${i}`;
      const cost: ArmorRecipe = {
        [`z${zone}`]: Math.max(2, Math.ceil(item.cost[`z${zone}`] * (part.kind === "neck" ? .8 : .55))),
        [part.material]: part.qty + Math.floor(zone * .5),
        ...(zone >= 4 && part.kind === "neck" ? { core: 1 + Math.floor(zone / 4) } : {}),
      };
      result.set(id, { id, kind:part.kind, name:source + part.noun, region:region.name, zone,
        lv:item.lv, def:Math.round(item.def * part.fraction * 10) / 10, cost });
    }
  }
  const grass = regions[0];
  if (grass) {
    result.set("hand-field", { id:"hand-field", kind:"hand", name:"鋲打ちの籠手",
      region:grass.name, zone:0, lv:1, def:.3, cost:{ shell:3, z0:2 } });
    result.set("ring-field", { id:"ring-field", kind:"ring", name:"牙飾りの指輪",
      region:grass.name, zone:0, lv:1, def:.2, cost:{ fang:3, z0:2 } });
  }
  return result;
}

type SaveArmor = { armor?: unknown; armorSel?: unknown; armorKit?: unknown };
type RawKit = { version?: unknown; owned?: Record<string, unknown>; equipped?: Record<string, unknown> };
export function readArmorKit(catalog: ArmorCatalog, save: SaveArmor): ArmorKit {
  const kit: ArmorKit = {
    version:1, owned:{},
    equipped: { head:null, body:null, rightHand:null, leftHand:null, legs:null,
      feet:null, neck:null, leftRing:null, rightRing:null },
  };
  const raw = save.armorKit as RawKit | undefined;
  const modern = raw?.version === 1;
  const legacy = Array.isArray(save.armor) ? save.armor : [];
  for (const item of catalog.values()) {
    const rank = rankOf(modern ? raw?.owned?.[item.id] :
      item.legacy === undefined ? undefined : legacy[item.legacy]);
    if (rank || item.starter) kit.owned[item.id] = rank || 1;
  }
  const selected = typeof save.armorSel === "number" && Number.isInteger(save.armorSel)
    ? `body-${save.armorSel}` : STARTER_ARMOR;
  const already = new Set<string>();
  for (const slot of ARMOR_SLOTS) {
    const id = modern ? raw?.equipped?.[slot.id] :
      slot.id === "body" ? (kit.owned[selected] ? selected : STARTER_ARMOR) : null;
    const item = typeof id === "string" ? catalog.get(id) : undefined;
    if (!item || item.kind !== slot.kind || !kit.owned[item.id] || already.has(item.id)) continue;
    already.add(item.id);
    kit.equipped[slot.id] = item.id;
  }
  return kit;
}

export function getArmorSlotKind(slot: string): ArmorKind | undefined {
  return SLOT_KINDS.get(slot);
}

export function setArmorSlot(catalog: ArmorCatalog, kit: ArmorKit, slot: string, id: string | null): boolean {
  const kind = getArmorSlotKind(slot);
  if (!kind) return false;
  if (id !== null) {
    const item = catalog.get(id);
    if (item?.kind !== kind || !kit.owned[id]) return false;
  }
  const target = slot as ArmorSlot;
  if (kit.equipped[target] === id) return false;
  if (id !== null) {
    for (const other of ARMOR_SLOTS) {
      if (kit.equipped[other.id] === id) kit.equipped[other.id] = null;
    }
  }
  kit.equipped[target] = id;
  return true;
}

export function armorPieceDef(item: ArmorPiece, rank = 1): number {
  return item.def * (1 + .18 * Math.max(0, rank - 1));
}

export function equippedArmorDefense(catalog: ArmorCatalog, kit: ArmorKit): number {
  let value = 0;
  const counted = new Set<string>();
  for (const slot of ARMOR_SLOTS) {
    const id = kit.equipped[slot.id];
    const item = id ? catalog.get(id) : undefined;
    if (!item || item.kind !== slot.kind || !kit.owned[item.id] || counted.has(item.id)) continue;
    value += armorPieceDef(item, kit.owned[item.id]);
    counted.add(item.id);
  }
  return value;
}

export function armorRecipe(item: ArmorPiece, rank: number): ArmorRecipe {
  if (!rank) return item.cost;
  const scale = item.kind === "body" ? 1 : .65;
  const recipe = {
    shell: Math.ceil((3 + rank * 2) * scale),
    bone: Math.ceil((1 + rank) * scale),
    [`z${item.zone}`]: Math.ceil((2 + rank * 1.5) * scale),
  };
  return rank >= 5 ? { ...recipe, plate:Math.ceil(rank / 3 * scale) } : recipe;
}

export function forgeArmorItem(
  item: ArmorPiece | undefined, kit: ArmorKit, playerLevel: number, atBase: boolean,
  spendMaterials: (cost: ArmorRecipe) => boolean,
): boolean {
  if (!item || !atBase || item.starter || playerLevel < item.lv) return false;
  const rank = kit.owned[item.id] || 0;
  if (rank >= Number.MAX_SAFE_INTEGER || !spendMaterials(armorRecipe(item, rank))) return false;
  kit.owned[item.id] = rank + 1;
  return true;
}
