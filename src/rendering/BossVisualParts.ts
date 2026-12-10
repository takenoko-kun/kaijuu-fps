/** One set of mesh group names for both the battle and the side-by-side inspector. */
export type BossPart = "shell"|"head"|"left"|"right"|"tail"|"wingL"|"wingR";
type BossMeshPart = { part: BossPart; nodes: readonly string[]; showWhenBroken?: true };

const limbs = (prefix:"L"|"R", names:readonly string[]):string[] => names.map(n=>prefix+"_"+n+"_Femur");
const plated = (count:number,tail?:string):BossMeshPart[] => [
  {part:"shell",nodes:["Carapace"]},
  {part:"shell",nodes:["Exposed_Core"],showWhenBroken:true},
  {part:"head",nodes:["Head_Armor"]},
  {part:"left",nodes:limbs("L",Array.from({length:count},(_,i)=>"Leg_"+(i+1)))},
  {part:"right",nodes:limbs("R",Array.from({length:count},(_,i)=>"Leg_"+(i+1)))},
  ...(tail ? [{part:"tail" as const,nodes:[tail]}] : []),
];
const dragon = ():BossMeshPart[] => [
  ...plated(2,"Tail_Armor_1"),
  {part:"wingL",nodes:["L_Wing_Shoulder","L_Wing_Web"]},
  {part:"wingR",nodes:["R_Wing_Shoulder","R_Wing_Web"]},
];
const bossSet: Readonly<Record<string,readonly BossMeshPart[]>> = {
  boss: [
    {part:"shell",nodes:["Carapace"]},
    {part:"shell",nodes:["Exposed_Core"],showWhenBroken:true},
    {part:"head",nodes:["Great_Horn"]},
    {part:"left",nodes:limbs("L",["Front","Mid","Rear"])},
    {part:"right",nodes:limbs("R",["Front","Mid","Rear"])},
  ],
  deepwoodBoss: plated(4),
  ruinedWardBoss: plated(2,"Tail_Armor_1"),
  skyscraperBoss: plated(1,"Tail_Armor_1"),
  imperialScorpionBoss: plated(4,"Tail_Armor_1"),
  glacialBoss: dragon(),
  calderaBoss: dragon(),
  hiveQueenBoss: plated(4),
  skyDevourerBoss: plated(1,"Tail_Armor_1"),
  worldDevourerBoss: dragon(),
};
export function bossVisualParts(species:string) {
  return Object.hasOwn(bossSet,species) ? bossSet[species] : undefined;
}
export function showBossParts(species:string,broken:(part:BossPart)=>boolean,set:(node:string,visible:boolean)=>void):void {
  for(const group of bossVisualParts(species)??[]){
    const visible=broken(group.part)===!!group.showWhenBroken;
    for(const node of group.nodes)set(node,visible);
  }
}
