import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader";
import type { AssetContainer, InstantiatedEntries } from "@babylonjs/core/assetContainer";
import type { AnimationGroup } from "@babylonjs/core/Animations/animationGroup";
import { TransformNode } from "@babylonjs/core/Meshes/transformNode";
import { Quaternion, Vector3 } from "@babylonjs/core/Maths/math.vector";
import type { Scene } from "@babylonjs/core/scene";
import "@babylonjs/loaders/glTF";

import stems from "../../data/creature-models.json";

type Species = keyof typeof stems;
const speciesBySlot = new Map(Object.entries(stems).map(([id,m])=>[m.zone*3+m.slot,id as Species]));
const baseClips = ["Idle","Walk","Run","Attack","Hit","Death"];
type Part = { broken?: boolean };
export type CreatureView = {
  id: number; zone: number; boss: boolean; index: number; size: number;
  x: number; y: number; z: number; yaw: number; flight: number; speed: number; aggro: boolean;
  phase: number; stage: number; wind: number; windTotal?: number; attackKind?: string; impactTime?: number;
  impactKind?: string; hitTime?: number; life?: number; parts: Record<string,Part | undefined>;
};
type Cached = { template?: AssetContainer; failedUntil?: number; inflight?: boolean; verified?: boolean };
type Visible = {
  root: TransformNode; entries: InstantiatedEntries; groups: Map<string,AnimationGroup>;
  species: Species; tier: number; seen: number; clip?: AnimationGroup; pose: string; phase: number;
  parts: Map<string,TransformNode>; rotation: Quaternion;
};

export function speciesFor(e: Pick<CreatureView,"zone"|"index"|"boss">): Species | null {
  if(!e.boss&&e.index!==0&&e.index!==1)return null;
  return speciesBySlot.get(e.zone*3+(e.boss?2:e.index))??null;
}
export function chooseTier(distance: number, species: Species, previous?: number): number {
  const {near,far} = stems[species];
  if (previous === 0 && distance < near*1.15) return 0;
  if (previous === 2 && distance > far*.87) return 2;
  if (previous === 1 && distance > near*.87 && distance < far*1.15) return 1;
  return distance < near ? 0 : distance < far ? 1 : 2;
}
const clamp01 = (v: number) => Math.max(0,Math.min(1,v));
const cycle = (v: number) => ((v%1)+1)%1;
type Pose = { clip: string; phase: number };
export function choosePose(e: CreatureView, t: number, dead: boolean, species: Species): Pose {
  if (dead) return {clip:"Death",phase:clamp01((7-(e.life??7))/(species==="boss"?1.55:1.1))};
  // The peak of the model's strike meets the existing damage/shot trigger.
  if (e.wind>0) {
    const wind = Math.max(.001,e.windTotal??e.wind);
    return {clip:species==="boss"&&e.attackKind==="毒弾"?"Roar":"Attack",phase:clamp01(1-e.wind/wind)*.59};
  }
  const sinceImpact=t-(e.impactTime??-100);
  if (sinceImpact >= 0 && sinceImpact < .40) {
    return {clip:species==="boss"&&e.impactKind==="毒弾"?"Roar":"Attack",phase:.59+.41*sinceImpact/.4};
  }
  const sinceHit=t-(e.hitTime??-100);
  if (sinceHit>=0 && sinceHit<.22) return {clip:"Hit",phase:sinceHit/.22};
  if (stems[species].fit==="flying" && e.flight>.015) return {clip:"Flight",phase:cycle(t/.22+e.id)};
  if (e.speed > .18) return {clip:e.aggro?"Run":"Walk",phase:cycle(e.phase*(e.aggro?.48:.63))};
  return {clip:"Idle",phase:cycle(t*.49+e.id*7)};
}

/** Same unit ID is retained through LOD changes and the old runtime's corpse record. */
export class CreatureVisuals {
  private readonly templates = new Map<string,Cached>();
  private readonly actors = new Map<number,Visible>();
  private frame = 0;
  private installs = 0;
  private disposed = false;

  constructor(private readonly scene: Scene) {}
  begin(): void { this.frame++; this.installs=0; }

  private load(species: Species,tier: number): AssetContainer|undefined {
    const key=species+":"+tier;
    let resource=this.templates.get(key);
    if (!resource) this.templates.set(key,resource={});
    if (resource.template) return resource.template;
    if (resource.inflight || (resource.failedUntil??0)>performance.now()) return;
    const entry=resource;
    const model=stems[species];
    const url=new URL("./creatures/"+model.stem+"/"+model.lods[tier]+".glb",location.href);
    entry.inflight=true;
    void LoadAssetContainerAsync(url.href,this.scene,{pluginExtension:".glb"}).then(asset=>{
      if (this.disposed) {asset.dispose();return;}
      const tr=asset.meshes.reduce((n,m)=>n+m.getTotalIndices()/3,0);
      if (tr!==model.counts[tier+1] || !baseClips.every(name=>asset.animationGroups.some(g=>g.name===name&&g.targetedAnimations.length>=15))) {
        asset.dispose();
        throw new Error("Creature asset does not match checked metadata: "+key);
      }
      // Asset-container roots stay outside the scene; only actor instances render.
      entry.template=asset;
    }).catch(error=>{
      entry.failedUntil=performance.now()+25000;
      console.warn("Creature model unavailable; using procedural fallback.",key,error);
    }).finally(()=>{entry.inflight=false;});
  }

