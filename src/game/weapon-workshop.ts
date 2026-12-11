// All numerical values are original game balance, not real-world specifications.
type Recipe = Record<string,number>;
type Category = {i:number,name:string,damage:number,mag:number,rate:number,reload:number,range:number,pellets:number,spread:number,color:number,lv:number,cost:Recipe};
type Variant = readonly [id:string,name:string,damage:number,capacity:number,interval:number,reload:number,tint:number,note:string];
export type WorkshopWeapon = Category & {id:string,signature:string,legacy:boolean};
const BASE_NAMES=["支給型ハンドガン","開拓者SMG","制式アサルト","守備隊ショットガン","開拓者狙撃銃","制式ガトリング","制式ランチャー","制式レーザー","制式レールガン","制式生体砲"];
const OPTIONS: readonly (readonly Variant[])[]=[
 [["glock17","グロック17",.91,1.42,.83,.94,0x3e5360,"軽快な連射型"],["revolver","リボルバー",1.95,.5,1.63,1.6,0xa68c65,"少ない装弾数を一撃の威力で補う"],["m1911","M1911",1.32,.75,1.20,1.13,0x777f87,"扱いやすい高威力型"]],
 [["mp5","MP5",1.12,.94,1.18,.91,0x526173,"狙って連射しやすい型"],["p90","P90",.88,1.56,.90,1.16,0x7c7661,"装弾数を重視"],["vector","Vector",.82,.78,.65,1.10,0x787a81,"短時間に集中して撃つ高速型"]],
 [["m4","M4",.94,1.13,.83,1,0x576554,"バランス型"],["ak","AK系",1.29,.93,1.21,1.10,0x806250,"一発が重い型"]],
 [["m870","M870",1.16,.75,1.25,1.13,0x776054,"一射の威力を重視"],["m1014","M1014",.88,1.13,.76,1.12,0x68848d,"追撃しやすい連射型"]],
 [["m24","M24",1.17,1.0,1.18,.96,0x848375,"少ない手数で高い威力"],["l96","L96",.87,1.40,.81,1.10,0x516d78,"素早い追撃型"]],
 [["rotor-hail","霰旋のガトリング",.83,1.4,.75,1.19,0x5c7686,"長い連射で押す"],["rotor-crag","岩砕きのガトリング",1.34,.7,1.28,.97,0xa17855,"威力重視の重装型"]],
 [["rocket-ember","燼火ランチャー",1.28,.67,1.20,1.10,0xb97755,"高威力の範囲攻撃型"],["rocket-echo","反響ランチャー",.83,1.33,.78,.92,0x7c8099,"手数を増やす軽量型"]],
 [["laser-dawn","曙光レーザー",1.25,.73,1.16,.88,0xd99564,"高出力の射撃型"],["laser-mist","薄明レーザー",.87,1.4,.74,1.15,0x5e95a8,"照射を続けやすい持続型"]],
 [["rail-thunder","轟雷レールガン",1.32,.75,1.21,1.10,0x8879ad,"高威力の貫通射撃"],["rail-dusk","残光レールガン",.82,1.5,.79,.91,0x8b8e5e,"連続で貫通を狙える型"]],
 [["bio-flare","熾核の生体砲",1.24,.75,1.15,.91,0xaa5d55,"威力の高い獣核型"],["bio-night","虚夜の生体砲",.88,1.46,.78,1.17,0x6f739c,"手数を重視した異界型"]]
];
export const baseWeaponId=(i:number)=>"standard-"+i;
const round=(v:number)=>Math.round(v*1000)/1000;
export function buildWeaponCatalog(categories:readonly Category[]): WorkshopWeapon[] {
  return categories.flatMap(base=>{
    const normal:WorkshopWeapon={...base,id:baseWeaponId(base.i),name:BASE_NAMES[base.i],signature:"従来の装備を継ぐ標準型",legacy:true};
    return [normal,...OPTIONS[base.i].map(([id,name,damage,capacity,interval,reload,color,signature],i):WorkshopWeapon=>{
      const cost:Recipe=Object.fromEntries(Object.entries(base.cost).map(([key,v])=>[key,Math.ceil(v*(1.12+i*.10))]));
      if(base.i<=1){cost.shell=(cost.shell||0)+3+i;cost.fang=(cost.fang||0)+2+i;cost.bone=(cost.bone||0)+1;cost.z0=(cost.z0||0)+3+i;}
      return {...base,id,name,cost,signature,color,legacy:false,damage:Math.max(1,Math.round(base.damage*damage)),
        mag:Math.max(1,Math.round(base.mag*capacity)),rate:round(base.rate*interval),reload:round(base.reload*reload)};
    })];
  });
}
export const SLOT_COUNT=10;
const ITEM_KEYS=["med","stim","repair"] as const;
export type SlotEntry = `weapon/${string}`|`vehicle/${number}`|`item/${typeof ITEM_KEYS[number]}`;
export function parseSlot(raw:unknown,owned:Record<string,number>,vehicles:readonly unknown[]):SlotEntry|null {
  if(typeof raw!=="string")return null;
  const [kind,key,extra]=raw.split("/");
  if(extra!==undefined||!key)return null;
  if(kind==="weapon"&&Object.hasOwn(owned,key)&&owned[key]>0)return raw as SlotEntry;
  if(kind==="vehicle"&&/^(?:0|[1-9]\d*)$/.test(key)&&Number.isSafeInteger(+key)&&+key<vehicles.length&&vehicles[+key])return raw as SlotEntry;
  if(kind==="item"&&ITEM_KEYS.some(k=>k===key))return raw as SlotEntry;
  return null;
}
function safeLevel(value:unknown){
  return typeof value==="number"&&Number.isSafeInteger(value)&&value>0?value:0;
}
export function migrateArsenal(
  saved: {weapon?:unknown;weaponId?:unknown;weapons?:readonly unknown[];ownedWeapons?:unknown;vehicles?:readonly unknown[];quickSlots?:unknown;quickActive?:unknown},
  catalog:readonly WorkshopWeapon[],
){
  const prior = saved.ownedWeapons && typeof saved.ownedWeapons==="object" ? saved.ownedWeapons as Record<string,unknown> : null;
  const ownedWeapons:Record<string,number>={};
  for(const w of catalog){
    const levels=prior ? prior[w.id] : w.legacy ? saved.weapons?.[w.i] : 0;
    const n=safeLevel(levels);
    if(n)ownedWeapons[w.id]=n;
  }
  ownedWeapons[baseWeaponId(0)] ||= 1;
  const legacyId=typeof saved.weapon==="number"?baseWeaponId(saved.weapon):baseWeaponId(0);
  const requestedId=typeof saved.weaponId==="string"?saved.weaponId:legacyId;
  const active=catalog.find(w=>w.id===requestedId&&ownedWeapons[w.id])??catalog[0];
  const vehicles=saved.vehicles??[];
  const explicit=Array.isArray(saved.quickSlots)?saved.quickSlots:null;
  const quickSlots=Array.from({length:SLOT_COUNT},(_,i)=>parseSlot(explicit?explicit[i]:`weapon/${baseWeaponId(i)}`,ownedWeapons,vehicles));
  const savedIndex=saved.quickActive;
  const fallback=Math.max(0,quickSlots.indexOf(`weapon/${active.id}`));
  const quickActive=typeof savedIndex==="number"&&Number.isInteger(savedIndex)&&savedIndex>=0&&savedIndex<SLOT_COUNT ? savedIndex : fallback;
  return {ownedWeapons,weapon:active.i,weaponId:active.id,quickSlots,quickActive};
}
export function nextQuickSlot(slots:readonly (SlotEntry|null)[],active:number,delta:number){
  if(!delta)return active;
  const dir=Math.sign(delta);
  for(let i=1;i<=SLOT_COUNT;i++){
    const at=(active+i*dir+SLOT_COUNT)%SLOT_COUNT;
    if(slots[at])return at;
  }
  return active;
}
export function hotkeySlot(code:string){
  const match=/^(?:Digit|Numpad)([0-9])$/.exec(code);
  return match?(Number(match[1])+9)%10:-1;
}
