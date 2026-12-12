/** Internal smoke fixture; excluded from the published Site. */
import {packedTownModelIds,townModelTransport,townModelSource} from "../src/buildings/visual-assets";
const root=new URL("town-buildings/",location.href);
const result=document.querySelector("#result")!;
const manifest=document.querySelector("#manifest")!;
document.querySelector("button")!.addEventListener("click",async()=>{
  result.textContent="確認中";
  try{
    const response=await fetch(new URL("manifest.json",root));
    if(!response.ok)throw new Error("manifest "+response.status);
    const input=await response.json();
    const expected: {file:string;sha256:string;old:number}[]=JSON.parse(manifest.textContent??"[]");
    const ids=packedTownModelIds(input,new Set(expected.map(x=>x.file.slice(0,-4))));
    if(ids.size!==24||expected.length!==24)throw new Error("manifest packing coverage");
    let pass=0,raw=0;
    for(let i=0;i<expected.length;i+=4)await Promise.all(expected.slice(i,i+4).map(async row=>{
      const output=await townModelSource(townModelTransport(root,row.file,ids.has(row.file.slice(0,-4))));
      if(typeof output==="string"||output.length!==row.old)throw new Error("decoded length "+row.file);
      const digest=await crypto.subtle.digest("SHA-256",new Uint8Array(output));
      const hex=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,"0")).join("");
      if(hex!==row.sha256)throw new Error("bytes differ "+row.file);
      pass++;
      raw+=output.length;
    }));
    result.textContent=pass+"／24モデルのSHA-256一致。復元 "+raw+" バイト。";
  }catch(error){result.textContent="失敗: "+String(error);}
});
