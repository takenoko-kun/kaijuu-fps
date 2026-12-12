/** Non-blocking field guidance; the forge, game economy and equipment remain authoritative. */
export const FIRST_HUNT_WEAPON = "standard-1";
const STARTER = "standard-0";
const MILESTONES = [0, 1, 2] as const;

type Weapon = {
  id: string;
  name: string;
  lv: number;
  cost: Record<string,number>;
};
type SaveLike = {
  firstHuntDone?: boolean;
  lv?: number;
  clears?: readonly number[];
  discovered?: readonly number[];
  weaponId?: string;
  ownedWeapons?: Record<string,number>;
  mat?: Record<string,number>;
};
type Field = { playing: boolean; zone: number; nearTown: boolean; nearForge: boolean; isDead?: boolean };
type Guide = {
  stage: "hunt"|"forge"|"equip"|"redeploy"|"complete";
  step: typeof MILESTONES[number];
  title: string;
  text: string;
};
const beyondFirstHunt = (s: SaveLike) => (s.lv ?? 1) >= 7
  || (Array.isArray(s.clears) && s.clears.some(n => Number.isFinite(n) && n > 0))
  || (Array.isArray(s.discovered) && s.discovered.some(n => Number.isInteger(n) && n > 0));
const weaponCrafted = (s: SaveLike) => Object.entries(s.ownedWeapons ?? {}).some(([id, rank]) => id !== STARTER && rank > 0);
const craftedEquipped = (s: SaveLike) => !!s.weaponId && s.weaponId !== STARTER
  && (s.ownedWeapons?.[s.weaponId] ?? 0) > 0;

export function readFirstHuntDone(save: SaveLike): boolean {
  return save.firstHuntDone === true || beyondFirstHunt(save);
}

export function firstHuntGuide(
  save: SaveLike, field: Field, recipe: Weapon,
  materialName: (id: string) => string
): Guide | null {
  if (!field.playing || field.isDead || field.zone !== 0 || readFirstHuntDone(save)) return null;
  if (craftedEquipped(save)) {
    if (!field.nearTown) {
      return { stage: "complete", step: 2, title: "新しい武器で再出撃", text: "草原で、新しい武器を試してみよう。" };
    }
    return { stage: "redeploy", step: 2, title: "新しい武器で再出撃", text: "町を出て、新しい武器で狩りに向かおう。" };
  }
  if (weaponCrafted(save)) {
    return { stage: "equip", step: 2, title: "作った武器を装備", text: "アイテム［I］で、新しく作った武器を装備しよう。" };
  }
  const missing = Object.entries(recipe.cost).flatMap(([id, required]) => {
    const need = Math.max(0, required - Math.max(0, save.mat?.[id] ?? 0));
    return need ? [materialName(id) + " " + need + "個"] : [];
  });
  const rankReady = (save.lv ?? 1) >= recipe.lv;
  if (!missing.length && rankReady) {
    return {
      stage: "forge", step: 1, title: recipe.name + "を製造",
      text: field.nearForge ? "鍛冶屋［F］のサブマシンガンから製造できる。"
        : field.nearTown ? "町の鍛冶屋へ。サブマシンガンの一覧を開こう。"
        : "素材がそろった。拠点へ帰還［B］して、町の鍛冶屋へ。",
    };
  }
  const goals = [...missing, ...(!rankReady ? ["Lv." + recipe.lv + "に到達"] : [])];
  return {
    stage: "hunt", step: 0, title: "草原で最初の狩り",
    text: (field.nearTown ? "町を出て、草原の敵を狩ろう。 " : "草原の敵を狩って素材集め。 ")
      + recipe.name + "まで：残り " + goals.join("・") + "。",
  };
}
