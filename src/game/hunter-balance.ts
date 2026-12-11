// Shared limits for the menu, save migration, and live player rules.
export const FOOT_SPEED_KMH = 20;
export const DASH_SPEED_BONUS_KMH = 10;
export const footSpeedWithModifiersKmh = (multiplier = 1, dashing = false) =>
  FOOT_SPEED_KMH * multiplier + (dashing ? DASH_SPEED_BONUS_KMH : 0);
export const ABILITY_POINTS_PER_LEVEL = 5;
export const STAT_GAIN = {
  atk: .0035, def: .2, hp: 1.2, jump: .024, crit: .0004, luck: .0009,
} as const;

export type Ability = keyof typeof STAT_GAIN;
type Allocations = Record<Ability, number>;

const ABILITIES = Object.keys(STAT_GAIN) as Ability[];
const RETIRED = ["speed", "rate", "reload", "regen"] as const;
export const JUMP_LIMIT = 3;
export const CRIT_LIMIT = .70;
export const LUCK_LIMIT = .80;
const CAP: Partial<Record<Ability, number>> = {
  jump: Math.ceil((JUMP_LIMIT - 1.1) / STAT_GAIN.jump),
  crit: 1650,
  luck: Math.ceil((LUCK_LIMIT - .06) / STAT_GAIN.luck),
};
const wholePoints = (value: unknown) =>
  typeof value === "number" && Number.isFinite(value)
    ? Math.min(Number.MAX_SAFE_INTEGER, Math.max(0, Math.floor(value))) : 0;

export function normalizeAbilities(raw: Record<string, unknown>, unspent: unknown) {
  const stats = Object.fromEntries(ABILITIES.map(key => [key, wholePoints(raw[key])])) as Allocations;
  const refund = RETIRED.reduce((total, key) => total + wholePoints(raw[key]), 0);
  // Retired keys are omitted from the migrated save, so earned points are refunded once.
  return { stats, sp: Math.min(Number.MAX_SAFE_INTEGER, wholePoints(unspent) + refund) };
}

export function availableStatPoints(key: string, allocated: Allocations, unspent: number) {
  if (!Object.hasOwn(STAT_GAIN, key)) return 0;
  const ability = key as Ability;
  return Math.max(0, Math.min(wholePoints(unspent), (CAP[ability] ?? Infinity) - allocated[ability]));
}

export const weaponInterval = (weapon: { rate: number }) => weapon.rate;
export const weaponReloadSeconds = (weapon: { reload: number }, reduction = 0) =>
  weapon.reload * (1 - reduction);
export const FIELD_HEAL_DELAY = 4;
export const fieldHealRate = (perSecond: number, secondsSinceDamage: number) =>
  secondsSinceDamage > FIELD_HEAL_DELAY ? perSecond : 0;

export function travelMaxKmh(vehicleSpeed: number | undefined, vehiclePace: number) {
  if (vehicleSpeed === undefined) return FOOT_SPEED_KMH;
  return vehicleSpeed * Math.min(100, Math.max(40, vehiclePace || 100)) / 100;
}
