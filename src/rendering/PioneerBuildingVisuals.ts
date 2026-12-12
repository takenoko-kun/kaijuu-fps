import { LoadAssetContainerAsync } from "@babylonjs/core/Loading/sceneLoader";
import type { AssetContainer } from "@babylonjs/core/assetContainer";
import { TransformNode } from "@babylonjs/core/Meshes/transformNode";
import type { Scene } from "@babylonjs/core/scene";
import "@babylonjs/loaders/glTF";
import { pioneerStaticModels } from "../world/pioneer-town.js";
import { packedTownModelIds, townModelSource, townModelTransport } from "../buildings/visual-assets";

type Group=Record<string,{m:ArrayLike<number>}[]>;
type Slot={anchor?:ArrayLike<number>;frame?:TransformNode;container?:AssetContainer;loading?:boolean;retryAfter?:number;ready:boolean};
/** GLB replacements kept separate from the authoritative map and its collisions. */
export class PioneerBuildingVisuals {
  private readonly slots=new Map<string,Slot>(pioneerStaticModels.map((id:string)=>[id,{ready:false}]));
  private disposed=false;
  private readonly abortLoading=new AbortController();
  private packedIds?:Promise<ReadonlySet<string>>;
  // Bounded loads keep a town-wide initial sync from decoding 24 meshes at once.
  private activeLoads=0;
  private readonly maxConcurrentLoads=5;
  constructor(private readonly scene:Scene,private readonly fallback:(id:string,enabled:boolean)=>void){}
  sync(group:Group){
    if(this.disposed)return;
    for(const [id,slot] of this.slots){
      slot.anchor=group["town-building:"+id]?.[0]?.m;
      this.place(id,slot);
      if(slot.anchor&&!slot.ready&&!slot.loading&&this.activeLoads<this.maxConcurrentLoads&&(slot.retryAfter??0)<performance.now())this.load(id,slot);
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
  private packedRoutes(root:URL){
    if(!this.packedIds){
      const requested=fetch(new URL("manifest.json",root),{credentials:"same-origin",signal:this.abortLoading.signal}).then(async response=>{
        if(!response.ok)throw new Error("Town manifest unavailable: "+response.status);
        return packedTownModelIds(await response.json(),new Set(pioneerStaticModels));
      });
      this.packedIds=requested;
      // Legacy local clients can still load the known raw GLB routes. A transient
      // manifest failure is not cached for the next load or retry.
      void requested.catch(()=>{if(this.packedIds===requested)this.packedIds=undefined;});
    }
    return this.packedIds;
  }
  private async requestModel(id:string){
    const root=new URL("./town-buildings/",location.href);
    const packed=await this.packedRoutes(root).then(ids=>ids.has(id),()=>false);
    this.abortLoading.signal.throwIfAborted();
    const transport=townModelTransport(root,id+".glb",packed);
    const source=await townModelSource(transport,this.abortLoading.signal);
    this.abortLoading.signal.throwIfAborted();
    return LoadAssetContainerAsync(source,this.scene,{pluginExtension:".glb",...(typeof source==="string"?{}:{rootUrl:root.href,name:id+".glb"})});
  }
  private load(id:string,slot:Slot){
    slot.loading=true;
    this.activeLoads++;
    void this.requestModel(id).then(box=>{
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
      if(this.disposed)return;
      slot.retryAfter=performance.now()+30000;
      console.warn("Town model unavailable; kept its fallback.",id,error);
    }).finally(()=>{slot.loading=false;this.activeLoads--;});
  }
  dispose(){
    this.disposed=true;
    this.abortLoading.abort();
    for(const s of this.slots.values()){s.container?.dispose();s.frame?.dispose(false);}
    this.slots.clear();
  }
}
