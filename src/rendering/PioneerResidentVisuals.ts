import { Animation } from "@babylonjs/core/Animations/animation";
import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader";
import type { AssetContainer } from "@babylonjs/core/assetContainer";
import { Quaternion, Vector3 } from "@babylonjs/core/Maths/math.vector";
import { TransformNode } from "@babylonjs/core/Meshes/transformNode";
import type { Scene } from "@babylonjs/core/scene";
import "@babylonjs/loaders/glTF";

import catalogue from "../../data/pioneer-residents.json";

type Anchors = Record<string, { m:ArrayLike<number> }[]>;
export type ResidentMotion = { id:string; x:number; y:number; z:number; yaw:number; stride:number; pace:number };
type Track = { node:TransformNode; anim:Animation; base:Vector3|Quaternion; rotation:boolean };
type Resident = typeof catalogue[number];
type Slot = { pose?:ArrayLike<number>; asset?:AssetContainer; root?:TransformNode; loading?:boolean; retryAfter?:number; motion?:ResidentMotion; tracks?:Track[] };
const prefix="pioneer-npc:";

export class PioneerResidentVisuals {
  private readonly slots=new Map(catalogue.map(f=>[f.id,{} as Slot]));
  private closed=false;
  constructor(private readonly scene:Scene){}
  ready(id:string):boolean{return !!this.slots.get(id)?.asset;}
  sync(group:Anchors):void{
    if(this.closed)return;
    for(const f of catalogue){
      const slot=this.slots.get(f.id)!;
      slot.pose=group[prefix+f.id]?.[0]?.m;
      this.place(slot);
      if(slot.pose&&!slot.asset&&!slot.loading&&(slot.retryAfter??0)<performance.now()){
        this.load(f,slot);
      }
    }
  }
  update(motions:ResidentMotion[],nearby:boolean):void{
    for(const m of motions){
      const slot=this.slots.get(m.id);
      if(!slot)continue;
      slot.motion=m;
      this.place(slot);
      if(slot.root?.isEnabled()&&nearby)this.animate(slot);
    }
  }
  private animate(slot:Slot){
    const m=slot.motion;
    if(!m||!slot.tracks)return;
    const w=Math.min(1,m.pace*1.70);
    for(const t of slot.tracks){
      const keys=t.anim.getKeys();
      const sample=t.anim.evaluate(keys[0].frame+(keys.at(-1)!.frame-keys[0].frame)*m.stride);
      if(t.rotation){
        Quaternion.SlerpToRef(t.base as Quaternion,sample as Quaternion,w,t.node.rotationQuaternion!);
      }else{
        Vector3.LerpToRef(t.base as Vector3,sample as Vector3,w,t.node.position);
      }
    }
  }
  private place(slot:Slot){
    if(!slot.root)return;
    const m=slot.pose,v=slot.motion;
    if(m){
      if(v){
        slot.root.position.set(v.x,v.y,v.z);
        slot.root.rotation.y=v.yaw;
      }else{
        slot.root.position.set(m[12],m[13],m[14]);
        slot.root.rotation.y=Math.atan2(m[8],m[0]);
      }
    }
    slot.root.setEnabled(!!m);
  }
  private load(f:Resident,slot:Slot){
    slot.loading=true;
    const url=new URL("./pioneer-residents/"+f.id+".glb",location.href);
    void LoadAssetContainerAsync(url.href,this.scene,{pluginExtension:".glb"}).then(asset=>{
      if(this.closed){asset.dispose();return;}
      const triangles=asset.meshes.reduce((sum,m)=>sum+m.getTotalIndices()/3,0);
      const walk=asset.animationGroups.find(g=>g.name==="Walk");
      if(triangles<3500||triangles>7200||!walk||asset.skeletons[0]?.bones.length<8||!asset.meshes.some(m=>m.skeleton)){
        asset.dispose();throw Error("Invalid bundled civilian asset: "+f.id);
      }
      const tracks:Track[]=[];
      for(const {target,animation} of walk.targetedAnimations){
        const node=target as TransformNode;
        const rotation=animation.targetProperty==="rotationQuaternion";
        if(rotation)node.rotationQuaternion??=Quaternion.Identity();
        if(rotation||animation.targetProperty==="position"){
          tracks.push({node,anim:animation,rotation,base:rotation?node.rotationQuaternion!.clone():node.position.clone()});
        }
      }
      if(tracks.length<8){asset.dispose();throw Error("Missing civilian gait tracks "+f.id);}
      const root=new TransformNode("resident:"+f.id,this.scene);
      for(const m of asset.meshes)m.isPickable=false;
      slot.root=root;slot.asset=asset;slot.tracks=tracks;
      this.place(slot);
      asset.addAllToScene();
      for(const n of asset.rootNodes)n.parent=root;
      this.animate(slot);
    }).catch(error=>{
      slot.retryAfter=performance.now()+25000;
      console.warn("Could not load the local town character model.",f.id,error);
    }).finally(()=>{slot.loading=false;});
  }
  dispose():void{
    if(this.closed)return;
    this.closed=true;
    for(const v of this.slots.values()){
      v.asset?.dispose();
      v.root?.dispose(false);
    }
    this.slots.clear();
  }
}
