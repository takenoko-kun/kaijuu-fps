import { DASH_SPEED_BONUS_KMH } from "./hunter-balance";
import { FIELD_HEAL_DELAY } from "./hunter-balance.js";

export type SkillId = "power" | "breaker" | "overkill" | "guard" | "vital" | "second" |
  "double" | "dash" | "hover" | "heal" | "loot" | "focus" | "quickReload" | "fieldRegen";
export type SkillRanks = Partial<Record<SkillId, number>>;
type Family = "attack" | "defense" | "mobility" | "special";
export interface SkillNode {
  id: SkillId;
  family: Family;
  name: string;
  icon: string;
  x: number;
  y: number;
  level: number;
  parent?: SkillId;
  ranks: readonly number[];
}
export const GRID_ROOT = { x: 2, y: 2 };
export const GRID_COLUMNS = 6;
export const GRID_ROWS = 5;
export const SKILL_FAMILIES = { attack: "攻撃", defense: "防御", mobility: "機動", special: "特殊" } as const;
export const SKILL_NODES: readonly SkillNode[] = [
  { id:"power", family:"attack", name:"精密射撃", icon:"◎", x:3,y:2, level:1, ranks:[.15,.20,.25,.30,.35] },
  { id:"breaker", family:"attack", name:"甲殻破り", icon:"✦", x:4,y:2, level:5, parent:"power", ranks:[.45,.60,.75] },
  { id:"overkill", family:"attack", name:"巨獣狩り", icon:"◆", x:5,y:2, level:15, parent:"breaker", ranks:[.35,.45,.55] },
  { id:"quickReload", family:"attack", name:"早業装填", icon:"↻", x:3,y:1, level:2, parent:"power", ranks:[.20,.25,.30] },
  { id:"guard", family:"defense", name:"衝撃吸収", icon:"⬡", x:2,y:1, level:1, ranks:[.15,.19,.23,.27,.30] },
  { id:"vital", family:"defense", name:"生命力", icon:"♥", x:2,y:0, level:5, parent:"guard", ranks:[.25,.30,.35,.40,.45] },
  { id:"second", family:"defense", name:"不屈", icon:"◈", x:3,y:0, level:15, parent:"vital", ranks:[60,52,45] },
  { id:"fieldRegen", family:"defense", name:"自然回復", icon:"✚", x:1,y:1, level:2, parent:"guard", ranks:[1.2,1.6,2] },
  { id:"double", family:"mobility", name:"二段ジャンプ", icon:"⇈", x:2,y:3, level:1, ranks:[1] },
  { id:"dash", family:"mobility", name:"ダッシュ", icon:"➤", x:2,y:4, level:5, parent:"double", ranks:[3,2.6,2.2] },
  { id:"hover", family:"mobility", name:"滑空", icon:"⌁", x:3,y:4, level:15, parent:"dash", ranks:[2.4,2,1.6] },
  { id:"heal", family:"special", name:"応急処置", icon:"✚", x:1,y:2, level:1, ranks:[.35,.40,.45] },
  { id:"loot", family:"special", name:"素材鑑定", icon:"◇", x:0,y:2, level:5, parent:"heal", ranks:[1,2,3] },
  { id:"focus", family:"special", name:"集中射撃", icon:"⊕", x:0,y:3, level:15, parent:"loot", ranks:[.25,.32,.40] },
];
export const SKILL_BY_ID = new Map<string,SkillNode>(SKILL_NODES.map(node=>[node.id,node]));
export function rankOf(ranks: Record<string, unknown>, node: SkillNode): number {
  const v=ranks[node.id];
  if(v===true) return 1; // Existing learned skills keep their unlocks and original effects.
  if(typeof v!=="number"||!Number.isFinite(v)) return 0;
  return Math.max(0,Math.min(node.ranks.length,Math.floor(v)));
}
export function migrateSkillRanks(raw: unknown): SkillRanks {
  if(!raw||typeof raw!=="object") return {};
  const entries=SKILL_NODES.map(node=>[node.id,rankOf(raw as Record<string,unknown>,node)] as const);
  return Object.fromEntries(entries.filter(([,n])=>n>0));
}
export function skillAmount(ranks: Record<string, unknown>, id: SkillId, fallback=0): number {
  const node=SKILL_BY_ID.get(id)!;
  return node.ranks[rankOf(ranks,node)-1]??fallback;
}
export function skillGate(node: SkillNode, ranks: Record<string,unknown>, playerLv: number, sp: number) {
  const rank=rankOf(ranks,node);
  const hasParent=!node.parent||rankOf(ranks,SKILL_BY_ID.get(node.parent)!)>0;
  return {rank,max:node.ranks.length,hasParent,
    canSpend:rank<node.ranks.length&&playerLv>=node.level&&hasParent&&sp>=1};
}
export function skillEffect(node: SkillNode, rank: number): string {
  const val=node.ranks[rank-1];
  if(val===undefined) return "まだ効果なし";
  const percent=Math.round(val*100);
  switch(node.id){
    case "power": return `射撃ダメージ +${percent}%`;
    case "breaker": return `部位ダメージ +${percent}%`;
    case "overkill": return `ボスへの射撃ダメージ +${percent}%`;
    case "quickReload": return `武器の装填時間 −${percent}%`;
    case "guard": return `被ダメージ −${percent}%`;
    case "vital": return `最大HP +${percent}%`;
    case "second": return `致死ダメージを一度耐える。再使用まで ${val}秒`;
    case "fieldRegen": return `最後の被弾から${FIELD_HEAL_DELAY}秒後、毎秒 ${val} HP回復`;
    case "double": return "空中でもう一度ジャンプできる";
    case "dash": return `Shiftで前方へダッシュ（地上・空中）。発動中 +${DASH_SPEED_BONUS_KMH} km/h。再使用まで ${val}秒`;
    case "hover": return `2段ジャンプ後、Spaceを長押ししたまま降下すると滑空。落下速度を毎秒 ${val} m に抑える`;
    case "heal": return `Eで最大HPの ${percent}% 回復。再使用まで20秒`;
    case "loot": return `討伐時の追加素材 +${val}個`;
    case "focus": return `照準中の射撃ダメージ +${percent}%`;
  }
}
