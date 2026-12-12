import { pioneerBuildings } from "../world/pioneer-town.js";

export const categoryNames = {
  workshop: "工房・整備",
  services: "医療・公共",
  supply: "商店・倉庫",
  housing: "住宅・宿舎",
} as const;
export type Category = keyof typeof categoryNames;
type Entry = [string, Category, string, string];
const roles: Record<string, Entry> = {
  repair: ["車両整備工房", "workshop", "車体の点検や修理を担当する、町でいちばん大きな整備施設。", "北西・車両ヤード"],
  forge: ["鍛冶工房", "workshop", "金属部品を打ち直し、遠征に使う装備を整える工房。", "南西・広場沿い"],
  clinic: ["診療所", "services", "けが人の手当てと休養のための診療施設。", "北東・広場沿い"],
  market: ["市場", "supply", "外から届いた品や日々の物資を並べる町の市場。", "南東・広場沿い"],
  radio: ["無線局", "services", "町の外にいる隊や他の拠点との連絡を受け持つ施設。", "北西・外周"],
  outfit: ["遠征装備店", "supply", "開拓者が遠出に備えて装備や消耗品をそろえる店。", "北東・外周"],
  grain: ["穀物倉庫", "supply", "湿気を避けて穀物や食料を保管する共同倉庫。", "北西・裏通り"],
  storewest: ["西の雑貨店", "supply", "町の住人が日用品や小さな道具をそろえる店。", "西・内通り"],
  westworker: ["整備班の住居", "housing", "整備工房で働く人が暮らす、工房近くの住居。", "西・北側の住宅列"],
  westhouse: ["西通りの民家", "housing", "西通りに面した開拓者の民家。", "西・中央の住宅列"],
  weststore: ["西の資材小屋", "supply", "木箱や板材、予備の道具を一時保管する小屋。", "西・中央外周"],
  weststock: ["西の備蓄庫", "supply", "荷を受け取り、分けて保管するための備蓄施設。", "南西・外周"],
  woodshop: ["木工小屋", "workshop", "板材を切り出し、木箱や建物の修繕材を作る作業場。", "南西・奥の通り"],
  rent: ["貸し宿舎", "housing", "滞在や仮住まいに使う、町の南側の住居。", "南西・南端の通り"],
  tailor: ["仕立て屋", "supply", "外套や布製の装備、日常の衣服を繕う店。", "南東・南端の通り"],
  worker: ["市場通りの民家", "housing", "市場の裏手に建つ、住人の生活のための民家。", "南東・奥の通り"],
  eastrow: ["東端の民家", "housing", "町の東端に並ぶ住宅のうち、いちばん南の民家。", "東・南端の住宅列"],
  eastwork: ["東の作業小屋", "workshop", "町の東側で、道具の手入れや軽作業を行う小屋。", "東・南側の通り"],
  eastyard: ["東の荷さばき小屋", "supply", "運び込んだ物資を仕分ける荷さばき場の小屋。", "東・中央外周"],
  eastinn: ["東通りの宿", "housing", "東通り沿いで旅人や遠征帰りの開拓者が休む宿。", "東・中央の住宅列"],
  eastpantry: ["東の食料品店", "supply", "食材や保存食などを扱う東通りの店。", "北東・外周"],
  northhome: ["北通りの民家", "housing", "北側の通りに面した開拓者の住居。", "北東・北端の住宅列"],
  eastcabin: ["東北の小住宅", "housing", "町外れに建つ、生活に必要なものを備えた小さな家。", "北東・町外れ"],
};
type WorldRow = [string, string, number, number, number, number, number, number, number];
export const buildings = (pioneerBuildings as WorldRow[]).map(([id, kind, x, z, width, depth, height]) => {
  const [name, category, role, area] = roles[id] ?? [id, "housing", "詳細は未登録です。", "開拓者の町"];
  return {id, kind, name, category, role, area, x, z, width, depth, height};
});
export type Building = typeof buildings[number];

export type AssetRow = {
  id: string;
  concept?: string;
  preview?: string;
  model?: string;
  packed?: boolean;
  triangles?: number;
  masterTriangles?: number;
};
export const phaseOf = (asset?: AssetRow) => asset?.model ? "built" : asset?.concept ? "concept" : "existing";
export const phaseNames = { built: "改良済み", concept: "デザイン画あり", existing: "改良前" } as const;
const safeFile = (value: unknown, extensions: string) =>
  typeof value === "string" && new RegExp("^[a-zA-Z0-9][a-zA-Z0-9._-]*\\.(?:" + extensions + ")$","i").test(value) ? value : undefined;
const count = (n: unknown) => typeof n === "number" && Number.isSafeInteger(n) && n > 0 ? n : undefined;
export function assetsFrom(input: unknown): Map<string,AssetRow> {
  const manifest = input as {version?: unknown; buildings?:unknown[]} | null;
  const data = new Map<string,AssetRow>();
  if (manifest?.version !== 1 || !Array.isArray(manifest.buildings)) return data;
  for (const item of manifest.buildings) {
    if (!item || typeof item !== "object") continue;
    const a = item as Record<string, unknown>;
    const id = a.id;
    if (typeof id !== "string" || !buildings.some(b => b.id === id)) continue;
    data.set(id, {
      id, concept: safeFile(a.concept,"webp|png|jpe?g|avif"),
      preview: safeFile(a.preview,"webp|png|jpe?g|avif"),
      model: safeFile(a.model,"glb"), packed: a.packed === true,
      triangles: count(a.triangles), masterTriangles: count(a.masterTriangles),
    });
  }
  return data;
}

export function filteredBuildings(assets: ReadonlyMap<string, AssetRow>, raw: string, category: string, onlyBuilt: boolean) {
  const needle = raw.trim().normalize("NFKC").toLocaleLowerCase("ja");
  return buildings.filter(b =>
    (!category || b.category === category)
    && (!onlyBuilt || phaseOf(assets.get(b.id)) === "built")
    && (!needle || [b.name,b.role,b.area,b.id,categoryNames[b.category]].some(x => x.normalize("NFKC").toLocaleLowerCase("ja").includes(needle)))
  );
}
