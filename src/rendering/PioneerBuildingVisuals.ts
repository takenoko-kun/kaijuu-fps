import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader";
import type { AssetContainer } from "@babylonjs/core/assetContainer";
import { TransformNode } from "@babylonjs/core/Meshes/transformNode";
import type { Scene } from "@babylonjs/core/scene";
import "@babylonjs/loaders/glTF";
import { pioneerBespokeBuildings } from "../world/pioneer-town.js";

type Group=Record<string,{m:ArrayLike<number>}[]>;
type Slot={anchor?:ArrayLike<number>;frame?:TransformNode;container?:AssetContainer;loading?:boolean;retryAfter?:number;ready:boolean};
/** GLB replacements kept separate from the authoritative map and its collisions. */
export class PioneerBuildingVisuals {
  private readonly slots=new Map<string,Slot>(pioneerBespokeBuildings.map((id:string)=>[id,{ready:false}]));
  private disposed=false;
  constructor(private readonly scene:Scene,private readonly fallback:(id:string,enabled:boolean)=>void){}
  sync(group:Group){
    if(this.disposed)return;
    for(const [id,slot] of this.slots){
      slot.anchor=group["town-building:"+id]?.[0]?.m;
      this.place(id,slot);
      if(slot.anchor&&!slot.ready&&!slot.loading&&(slot.retryAfter??0)<performance.now())this.load(id,slot);
    }
  }
  private place(id:string,slot:Slot){
    if(slot.frame&&slot.anchor){
      const m=slot.anchor;
      slot.frame.position.set(m[12],m[13],m[14]);
      slot.frame.rotation.y=Math.atan2(m[8],m[0]);
    }
    slot.frame?.setEnabled(!!slot.anchor);
    this.fallback(id,!!slot.anchor&&!slot.ready);
  }
  private load(id:string,slot:Slot){
    slot.loading=true;
    const path=new URL("./town-buildings/"+id+".glb",location.href).href;
    void LoadAssetContainerAsync(path,this.scene,{pluginExtension:".glb"}).then(box=>{
      if(this.disposed){box.dispose();return;}
      const tris=box.meshes.reduce((n,m)=>n+m.getTotalIndices()/3,0);
      if(tris<400||tris>9000||box.animationGroups.length||box.skeletons.length){box.dispose();throw new Error("Invalid town GLB: "+id);}
      const frame=new TransformNode("town-building:"+id,this.scene);
      for(const m of box.meshes)m.isPickable=false;
      box.addAllToScene();
      for(const node of box.rootNodes)node.parent=frame;
      slot.frame=frame;slot.container=box;slot.ready=true;
      this.place(id,slot);
    }).catch(error=>{
      slot.retryAfter=performance.now()+30000;
      console.warn("Town model unavailable; kept its fallback.",id,error);
    }).finally(()=>{slot.loading=false;});
  }
  dispose(){
    this.disposed=true;
    for(const s of this.slots.values()){s.container?.dispose();s.frame?.dispose(false);}
    this.slots.clear();
  }
}
