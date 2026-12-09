#!/usr/bin/env python3
"""Validate the actual browser build, rather than the source model metadata alone."""
import json, pathlib, struct, sys

root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'dist-workspace')
catalog=json.loads(pathlib.Path("data/creature-models.json").read_text(encoding="utf-8"))
specs=[(m["stem"],m["lods"],m["counts"],6+len(m["extraClips"])) for m in catalog.values()]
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
for name,levels,counts,nclips in specs:
    paths=[root/'preview-models'/name/(str(i)+'.glb') for i in ['highpoly',*levels]]
    j0,b0=parse(paths[0]);original=motions(j0,b0)
    for i,(p,want) in enumerate(zip(paths,counts)):
        j,b=parse(p)
        assert triangles(j)==want,p
        assert len(j['animations'])==nclips,p
        for img in j['images']:
            path=img['uri']
            assert path.startswith('pbr-') and pathlib.Path(path).name==path,p
            assert (p.parent/path).stat().st_size>0,p
        assert motions(j,b)==original,p
        if i:
            runtime=root/'creatures'/name/(str(levels[i-1])+'.glb')
            j,b=parse(runtime)
            assert triangles(j)==want and motions(j,b)==original,runtime
            for img in j['images']:
                path=img['uri']
                assert path.startswith('pbr-') and pathlib.Path(path).name==path,runtime
                assert (runtime.parent/path).stat().st_size>0,runtime
    print(name,counts,nclips,"real clips, timing/joints byte-equivalent across tiers")
