// Shared category data; numbers are fictional in-game balance values.
type CategorySpec = readonly [
  name: string, damage: number, mag: number, rate: number, reload: number,
  range: number, pellets: number, spread: number, color: number, lv: number, cost: Record<string, number>,
];

const templates: readonly CategorySpec[] = [
  ['ハンドガン',14,12,.27,1.05,150,1,.008,0x93a6ac,1,{}],
  ['サブマシンガン',13,32,.09,1.2,145,1,.017,0x7d9a9f,2,{shell:3,fang:2,z0:2}],
  ['アサルトライフル',38,30,.13,1.35,230,1,.010,0x789c8a,10,{shell:8,bone:5,z0:10}],
  ['ショットガン',19,8,.65,1.55,110,7,.062,0xae9876,15,{fang:8,bone:8,z1:5}],
  ['スナイパーライフル',225,5,1.05,1.8,1400,1,.001,0x9fb9cf,25,{bone:12,plate:2,z2:6}],
  ['ガトリングガン',85,100,.065,2.1,260,1,.028,0x8493a4,50,{shell:20,core:2,z3:10}],
  ['ロケットランチャー',1400,3,.95,2.2,500,1,.004,0xd39a68,100,{bone:28,core:3,z4:10}],
  ['レーザーキャノン',900,60,.11,1.85,1000,1,.001,0x9fdbe0,200,{wing:20,core:4,z5:12}],
  ['レールガン',17000,4,1.2,2.4,2400,1,.001,0xceb6ef,350,{plate:12,core:5,z6:14}],
  ['生体超兵器',56000,24,.18,1.7,1800,1,.003,0xe5aa68,500,{heart:20,core:8,z7:18}],
];

export const WEAPON_CATEGORIES = templates.map(([name, damage, mag, rate, reload, range, pellets, spread, color, lv, cost], i) =>
  ({ i, name, damage, mag, rate, reload, range, pellets, spread, color, lv, cost }),
);
