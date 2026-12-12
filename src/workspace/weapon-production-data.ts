import { getSimpleWeaponVisual } from "../game/weapon-simple-visuals";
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
  readonly glb?: { readonly src: string; readonly filename: string; readonly packed?: true };
}>>;

// Record only produced work here. Current in-game assets aren't new milestones.
export const weaponProductionMilestones: Readonly<Partial<Record<string, WeaponMilestone>>> = {
  "ak": {
    concept: {
      status: "review", note: "木製の後端と下に弧を描く黒い輪郭が特徴。GPT Imageで制作。ゲーム用に外観を簡略化しています。",
      image: { src: "./weapon-models/iron-crescent-concept.webp", alt: "AK系のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "木目の流れと黒鉄の曲面、弧を描く下側の隆起を個別に造形。", measuredTriangles: 45132,
      image: { src: "./weapon-models/iron-crescent-high.webp", alt: "AK系の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/iron-crescent-high.glb", filename: "iron-crescent-high.glb", packed: true },
    },
    game: {
      status: "review", note: "長い輪郭と下側のカーブを残し、厚み方向の分割を抑えました。", measuredTriangles: 4872,
      image: { src: "./weapon-models/iron-crescent-game.webp", alt: "AK系のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/iron-crescent-game.glb", filename: "iron-crescent-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "m1911": {
    concept: {
      status: "review", note: "長く四角い上面と傾いた木製の側板が特徴。GPT Imageで制作。ゲーム用に外観を簡略化しています。",
      image: { src: "./weapon-models/walnut-heirloom-concept.webp", alt: "M1911のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "擦れた鉄の角、暗い茶色の木目、丸い飾りの抜き形状を別々に造形。", measuredTriangles: 38944,
      image: { src: "./weapon-models/walnut-heirloom-high.webp", alt: "M1911の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/walnut-heirloom-high.glb", filename: "walnut-heirloom-high.glb", packed: true },
    },
    game: {
      status: "review", note: "角の面取りと木製側板は残し、目立たない曲面を軽量化。", measuredTriangles: 4336,
      image: { src: "./weapon-models/walnut-heirloom-game.webp", alt: "M1911のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/walnut-heirloom-game.glb", filename: "walnut-heirloom-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "m4": {
    concept: {
      status: "review", note: "後ろの三角形の抜けと、直線的なグレーの外装。GPT Imageで制作。ゲーム用に外観を簡略化しています。",
      image: { src: "./weapon-models/slate-truss-concept.webp", alt: "M4のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "軽い三角フレーム、前後で異なる外装の面取りと色落ちした赤い印を造形。", measuredTriangles: 19392,
      image: { src: "./weapon-models/slate-truss-high.webp", alt: "M4の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/slate-truss-high.glb", filename: "slate-truss-high.glb", packed: true },
    },
    game: {
      status: "review", note: "三角形のシルエットと正面から見える段差を残して軽量化。", measuredTriangles: 3596,
      image: { src: "./weapon-models/slate-truss-game.webp", alt: "M4のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/slate-truss-game.glb", filename: "slate-truss-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "m24": {
    concept: {
      status: "review", note: "細く伸びる輪郭と、オリーブ色の後部に巻いた古い布。GPT Imageで制作。ゲーム用に外観を簡略化しています。",
      image: { src: "./weapon-models/olive-taper-concept.webp", alt: "M24のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "後ろから前にかけて細くなる曲面、布の折れ目とほつれを別々に造形。", measuredTriangles: 43012,
      image: { src: "./weapon-models/olive-taper-high.webp", alt: "M24の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/olive-taper-high.glb", filename: "olive-taper-high.glb", packed: true },
    },
    game: {
      status: "review", note: "外装のテーパー、布の重なりを残し、曲面と細い糸の分割を削減。", measuredTriangles: 6188,
      image: { src: "./weapon-models/olive-taper-game.webp", alt: "M24のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/olive-taper-game.glb", filename: "olive-taper-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "glock17": {
    concept: {
      status: "review", note: "琥珀の甲殻。黒い甲殻で大きな琥珀のしずくを包み、細い真鍮の筋を添えた形。 GPT Imageで制作したゲーム独自の外観です。",
      image: { src: "./weapon-models/amber-teardrop-concept.webp", alt: "グロック17のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "黒い甲殻で大きな琥珀のしずくを包み、細い真鍮の筋を添えた形。", measuredTriangles: 30672,
      image: { src: "./weapon-models/amber-teardrop-high.webp", alt: "グロック17の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/amber-teardrop-high.glb", filename: "amber-teardrop-high.glb", packed: true },
    },
    game: {
      status: "review", note: "重なった甲殻のふちと琥珀の面を残し、見えにくい面を軽量化。", measuredTriangles: 4588,
      image: { src: "./weapon-models/amber-teardrop-game.webp", alt: "グロック17のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/amber-teardrop-game.glb", filename: "amber-teardrop-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "revolver": {
    concept: {
      status: "review", note: "月殻の氷花。白い三日月形の殻に、五枚の氷晶と月石を組み合わせた形。 GPT Imageで制作したゲーム独自の外観です。",
      image: { src: "./weapon-models/moon-petals-concept.webp", alt: "リボルバーのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "白い三日月形の殻に、五枚の氷晶と月石を組み合わせた形。", measuredTriangles: 20132,
      image: { src: "./weapon-models/moon-petals-high.webp", alt: "リボルバーの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/moon-petals-high.glb", filename: "moon-petals-high.glb", packed: true },
    },
    game: {
      status: "review", note: "氷晶の花びらと三日月の空間を残し、曲面を軽量化。", measuredTriangles: 3370,
      image: { src: "./weapon-models/moon-petals-game.webp", alt: "リボルバーのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/moon-petals-game.glb", filename: "moon-petals-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "vector": {
    concept: {
      status: "review", note: "翡翠の双鉤。翡翠色の二本の鉤が大きく弧を描き、後ろに殻の葉が伸びる形。 GPT Imageで制作したゲーム独自の外観です。",
      image: { src: "./weapon-models/mantis-arch-concept.webp", alt: "Vectorのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "翡翠色の二本の鉤が大きく弧を描き、後ろに殻の葉が伸びる形。", measuredTriangles: 30246,
      image: { src: "./weapon-models/mantis-arch-high.webp", alt: "Vectorの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/mantis-arch-high.glb", filename: "mantis-arch-high.glb", packed: true },
    },
    game: {
      status: "review", note: "上下の鉤の間の空間と、葉の重なりを残して軽量化。", measuredTriangles: 4394,
      image: { src: "./weapon-models/mantis-arch-game.webp", alt: "Vectorのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/mantis-arch-game.glb", filename: "mantis-arch-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "m870": {
    concept: {
      status: "review", note: "熔殻の三顎。赤い火山甲殻が三方向に開き、奥に橙色の結晶が見える形。 GPT Imageで制作したゲーム独自の外観です。",
      image: { src: "./weapon-models/ember-jaws-concept.webp", alt: "M870のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "赤い火山甲殻が三方向に開き、奥に橙色の結晶が見える形。", measuredTriangles: 16812,
      image: { src: "./weapon-models/ember-jaws-high.webp", alt: "M870の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/ember-jaws-high.glb", filename: "ember-jaws-high.glb", packed: true },
    },
    game: {
      status: "review", note: "幅広い顎と甲殻のひび、結晶の輪郭を保って軽量化。", measuredTriangles: 2720,
      image: { src: "./weapon-models/ember-jaws-game.webp", alt: "M870のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/ember-jaws-game.glb", filename: "ember-jaws-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "m1014": {
    concept: {
      status: "review", note: "潮紫の螺殻。大きな紫の巻き殻と淡い真珠。後ろは二枚の波形の殻で締めた形。 GPT Imageで制作したゲーム独自の外観です。",
      image: { src: "./weapon-models/tide-conch-concept.webp", alt: "M1014のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "大きな紫の巻き殻と淡い真珠。後ろは二枚の波形の殻で締めた形。", measuredTriangles: 65420,
      image: { src: "./weapon-models/tide-conch-high.webp", alt: "M1014の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/tide-conch-high.glb", filename: "tide-conch-high.glb", packed: true },
    },
    game: {
      status: "review", note: "渦巻の段差や下側の輪を保ち、殻の裏側を軽量化。", measuredTriangles: 7216,
      image: { src: "./weapon-models/tide-conch-game.webp", alt: "M1014のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/tide-conch-game.glb", filename: "tide-conch-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "l96": {
    concept: {
      status: "review", note: "星脊の晶架。夜色の細い脊骨の間に星晶が浮かび、前へ水色の結晶が伸びる形。 GPT Imageで制作したゲーム独自の外観です。",
      image: { src: "./weapon-models/starspine-concept.webp", alt: "L96のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "夜色の細い脊骨の間に星晶が浮かび、前へ水色の結晶が伸びる形。", measuredTriangles: 19640,
      image: { src: "./weapon-models/starspine-high.webp", alt: "L96の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/starspine-high.glb", filename: "starspine-high.glb", packed: true },
    },
    game: {
      status: "review", note: "星晶を囲う透かしと細長い輪郭を残して軽量化。", measuredTriangles: 3586,
      image: { src: "./weapon-models/starspine-game.webp", alt: "L96のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/starspine-game.glb", filename: "starspine-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "p90": {
    concept: {
      status: "review", note: "前後に2つの丸い抜きがある、P90をモチーフにした曲面の外装。 GPT Imageで制作。実物の設計ではなく、ゲーム用に外観を簡略化しています。",
      image: { src: "./weapon-models/olive-loop-concept.webp", alt: "P90のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "オリーブ色の外装に、上のスモークパネル、擦れた縁、短い橙のペイントを造形。", measuredTriangles: 19832,
      image: { src: "./weapon-models/olive-loop-high.webp", alt: "P90の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/olive-loop-high.glb", filename: "olive-loop-high.glb", packed: true },
    },
    game: {
      status: "review", note: "丸みのある外周と2つの開口を維持し、目立たない面を軽量化。", measuredTriangles: 5230,
      image: { src: "./weapon-models/olive-loop-game.webp", alt: "P90のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/olive-loop-game.glb", filename: "olive-loop-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "mp5": {
    concept: {
      status: "review", note: "段違いの上面と、短くカーブした下側の輪郭が目印。MP5をモチーフにした外装。 GPT Imageで制作。実物の設計ではなく、ゲーム用に外観を簡略化しています。",
      image: { src: "./weapon-models/charcoal-step-concept.webp", alt: "MP5のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "青みのある黒い外装に、背面の革巻き、細い縫い目、滑り止めの凹凸を造形。", measuredTriangles: 36376,
      image: { src: "./weapon-models/charcoal-step-high.webp", alt: "MP5の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/charcoal-step-high.glb", filename: "charcoal-step-high.glb", packed: true },
    },
    game: {
      status: "review", note: "段差とカーブを残しながら、縫い目と凹凸の細分を削減。", measuredTriangles: 5072,
      image: { src: "./weapon-models/charcoal-step-game.webp", alt: "MP5のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/charcoal-step-game.glb", filename: "charcoal-step-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "standard-3": {
    concept: {
      status: "review", note: "黒い玄武岩に六角の琥珀と、町を象徴する巨角甲虫の紋章をあしらった装備。 GPT Imageで制作。",
      image: { src: "./weapon-models/citadel-ward-concept.webp", alt: "守備隊ショットガンのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "欠けた玄武岩と赤い布、金の紋章、二本の角を別々に造形。", measuredTriangles: 27094,
      image: { src: "./weapon-models/citadel-ward-high.webp", alt: "守備隊ショットガンの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/citadel-ward-high.glb", filename: "citadel-ward-high.glb", packed: true },
    },
    game: {
      status: "review", note: "角で囲んだ持ち手と、赤い布の折り目を残しました。", measuredTriangles: 7704,
      image: { src: "./weapon-models/citadel-ward-game.webp", alt: "守備隊ショットガンのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/citadel-ward-game.glb", filename: "citadel-ward-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "standard-4": {
    concept: {
      status: "review", note: "反った藍色の陶板に、青い星晶と鳥の尾のような飾りを重ねた装備。 GPT Imageで制作。",
      image: { src: "./weapon-models/azure-navigator-concept.webp", alt: "開拓者狙撃銃のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "八芒の星晶を先端に置き、銅の編み紐と3枚の石板を反りに沿わせました。", measuredTriangles: 34678,
      image: { src: "./weapon-models/azure-navigator-high.webp", alt: "開拓者狙撃銃の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/azure-navigator-high.glb", filename: "azure-navigator-high.glb", packed: true },
    },
    game: {
      status: "review", note: "星の輪郭、鳥の尾と銅の編み目を残して軽量化。", measuredTriangles: 8842,
      image: { src: "./weapon-models/azure-navigator-game.webp", alt: "開拓者狙撃銃のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/azure-navigator-game.glb", filename: "azure-navigator-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "standard-1": {
    concept: {
      status: "review", note: "緑のセミの翅が重なるランタン風の架空装備。 GPT Imageで制作。",
      image: { src: "./weapon-models/cicada-lantern-concept.webp", alt: "開拓者SMGのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "翅ごとに曲面と金の翅脈を造形し、乳白色の陶器と正面・側面の緑石を組み合わせました。", measuredTriangles: 68628,
      image: { src: "./weapon-models/cicada-lantern-high.webp", alt: "開拓者SMGの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/cicada-lantern-high.glb", filename: "cicada-lantern-high.glb", packed: true },
    },
    game: {
      status: "review", note: "翅の重なり、正面の緑石、編み紐の輪郭を保って軽量化しました。", measuredTriangles: 11556,
      image: { src: "./weapon-models/cicada-lantern-game.webp", alt: "開拓者SMGのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/cicada-lantern-game.glb", filename: "cicada-lantern-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "standard-2": {
    concept: {
      status: "review", note: "長い象牙色の外殻に、赤い琥珀と三日月形の飾りを合わせた架空装備。 GPT Imageで制作。",
      image: { src: "./weapon-models/dawn-reliquary-concept.webp", alt: "制式アサルトのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "金縁の琥珀、翡翠色の鱗、赤銅の三日月を別々の形に作り、陶板の胴でつなぎました。", measuredTriangles: 46370,
      image: { src: "./weapon-models/dawn-reliquary-high.webp", alt: "制式アサルトの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/dawn-reliquary-high.glb", filename: "dawn-reliquary-high.glb", packed: true },
    },
    game: {
      status: "review", note: "長い反りと三日月形、宝石の空間を維持しながら細かい面を減らしました。", measuredTriangles: 9974,
      image: { src: "./weapon-models/dawn-reliquary-game.webp", alt: "制式アサルトのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/dawn-reliquary-game.glb", filename: "dawn-reliquary-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "standard-5": {
    concept: {
      status: "review", note: "青いガラス石を囲む、真鍮と藍色の6枚の花弁。 GPT Imageで制作。",
      image: { src: "./weapon-models/bronze-rosette-concept.webp", alt: "制式ガトリングのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "花弁の反りと重なり、月桂樹の浮き模様、背の革輪を別々に造形。", measuredTriangles: 56766,
      image: { src: "./weapon-models/bronze-rosette-high.webp", alt: "制式ガトリングの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/bronze-rosette-high.glb", filename: "bronze-rosette-high.glb", packed: true },
    },
    game: {
      status: "review", note: "6枚の輪郭と浮き模様を残した軽量モデル。", measuredTriangles: 9876,
      image: { src: "./weapon-models/bronze-rosette-game.webp", alt: "制式ガトリングのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/bronze-rosette-game.glb", filename: "bronze-rosette-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "standard-6": {
    concept: {
      status: "review", note: "淡紫の大きな結晶を銅の帯で包み、苔色の岩を台にした装備。 GPT Imageで制作。",
      image: { src: "./weapon-models/lilac-lantern-concept.webp", alt: "制式ランチャーのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "曲線の違う銅帯、背面の化石と布巻き、結晶の面を個別に造形。", measuredTriangles: 42222,
      image: { src: "./weapon-models/lilac-lantern-high.webp", alt: "制式ランチャーの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/lilac-lantern-high.glb", filename: "lilac-lantern-high.glb", packed: true },
    },
    game: {
      status: "review", note: "結晶と銅帯、石台の欠けが読み取れる形を維持して軽量化しました。", measuredTriangles: 11470,
      image: { src: "./weapon-models/lilac-lantern-game.webp", alt: "制式ランチャーのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/lilac-lantern-game.glb", filename: "lilac-lantern-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "rotor-crag": {
    concept: {
      status: "review", note: "黄土色の岩に煙水晶をはめ、四隅を鍛鉄で囲んだ重装型。 GPT Imageで制作。",
      image: { src: "./weapon-models/quarry-keystone-concept.webp", alt: "岩砕きのガトリングのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "欠けた岩棚と背面の工房印、角ごとに形の違う鍛鉄の縁を造形。", measuredTriangles: 32810,
      image: { src: "./weapon-models/quarry-keystone-high.webp", alt: "岩砕きのガトリングの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/quarry-keystone-high.glb", filename: "quarry-keystone-high.glb", packed: true },
    },
    game: {
      status: "review", note: "四角く重い輪郭と中央の煙水晶を軽量版でも残しました。", measuredTriangles: 7498,
      image: { src: "./weapon-models/quarry-keystone-game.webp", alt: "岩砕きのガトリングのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/quarry-keystone-game.glb", filename: "quarry-keystone-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "rocket-ember": {
    concept: {
      status: "review", note: "火種を抱く赤い陶板の花弁と、波模様のある石の台座。 GPT Imageで制作。",
      image: { src: "./weapon-models/ember-bloom-concept.webp", alt: "燼火ランチャーのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "一枚ずつ異なる陶板と黒曜石の覆い、石台の波模様を造形。", measuredTriangles: 57014,
      image: { src: "./weapon-models/ember-bloom-high.webp", alt: "燼火ランチャーの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/ember-bloom-high.glb", filename: "ember-bloom-high.glb", packed: true },
    },
    game: {
      status: "review", note: "花弁を一枚ずつ残し、火種の見え方を比較できる形にしました。", measuredTriangles: 11318,
      image: { src: "./weapon-models/ember-bloom-game.webp", alt: "燼火ランチャーのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/ember-bloom-game.glb", filename: "ember-bloom-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "rocket-echo": {
    concept: {
      status: "review", note: "左右非対称の紫木の枝に、月色の楕円盤を吊るした装備。 GPT Imageで制作。",
      image: { src: "./weapon-models/moon-gong-concept.webp", alt: "反響ランチャーのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "枝の曲線、吊り紐、打ち目のある盤、布巻きをそれぞれ別造形。", measuredTriangles: 35142,
      image: { src: "./weapon-models/moon-gong-high.webp", alt: "反響ランチャーの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/moon-gong-high.glb", filename: "moon-gong-high.glb", packed: true },
    },
    game: {
      status: "review", note: "枝と盤との空間を保ち、青い小石と布巻きの色も残しました。", measuredTriangles: 8486,
      image: { src: "./weapon-models/moon-gong-game.webp", alt: "反響ランチャーのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/moon-gong-game.glb", filename: "moon-gong-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "standard-7": {
    concept: {
      status: "review", note: "緑の三角石を、花模様のある象牙色の陶板で囲んだ開拓者の標準型。 GPT Imageで制作。",
      image: { src: "./weapon-models/verdant-lantern-concept.webp", alt: "制式レーザーのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "正面の三角石、段違いの陶板、紋様入りの持ち手、背面の小さな石を別々に造形。", measuredTriangles: 30608,
      image: { src: "./weapon-models/verdant-lantern-high.webp", alt: "制式レーザーの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/verdant-lantern-high.glb", filename: "verdant-lantern-high.glb", packed: true },
    },
    game: {
      status: "review", note: "三角形の輪郭と重なる陶板を保ったゲーム用GLB。", measuredTriangles: 8800,
      image: { src: "./weapon-models/verdant-lantern-game.webp", alt: "制式レーザーのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/verdant-lantern-game.glb", filename: "verdant-lantern-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "standard-8": {
    concept: {
      status: "review", note: "S字に曲がる化石を赤褐色の甲殻で覆い、先端に琥珀をはめ込んだ標準型。 GPT Imageで制作。",
      image: { src: "./weapon-models/cinnabar-spine-concept.webp", alt: "制式レールガンのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "5枚の甲殻と化石の牙、青銅の縁、琥珀を別々の曲線で造形。", measuredTriangles: 38452,
      image: { src: "./weapon-models/cinnabar-spine-high.webp", alt: "制式レールガンの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/cinnabar-spine-high.glb", filename: "cinnabar-spine-high.glb", packed: true },
    },
    game: {
      status: "review", note: "反った輪郭、赤い甲殻と琥珀の色の境目を軽量版でも残しました。", measuredTriangles: 8680,
      image: { src: "./weapon-models/cinnabar-spine-game.webp", alt: "制式レールガンのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/cinnabar-spine-game.glb", filename: "cinnabar-spine-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "rotor-hail": {
    concept: {
      status: "review", note: "雪山の青い氷晶を3つ、霜のついた枠と青銅の帯で束ねた装備。 GPT Imageで制作。",
      image: { src: "./weapon-models/frost-trefoil-concept.webp", alt: "霰旋のガトリングのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "三つ葉を形作る氷晶と霜、中央の濃紺の石、背面の縫い目を造形。", measuredTriangles: 32040,
      image: { src: "./weapon-models/frost-trefoil-high.webp", alt: "霰旋のガトリングの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/frost-trefoil-high.glb", filename: "frost-trefoil-high.glb", packed: true },
    },
    game: {
      status: "review", note: "氷晶3つの大きさと形を残し、縫い目などの細かい面を減らしました。", measuredTriangles: 8056,
      image: { src: "./weapon-models/frost-trefoil-game.webp", alt: "霰旋のガトリングのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/frost-trefoil-game.glb", filename: "frost-trefoil-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読み込み中は従来の表示を残します。実プレイ画面での見え方とFPSは未確認です。",
    },
  },
  "rail-thunder": {
    concept: {
      status: "review", note: "藍色の三日月に3枚の牙形の石板を重ね、中央に雷紫水晶を浮かべた遺物。 GPT Imageで制作。",
      image: { src: "./weapon-models/storm-crescent-concept.webp", alt: "轟雷レールガンのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "石の欠け、青銅の留め具、編み紐をそれぞれ別に造形しました。", measuredTriangles: 29802,
      image: { src: "./weapon-models/storm-crescent-high.webp", alt: "轟雷レールガンの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/storm-crescent-high.glb", filename: "storm-crescent-high.glb", packed: true },
    },
    game: {
      status: "review", note: "編み紐が囲む大きな空間と3枚の石板の形を残しました。", measuredTriangles: 7278,
      image: { src: "./weapon-models/storm-crescent-game.webp", alt: "轟雷レールガンのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/storm-crescent-game.glb", filename: "storm-crescent-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読込中は従来の表示を使用します。実プレイでの見え方とFPSは未確認です。",
    },
  },
  "standard-9": {
    concept: {
      status: "review", note: "翡翠色の渦巻き殻に、扇状の鱗と革の腕輪を合わせた標準型。 GPT Imageで制作。",
      image: { src: "./weapon-models/jade-nacre-concept.webp", alt: "制式生体砲のデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "貝殻の隆起、縫い目、開拓者の町のメダルを別に造形しました。", measuredTriangles: 52984,
      image: { src: "./weapon-models/jade-nacre-high.webp", alt: "制式生体砲の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/jade-nacre-high.glb", filename: "jade-nacre-high.glb", packed: true },
    },
    game: {
      status: "review", note: "殻の渦と垂れ下がる鱗のシルエットを残しました。", measuredTriangles: 10772,
      image: { src: "./weapon-models/jade-nacre-game.webp", alt: "制式生体砲のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/jade-nacre-game.glb", filename: "jade-nacre-game.glb" },
    },
    integration: {
      status: "review", note: "一人称表示に接続し、読込中は従来の表示を使用します。実プレイでの見え方とFPSは未確認です。",
    },
  },
  "standard-0": {
    concept: {
      status: "review", note: "段差のあるオリーブ色の外装、空いた角丸のガード、後端の三角章が目印の町の支給品。GPT Imageで制作。",
      image: { src: "./weapon-models/frontier-issued-concept.webp", alt: "支給型ハンドガンのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "外装に大きな面取りを入れ、袖口から見えるグリップ側面を別に造形。", measuredTriangles: 16372,
      image: { src: "./weapon-models/frontier-issued-high.webp", alt: "支給型ハンドガンの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/frontier-issued-high.glb", filename: "frontier-issued-high.glb", packed: true },
    },
    game: {
      status: "review", note: "輪郭を保ちながら三角形を約76%削減。PBR素材を同梱。", measuredTriangles: 3868,
      image: { src: "./weapon-models/frontier-issued-game.webp", alt: "支給型ハンドガンのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/frontier-issued-game.glb", filename: "frontier-issued-game.glb" },
    },
    integration: {
      status: "review", note: "本人限定の開発版に接続。読み込みまでの間は従来の表示を使用。実プレイ画面とFPSは未確認。",
    },
  },
  "laser-dawn": {
    concept: {
      status: "review", note: "白い陶甲板が金色の小さな太陽を挟む、ゲーム世界固有の装備。GPT Imageで制作。",
      image: { src: "./weapon-models/laser-dawn-concept.webp", alt: "曙光レーザーのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "上下に広がる陶甲板、青銅の環、中央の発光体を別々に造形。", measuredTriangles: 32864,
      image: { src: "./weapon-models/laser-dawn-high.webp", alt: "曙光レーザーの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/laser-dawn-high.glb", filename: "laser-dawn-high.glb", packed: true },
    },
    game: {
      status: "review", note: "輪郭を保ちながら三角形を約77%削減。PBR素材を同梱。", measuredTriangles: 7668,
      image: { src: "./weapon-models/laser-dawn-game.webp", alt: "曙光レーザーのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/laser-dawn-game.glb", filename: "laser-dawn-game.glb" },
    },
    integration: {
      status: "review", note: "本人限定の開発版に接続。読み込みまでの間は従来の表示を使用。実プレイ画面とFPSは未確認。",
    },
  },
  "laser-mist": {
    concept: {
      status: "review", note: "藍色の陶器の弧に、霧を閉じ込めた縦長の結晶を吊るした形。GPT Imageで制作。",
      image: { src: "./weapon-models/twilight-mist-concept.webp", alt: "薄明レーザーのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "真珠層のひれ、銀の縁取り、3本組の布ひもを造形。", measuredTriangles: 27584,
      image: { src: "./weapon-models/twilight-mist-high.webp", alt: "薄明レーザーの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/twilight-mist-high.glb", filename: "twilight-mist-high.glb", packed: true },
    },
    game: {
      status: "review", note: "輪郭を保ちながら三角形を約76%削減。PBR素材を同梱。", measuredTriangles: 6540,
      image: { src: "./weapon-models/twilight-mist-game.webp", alt: "薄明レーザーのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/twilight-mist-game.glb", filename: "twilight-mist-game.glb" },
    },
    integration: {
      status: "review", note: "本人限定の開発版に接続。読み込むまでは従来の表示を使用。実プレイ画面とFPSは未確認。",
    },
  },
  "rail-dusk": {
    concept: {
      status: "review", note: "上下に裂けた石造りの輪郭に、七つの黄水晶が並ぶ形。GPT Imageで制作。",
      image: { src: "./weapon-models/afterglow-concept.webp", alt: "残光レールガンのデザイン画", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review", note: "石段状の外装と銅帯、赤い織り込みを別々に造形。", measuredTriangles: 23208,
      image: { src: "./weapon-models/afterglow-high.webp", alt: "残光レールガンの高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/afterglow-high.glb", filename: "afterglow-high.glb", packed: true },
    },
    game: {
      status: "review", note: "輪郭を保ちながら三角形を約69%削減。PBR素材を同梱。", measuredTriangles: 7264,
      image: { src: "./weapon-models/afterglow-game.webp", alt: "残光レールガンのゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/afterglow-game.glb", filename: "afterglow-game.glb" },
    },
    integration: {
      status: "review", note: "本人限定の開発版に接続。読み込むまでは従来の表示を使用。実プレイ画面とFPSは未確認。",
    },
  },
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
      glb: { src: "./weapon-models/ember-heart-high.glb", filename: "ember-heart-high.glb", packed: true },
    },
    game: {
      status: "review",
      note: "甲殻と爪の輪郭を残して面数を約95%削減。画像・3Dプレビューで見た目を確認できます。",
      measuredTriangles: 9692,
      image: { src: "./weapon-models/ember-heart-game.webp", alt: "熾核の生体砲のゲーム用軽量3DをBlenderで撮影", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/ember-heart-game.glb", filename: "ember-heart-game.glb" },
    },
    integration: {
      status: "review",
      note: "本人限定の開発版に接続。読込が完了するまでは旧表示を使用。実プレイ画面での見え方・FPSは未確認です。",
    },
  },
  "bio-night": {
    concept: {
      status: "review",
      note: "紫の結晶翼が黒い腕輪から非対称に広がり、青い環が浮かぶ異界型。熾核の生体砲とは別の形状としてGPT Imageで制作。",
      image: { src: "./weapon-models/voidnight-concept.webp", alt: "虚夜の生体砲のデザイン画。紫の結晶翼と青い星の環を備えた腕装着型。", caption: "GPT Imageのデザイン画" },
    },
    source: {
      status: "review",
      note: "左右非対称の結晶翼、化石の支柱と革巻きの腕輪を別々に造形。青い環の内側に星が見えます。",
      measuredTriangles: 113780,
      image: { src: "./weapon-models/voidnight-high.webp", alt: "虚夜の生体砲の高精細3D", caption: "高精細3Dの撮影画像" },
      glb: { src: "./weapon-models/voidnight-high.glb", filename: "voidnight-high.glb", packed: true },
    },
    game: {
      status: "review",
      note: "結晶翼の輪郭を保ちつつ約92%削減。素材を同梱したゲーム用GLBです。",
      measuredTriangles: 9368,
      image: { src: "./weapon-models/voidnight-game.webp", alt: "虚夜の生体砲のゲーム用3D", caption: "ゲーム用3Dの撮影画像" },
      glb: { src: "./weapon-models/voidnight-game.glb", filename: "voidnight-game.glb" },
    },
    integration: {
      status: "review",
      note: "本人限定の開発版に接続。読込が完了するまでは旧表示を使用。実プレイ画面での見え方・FPSは未確認です。",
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

function formatSteps(carried: WeaponMilestone | undefined, simplified = false) {
  return productionSteps.map(step => {
    const progress = carried?.[step.id];
    const label = simplified
      ? (step.id === "concept" ? "今回の外装" : step.id === "source" ? "旧ゲーム用モデル" : step.label)
      : step.label;
    return {
      ...step, label, status: progress?.status ?? "pending",
      statusLabel: progress?.status === "complete" ? "完了" : progress?.status === "review" ? (step.id === "integration" ? "組込済・実画面未確認" : "確認待ち") : step.pending,
      note: progress?.note ?? step.guide,
      image: progress?.image,
      measuredTriangles: progress?.measuredTriangles,
      glb: progress?.glb,
    };
  });
}

function historicalMilestone(id: string) {
  return Object.hasOwn(weaponProductionMilestones, id) ? weaponProductionMilestones[id] : undefined;
}

// Keep the archived art data available for verifying backups.
export function getHistoricalWeaponProductionSteps(id: string) {
  return formatSteps(historicalMilestone(id));
}

export function getWeaponProductionSteps(id: string) {
  const previous = historicalMilestone(id);
  const current = getSimpleWeaponVisual(id);
  if (!current) return formatSteps(previous);
  const old = previous?.game;
  const name = weaponProductionEntries.find(row => row.id === id)?.name ?? id;
  return formatSteps({
    concept: { status: "review", note: "形を簡略化したゲーム独自の外装です。実物の再現ではありません。" + current.note + "。" },
    source: old ? {
      ...old,
      note: "差し替え前のゲーム用モデルを比較用に残しています。",
      image: old.image ? { ...old.image, alt: name + "の旧ゲーム用モデル", caption: "旧ゲーム用モデルを撮影" } : undefined,
    } : undefined,
    game: {
      status: "review",
      note: "新しい外装のGLBを撮影。名前・性能・レシピは変更していません。",
      measuredTriangles: current.triangles,
      image: { src: "./weapon-models/" + current.picture, alt: name + "の新しいゲーム用外装", caption: "新しいゲーム用GLBを撮影" },
      glb: { src: "./weapon-models/" + current.file, filename: current.file },
    },
    integration: {
      status: "review", note: "鍛冶屋の画像と一人称のモデル参照先を更新済み。実プレイでの見え方とFPSは未確認です。",
    },
  }, true);
}

export const weaponProductionCategoryCounts = WEAPON_CATEGORIES.map(category => ({
  id: category.i,
  name: category.name,
  count: weaponProductionEntries.filter(row => row.categoryId === category.i).length,
}));

export const countIntegratedWeaponProduction = () =>
  weaponProductionEntries.filter(row => weaponProductionMilestones[row.id]?.integration?.status === "complete").length;

export const countReadyWeaponProduction = () =>
  weaponProductionEntries.filter(row => !!weaponProductionMilestones[row.id]?.game?.glb).length;

export const countWiredWeaponProduction = () =>
  weaponProductionEntries.filter(row => !!weaponProductionMilestones[row.id]?.integration).length;
