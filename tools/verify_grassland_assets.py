#!/usr/bin/env python3
"""Validate the actual browser build, rather than the source model metadata alone."""
import hashlib, json, pathlib, struct, sys

root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'dist-workspace')
previous=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else None
workspace=(root/"creatures").is_dir()
catalog=json.loads(pathlib.Path("data/creature-models.json").read_text(encoding="utf-8"))
specs=[(m["stem"],m["lods"],m["counts"],6+len(m["extraClips"]),m["tracks"]) for m in catalog.values()]
def parse(path):
    raw=path.read_bytes(); magic,ver,length,jlen,kind=struct.unpack_from('<4sIII4s',raw)
    assert (magic,ver,length,kind)==(b'glTF',2,len(raw),b'JSON'),path
    content=json.loads(raw[20:20+jlen]); n,kind=struct.unpack_from('<I4s',raw,20+jlen)
    assert kind==b'BIN\0' and n==len(raw)-28-jlen,path
    return content,raw[28+jlen:]
def triangles(j):
    return sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
def data(j,b,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
    start=v.get('byteOffset',0)+a.get('byteOffset',0)
    size=struct.calcsize({5126:'f',5123:'H',5125:'I'}[a['componentType']])
    size*=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    return b[start:start+size]
def motions(j,b):
    return {
      (a['name'], ch['target']['node'], ch['target']['path']):tuple(
          data(j,b,a['samplers'][ch['sampler']][k]) for k in ('input','output'))
      for a in j['animations'] for ch in a['channels']
    }
def assets(j,p):
    for img in j['images']:
        path=img['uri']
        assert path.startswith('pbr-') and pathlib.Path(path).name==path,p
        raw=(p.parent/path).read_bytes()
        assert raw and hashlib.sha256(raw).hexdigest()[:20]==path[4:24],p
def no_image_uri(j):
    return {**j,"images":[{k:v for k,v in im.items() if k!="uri"} for im in j["images"]]}
def files_unchanged(a,b):
    assert a.read_bytes()==b.read_bytes(),(a,b)
    j,_=parse(a)
    for im in j["images"]:
        files=a.parent/im["uri"],b.parent/im["uri"]
        assert files[0].read_bytes()==files[1].read_bytes(),files
for name,levels,counts,nclips,ntracks in specs:
    high=root/'preview-models'/name/'highpoly.glb'
    paths=[high]+[root/('creatures' if workspace else 'preview-models')/name/(str(i)+'.glb') for i in levels]
    j0,b0=parse(high);original=motions(j0,b0)
    if previous:
        files_unchanged(high,previous/'preview-models'/name/'highpoly.glb')
    for i,(p,want) in enumerate(zip(paths,counts)):
        j,b=parse(p)
        assert triangles(j)==want and len(j['animations'])==nclips,p
        # Rigid segmented creatures animate a joint node hierarchy without a
        # glTF skin; deformable meshes use skins. Preserve either representation.
        assert all(len(a["channels"])==ntracks for a in j["animations"]), p
        assert len({key[1] for key in original})>2
        assert motions(j,b)==original,p
        assets(j,p)
        if previous and i:
            files_unchanged(p,previous/'creatures'/name/p.name)
            old_j,old_b=parse(previous/'preview-models'/name/p.name)
            # Geometry, UVs, skin/animation bytes and PBR materials/swatches are
            # identical; only the previous dev-only textures may be larger.
            assert no_image_uri(j)==no_image_uri(old_j) and b==old_b,p
            assert not (root/'preview-models'/name/p.name).exists(),p
    print(name,counts,nclips,"rigged clips, matching motion and PBR")
