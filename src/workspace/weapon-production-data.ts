import { WEAPON_CATEGORIES } from "../game/weapon-categories";
import { buildWeaponCatalog } from "../game/weapon-workshop";

export const productionSteps = [
  { id: "concept", label: "デザイン画", pending: "未作成", guide: "外観の方向性と一人称で見える面を決める。" },
  { id: "source", label: "高精細3D", pending: "未制作", guide: "造形と材質を仕上げ、制作原本を残す。" },
  { id: "game", label: "ゲーム用モデル", pending: "未制作", guide: "三角形と材質数を抑え、原本との見た目の差を確認する。" },
  { id: "integration", label: "ゲームに反映", pending: "未反映", guide: "装備・照準・持ち替え時の見え方をゲーム内で確認する。" },
] as const;

type ProductionStep = (typeof productionSteps)[number]["id"];
type WorkStatus = "review" | "complete";
export type WeaponMilestone = Partial<Record<ProductionStep, {
  readonly status: WorkStatus;
  readonly note: string;
  readonly image?: { readonly src: string; readonly alt: string; readonly caption: string };
  readonly measuredTriangles?: number;
  readonly glb?: { readonly src: string; readonly filename: string };
}>>;

// Record only produced work here. Current in-game assets aren't new milestones.
export const weaponProductionMilestones: Readonly<Partial<Record<string, WeaponMilestone>>> = {
  "bio-flare": {
    concept: {
      status: "review",
      note: "熔岩の核を怪獣の甲殻で包んだ、腕に装着する生体装備。GPT Imageで制作。",
      image: { src: "./weapon-models/ember-heart-concept.webp", alt: "熾核の生体砲のコンセプト。黒い怪獣の甲殻が琥珀色の核を囲む革巻きの腕装着型。", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review",
      note: "Blenderで造形。重なった甲殻、発光する核、革ベルトを別部品として造形しました。",
      measuredTriangles: 181484,
      image: { src: "./weapon-models/ember-heart-high.webp", alt: "熾核の生体砲の高精細3DをBlenderで撮影", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/ember-heart-high.glb", filename: "ember-heart-high.glb" },
    },
    game: {
      status: "review",
      note: "甲殻と爪の輪郭を残して面数を約95%削減。画像・3Dプレビューで見た目を確認できます。",
      measuredTriangles: 9692,
      image: { src: "./weapon-models/ember-heart-game.webp", alt: "熾核の生体砲のゲーム用軽量3DをBlenderで撮影", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/ember-heart-game.glb", filename: "ember-heart-game.glb" },
    },
  },
};

export const weaponProductionEntries = buildWeaponCatalog(WEAPON_CATEGORIES).map(weapon => ({
  id: weapon.id,
  name: weapon.name,
  categoryId: weapon.i,
  categoryName: WEAPON_CATEGORIES[weapon.i].name,
  standard: weapon.legacy,
  signature: weapon.signature,
}));

export type WeaponProductionEntry = (typeof weaponProductionEntries)[number];

export function normalizeWeaponProductionQuery(query: string) {
  return query.normalize("NFKC").toLocaleLowerCase("ja")
    .replace(/[\u3041-\u3096]/g, c => String.fromCharCode(c.charCodeAt(0) + 0x60))
    .trim();
}

export function filterWeaponProductionEntries(categoryId: number | null, query: string) {
  const terms = normalizeWeaponProductionQuery(query).split(/\s+/).filter(Boolean);
  return weaponProductionEntries.filter(row => {
    if (categoryId !== null && row.categoryId !== categoryId) return false;
    const content = normalizeWeaponProductionQuery([row.name, row.categoryName, row.id, row.signature].join(" "));
    return terms.every(term => content.includes(term));
  });
}

export function getWeaponProductionSteps(id: string) {
  const carried = Object.hasOwn(weaponProductionMilestones, id) ? weaponProductionMilestones[id] : undefined;
  return productionSteps.map(step => {
    const progress = carried?.[step.id];
    return {
      ...step, status: progress?.status ?? "pending",
      statusLabel: progress?.status === "complete" ? "完了" : progress?.status === "review" ? "確認待ち" : step.pending,
      note: progress?.note ?? step.guide,
      image: progress?.image,
      measuredTriangles: progress?.measuredTriangles,
      glb: progress?.glb,
    };
  });
}

export const weaponProductionCategoryCounts = WEAPON_CATEGORIES.map(category => ({
  id: category.i,
  name: category.name,
  count: weaponProductionEntries.filter(row => row.categoryId === category.i).length,
}));

export const countIntegratedWeaponProduction = () =>
  weaponProductionEntries.filter(row => weaponProductionMilestones[row.id]?.integration?.status === "complete").length;
