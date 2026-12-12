// V75 art-only variants. These are original solid game models, not replicas.
export type SimpleWeaponVisual = {
  readonly file: string;
  readonly picture: string;
  readonly triangles: number;
  readonly note: string;
};
export const simpleWeaponVisuals: Readonly<Partial<Record<string, SimpleWeaponVisual>>> = {
  "glock17": {
    "file": "field-v75-glock17-game.glb",
    "picture": "field-v75-glock17-game.webp",
    "triangles": 6824,
    "note": "角張った上面と後ろに傾く樹脂グリップ（外装R02）"
  },
  "m1911": {
    "file": "field-v75-m1911-game.glb",
    "picture": "field-v75-m1911-game.webp",
    "triangles": 1532,
    "note": "ナイフエッジの長い上面と茶色の側板"
  },
  "revolver": {
    "file": "field-v75-revolver-game.glb",
    "picture": "field-v75-revolver-game.webp",
    "triangles": 3316,
    "note": "短い外郭と、側面の丸い装飾"
  },
  "mp5": {
    "file": "field-v75-mp5-game.glb",
    "picture": "field-v75-mp5-game.webp",
    "triangles": 2516,
    "note": "短い台形の上面と二段の下側"
  },
  "p90": {
    "file": "field-v75-p90-game.glb",
    "picture": "field-v75-p90-game.webp",
    "triangles": 2932,
    "note": "縦の丸みと楕円の側板を持つ一体形状"
  },
  "vector": {
    "file": "field-v75-vector-game.glb",
    "picture": "field-v75-vector-game.webp",
    "triangles": 1812,
    "note": "斜め下へ落ちるフロントと四角い後端"
  },
  "m4": {
    "file": "field-v75-m4-game.glb",
    "picture": "field-v75-m4-game.webp",
    "triangles": 2196,
    "note": "後ろが三角、前が細い角張った長形状"
  },
  "ak": {
    "file": "field-v75-ak-game.glb",
    "picture": "field-v75-ak-game.webp",
    "triangles": 1924,
    "note": "茶色の後端と曲線の腹板、細い前端"
  },
  "m870": {
    "file": "field-v75-m870-game.glb",
    "picture": "field-v75-m870-game.webp",
    "triangles": 2016,
    "note": "一体の後端と幅のある、すっきりした前側"
  },
  "m1014": {
    "file": "field-v75-m1014-game.glb",
    "picture": "field-v75-m1014-game.webp",
    "triangles": 2224,
    "note": "段のある前側とくの字の後端"
  },
  "m24": {
    "file": "field-v75-m24-game.glb",
    "picture": "field-v75-m24-game.webp",
    "triangles": 2052,
    "note": "薄い長形状と細い首、茶色の低い背面"
  },
  "l96": {
    "file": "field-v75-l96-game.glb",
    "picture": "field-v75-l96-game.webp",
    "triangles": 2624,
    "note": "高い後端から直線で伸びる広い板状の外装"
  }
};

export const simpleWeaponModelFiles = Object.fromEntries(
  Object.entries(simpleWeaponVisuals).flatMap(([id, visual]) => visual ? [[id, visual.file]] : []),
);

export function getSimpleWeaponVisual(id: string): SimpleWeaponVisual | undefined {
  return Object.hasOwn(simpleWeaponVisuals, id) ? simpleWeaponVisuals[id] : undefined;
}
