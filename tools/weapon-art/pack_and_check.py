"""Resize raster payloads in a GLB without altering material assignments or geometry."""
import hashlib, io, json, struct, sys
from pathlib import Path
from PIL import Image

source,dest,limit,*rest=sys.argv[1:]
raw=Path(source).read_bytes()
assert struct.unpack_from('<4sII',raw)==(b'glTF',2,len(raw))
j,jtype=struct.unpack_from('<I4s',raw,12)
assert jtype==b'JSON'
D=json.loads(raw[20:20+j]); B=raw[28+j:]
assert len(D['buffers'])==1 and 'uri' not in D['buffers'][0]
g=bytearray()
targets={x['bufferView'] for x in D['images']}
tag={}
for i,d in enumerate(D['bufferViews']):
    assert d['buffer']==0
    s=d.get('byteOffset',0);p=B[s:s+d['byteLength']]
    tag[i]=hashlib.sha256(p).hexdigest()
    if i in targets:
        img=Image.open(io.BytesIO(p)).convert('RGB')
        img.thumbnail((int(limit),int(limit)),Image.Resampling.LANCZOS)
        f=io.BytesIO()
        img.save(f,format='JPEG',quality=86,optimize=False,subsampling=0)
        p=f.getvalue()
    g.extend(b'\0'*((-len(g))%4))
    d.update(byteOffset=len(g),byteLength=len(p))
    g.extend(p)
    if i not in targets: assert hashlib.sha256(p).hexdigest()==tag[i]
for im in D['images']: im['mimeType']='image/jpeg'
D['buffers'][0]['byteLength']=len(g)
J=json.dumps(D,separators=(',',':'),ensure_ascii=False).encode('utf-8')
J+=b' '*((-len(J))%4);g.extend(b'\0'*((-len(g))%4))
out=struct.pack('<4sII',b'glTF',2,28+len(J)+len(g))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(g),b'BIN\x00')+g
triangles=0; prims=0
for m in D['meshes']:
    for p in m['primitives']:
        assert p.get('mode',4)==4 and {'POSITION','TEXCOORD_0','NORMAL'} <= p['attributes'].keys()
        n=D['accessors'][p['indices']]['count']
        assert n%3==0
        triangles+=n//3;prims+=1
assert 5<=len(targets)<=10 and triangles>0 and len(out)<len(raw)
if rest: assert triangles<=int(rest[0]), triangles
assert not any('uri' in x for x in D['images'])
Path(dest).write_bytes(out)
print(json.dumps({'bytes':len(out),'triangles':triangles,'primitives':prims,'embedded_images':len(targets),'sha256':hashlib.sha256(out).hexdigest()}))
