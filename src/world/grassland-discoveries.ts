const FINDS = [
  {
    id: 'ruinCache', kind: 'ruin', name: '風化した石の遺跡', dx: 8, dz: -8,
    action: '調べる', object: '石積みのそばの木箱', done: '回収済み',
    reward: { id: 'z0', count: 1 },
  },
  {
    id: 'lookout', kind: 'outpost', name: '狩人の見張り台', dx: 6, dz: -7,
    action: '見渡す', object: '見張り台の脇の目印', done: '観察済み',
    observation: '谷を見渡すと、石橋の向こうに開拓者の町。街道は東の森へと続いている。',
  },
] as const;

type GrasslandFind = (typeof FINDS)[number];
type FindKey = GrasslandFind['id'];
type FindRecords = Partial<Record<FindKey, true>>;
type Point = { x: number; z: number };
export type GrasslandFindSpot = GrasslandFind & Point;

export const GRASSLAND_FIND_REACH = 4;
export const GRASSLAND_FIND_NOTICE_RANGE = 35;

/** Derive world positions from the exact existing POIs, never duplicate map coordinates. */
export function resolveGrasslandFinds(center: Point, poi: readonly (readonly unknown[])[]): GrasslandFindSpot[] {
  return FINDS.flatMap((find): GrasslandFindSpot[] => {
    const landmark = poi.find(p => p[2] === find.kind && p[3] === find.name);
    if (!landmark || typeof landmark[0] !== 'number' || typeof landmark[1] !== 'number') return [];
    return [{ ...find, x: center.x + landmark[0] + find.dx, z: center.z + landmark[1] + find.dz }];
  });
}

export function grasslandFindWasMade(records: unknown, id: FindKey): boolean {
  return records !== null && typeof records === 'object' && !Array.isArray(records) &&
    Object.hasOwn(records, id) && (records as FindRecords)[id] === true;
}

export function nearbyGrasslandFind(spots: readonly GrasslandFindSpot[], player: Point): GrasslandFindSpot | undefined {
  let hit: GrasslandFindSpot | undefined;
  let closest = GRASSLAND_FIND_REACH;
  for (const spot of spots) {
    const d = Math.hypot(player.x - spot.x, player.z - spot.z);
    if (d <= closest) {
      closest = d;
      hit = spot;
    }
  }
  return hit;
}

/** An empty result never mutates inventory; a valid discovery updates only these optional flags. */
export function markGrasslandFind(records: unknown, spot: GrasslandFindSpot) {
  if (grasslandFindWasMade(records, spot.id)) return null;
  const next: FindRecords = {};
  for (const find of FINDS) {
    if (grasslandFindWasMade(records, find.id)) next[find.id] = true;
  }
  next[spot.id] = true;
  return { records: next, reward: 'reward' in spot ? spot.reward : null };
}
