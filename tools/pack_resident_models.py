"""Keep CC0 textures embedded; reduce storage for the browser-only fixed poses."""
import argparse,hashlib,io,json,struct
from pathlib import Path
from PIL import Image
args=argparse.ArgumentParser()
args.add_argument("source",type=Path);args.add_argument("dest",type=Path);args.add_argument("originals",type=Path)
a=args.parse_args()
catalog=json.loads(Path("data/pioneer-residents.json").read_text())
a.dest.mkdir(exist_ok=True,parents=True)
licensed=[]
for row in catalog:
    id=row["id"];p=a.source/(id+".glb");raw=p.read_bytes()
    magic,ver,length,js,jtag=struct.unpack_from("<4sIII4s",raw)
    assert (magic,ver,length,jtag)==(b"glTF",2,len(raw),b"JSON")
    doc=json.loads(raw[20:20+js]);blob=raw[28+js:]
    assert len(doc["buffers"])==1 and len(doc["meshes"])==1
    assert all("uri" not in i for i in doc["images"])
    assert not doc.get("animations") and not doc.get("skins")
    mat=doc["materials"][0];pbr=mat["pbrMetallicRoughness"]
    assert all(v in pbr for v in ("baseColorTexture","metallicRoughnessTexture"))
    assert "normalTexture" in mat
    roles={doc["textures"][pbr["baseColorTexture"]["index"]]["source"]:"base",
           doc["textures"][pbr["metallicRoughnessTexture"]["index"]]["source"]:"orm",
           doc["textures"][mat["normalTexture"]["index"]]["source"]:"normal"}
    patches={}
    for n,img in enumerate(doc["images"]):
        view=doc["bufferViews"][img["bufferView"]];offset=view.get("byteOffset",0)
        source=Image.open(io.BytesIO(blob[offset:offset+view["byteLength"]])).convert("RGB")
        role=roles[n]
        source.thumbnail(((640 if role=="base" else 512),)*2,Image.Resampling.LANCZOS)
        buf=io.BytesIO()
        source.save(buf,format="JPEG",quality=89 if role=="base" else 85,optimize=True,subsampling=0)
        patches[img["bufferView"]]=buf.getvalue();img["mimeType"]="image/jpeg"
    data=bytearray()
    for i,v in enumerate(doc["bufferViews"]):
        o=v.get("byteOffset",0);b=patches.get(i,blob[o:o+v["byteLength"]])
        data.extend(b'\0'*(-len(data)%4));v["byteOffset"]=len(data);v["byteLength"]=len(b);data.extend(b)
    data.extend(b'\0'*(-len(data)%4));doc["buffers"][0]["byteLength"]=len(data)
    doc["asset"]["copyright"]="Source: Mint, CC0 1.0 Universal"
    doc["asset"]["extras"]={"source":"https://mint.gg/free-3d-models/"+row["slug"],
      "license":"https://creativecommons.org/publicdomain/zero/1.0/","processing":"Game mesh reduction and embedded texture optimization"}
    encoded=json.dumps(doc,separators=(",",":"),ensure_ascii=False).encode()
    encoded+=b" "*(-len(encoded)%4)
    packed=struct.pack("<4sIII4s",magic,ver,28+len(encoded)+len(data),len(encoded),jtag)+encoded
    packed+=struct.pack("<I4s",len(data),b"BIN\0")+data
    (a.dest/(id+".glb")).write_bytes(packed)
    tri=sum(doc["accessors"][primitive["indices"]]["count"]//3 for m in doc["meshes"] for primitive in m["primitives"])
    xyz=doc["accessors"][doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
    # Asset bounds are measured Y-up, at the sole.
    assert abs(xyz["min"][1])<.002 and abs(xyz["max"][1]-row["height"])<.015,(id,xyz["min"],xyz["max"])
    assert len(doc["images"])==3 and 3500<tri<=7200
    origin=a.originals/(row["slug"]+".glb")
    licensed.append(dict(id=id,filename=id+".glb",name=row["title"],provider="Mint",license="CC0-1.0",
       source=doc["asset"]["extras"]["source"],originalFilename=origin.name,
       originalSha256=hashlib.sha256(origin.read_bytes()).hexdigest(),sha256=hashlib.sha256(packed).hexdigest(),
       triangles=tri,bytes=len(packed),height=row["height"]))
    print(id,tri,len(packed))
(a.dest/"manifest.json").write_text(json.dumps(dict(version=1,models=licensed),indent=2)+"\n")