  private create(asset: AssetContainer,species: Species,tier: number,id: number): Visible {
    const pref="actor_"+id+"_";
    const root=new TransformNode(pref+"anchor",this.scene);
    const entries=asset.instantiateModelsToScene(name=>pref+name,false,{doNotInstantiate:false});
    const parts=new Map<string,TransformNode>();
    for(const r of entries.rootNodes) {
      // Container roots are TransformNodes in these GLBs. The legacy position is authoritative.
      if(r instanceof TransformNode) {
        r.parent=root;
        const all=[r,...r.getChildren(undefined,false)];
        for(const n of all) if(n instanceof TransformNode&&n.name.startsWith(pref)) {
          const key=n.name.slice(pref.length);
          if(!parts.has(key)) parts.set(key,n);
        }
      }
    }
    const groups=new Map<string,AnimationGroup>();
    // Babylon names a duplicate group with the same prefix callback.
    for(const group of entries.animationGroups) {
      const key=group.name.startsWith(pref)?group.name.slice(pref.length):group.name;
      groups.set(key,group);
    }
    return {root,entries,parts,groups,species,tier,seen:this.frame,pose:"",phase:0,rotation:Quaternion.Identity()};
  }

  private drop(v: Visible): void {
    for(const g of v.entries.animationGroups){g.stop(true);g.dispose();}
    v.root.dispose(false);
    for(const s of v.entries.skeletons)s.dispose();
  }

  draw(e: CreatureView, distance: number, t: number, dead: boolean): boolean {
    const species=speciesFor(e);
    if(!species||this.disposed)return false;
    const asset=stems[species];
    let v=this.actors.get(e.id);
    const tier=chooseTier(distance,species,v?.tier);
    const asked=this.load(species,tier);
    const alt=(asked||v||tier===2)?undefined:this.load(species,2);
    const ready=asked??alt;
    const readyTier=asked?tier:2;
    if(ready&&(!v||v.tier!==readyTier)&&this.installs<3) {
      this.installs++;
      const next=this.create(ready,species,readyTier,e.id);
      if(v)this.drop(v);
      this.actors.set(e.id,next);
      v=next;
    }
    if(!v)return false;
    v.seen=this.frame;
    const height = (e.flight||0) * (dead?1-clamp01((7-(e.life??7))/.72):1);
    v.root.position.set(e.x,e.y+height,e.z);
    Quaternion.FromEulerAnglesToRef(0,e.yaw,0,v.rotation);
    v.root.rotationQuaternion=v.rotation;
    const scale=e.size*asset.scale;
    v.root.scaling.setAll(scale);
    if(species==="boss") {
      const set=(key:string,enabled:boolean)=>{
        const p=v?.parts.get(key);
        if(p&&p.isEnabled(false)!==enabled)p.setEnabled(enabled);
      };
      set("Carapace",!e.parts.shell?.broken);
      set("Exposed_Core",!!e.parts.shell?.broken);
      set("Great_Horn",!e.parts.head?.broken);
      for(const side of ["L","R"])for(const limb of ["Front","Mid","Rear"])set(side+"_"+limb+"_Femur",!e.parts[side==="L"?"left":"right"]?.broken);
    }
    const pose=choosePose(e,t,dead,species);
    const next=v.groups.get(pose.clip)??v.groups.get("Idle");
    if(next!==v.clip) {
      v.clip?.stop(true);
      v.clip=next;
      next?.start(true);
      next?.pause();
    }
    // At long range, poses only update at a small fraction of display frequency.
    // New states/death and every new instance are evaluated immediately.
    if(v.pose!==pose.clip || tier!==2 || this.frame%4===0) {
      next?.goToFrame(next.from+(next.to-next.from)*pose.phase);
      v.phase=pose.phase;
    }
    v.pose=pose.clip;
    return true;
  }

  end(): void {
    for(const [id,v] of this.actors)if(v.seen!==this.frame){
      this.drop(v);
      this.actors.delete(id);
    }
  }
  snapshot() {
    return [...this.actors].map(([id,v])=>({
      id,species:v.species,lod:v.tier,pose:v.pose,phase:v.phase,treatedTriangles:stems[v.species].counts[v.tier+1],
      position:v.root.position.asArray(), yaw:v.rotation.toEulerAngles().y,
      // Inspect the rendered state, not merely the gameplay part flags.
      shell:v.parts.get("Carapace")?.isEnabled(false),horn:v.parts.get("Great_Horn")?.isEnabled(false),
      core:v.parts.get("Exposed_Core")?.isEnabled(false),
    }));
  }
  dispose(): void {
    this.disposed=true;
    for(const v of this.actors.values())this.drop(v);
    for(const v of this.templates.values())v.template?.dispose();
    this.actors.clear();this.templates.clear();
  }
}
