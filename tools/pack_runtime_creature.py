#!/usr/bin/env python3
"""Pack a GLB LOD for the game; share PBR textures across LODs on the same origin."""
import hashlib, io, json, pathlib, struct, sys

processed={}
def palette(raw):
    key=hashlib.sha256(raw).digest()
    if key in processed:return processed[key]
    # A checkout without Pillow remains buildable, with fully lossless original textures.
    try:
        from PIL import Image
    except ImportError:
        return raw
    im=Image.open(io.BytesIO(raw)); max_axis=384
    if max(im.size)<=max_axis:return raw
    im.thumbnail((max_axis,max_axis),Image.Resampling.LANCZOS)
    buffer=io.BytesIO()
    im.save(buffer,format='PNG',optimize=True)
    value=buffer.getvalue();processed[key]=value;return value

def pack(src,out,lossless=False):
    src=pathlib.Path(src);out=pathlib.Path(out)
    b=src.read_bytes()
    ident,ver,size,length,js=struct.unpack_from('<4sIII4s',b)
    assert (ident,ver,size,js)==(b'glTF',2,len(b),b'JSON'), src.name
    j=json.loads(b[20:20+length])
    n,typ=struct.unpack_from('<I4s',b,20+length); assert typ==b'BIN\0'
    bin=b[28+length:28+length+n]
    out.parent.mkdir(parents=True,exist_ok=True)
    views=j['bufferViews']; removed=set()
    for image in j['images']:
        i=image.pop('bufferView'); v=views[i]; removed.add(i)
        start=v.get('byteOffset',0); raw=bin[start:start+v['byteLength']]
        if not lossless:raw=palette(raw)
        original=image.pop('mimeType')
        ext='png' if raw.startswith(b'\x89PNG') else {'image/png':'png','image/jpeg':'jpg'}[original]
        name='pbr-'+hashlib.sha256(raw).hexdigest()[:20]+'.'+ext
        target=out.parent/name
        if not target.exists():target.write_bytes(raw)
        image['uri']=name
    result=bytearray(); data=[]; mapping={}
    for i,v in enumerate(views):
        if i in removed:continue
        result.extend(b'\0'*(-len(result)%4));start=v.get('byteOffset',0)
        mapping[i]=len(data);data.append({**v,'byteOffset':len(result)})
        result.extend(bin[start:start+v['byteLength']])
    def rewrite(node):
        if isinstance(node,list):
            for a in node:rewrite(a)
        elif isinstance(node,dict):
            for key,value in node.items():
                if key=='bufferView':node[key]=mapping[value]
                else:rewrite(value)
    del j['bufferViews'];rewrite(j);j['bufferViews']=data
    result.extend(b'\0'*(-len(result)%4));j['buffers']=[{'byteLength':len(result)}]
    raw=json.dumps(j,separators=(',',':')).encode();raw+=b' '*(-len(raw)%4)
    out.write_bytes(struct.pack('<4sII',b'glTF',2,len(raw)+len(result)+28)+struct.pack('<I4s',len(raw),b'JSON')+raw+struct.pack('<I4s',len(result),b'BIN\0')+result)

if __name__=='__main__':
    flags=sys.argv[1:]; lossless="--lossless" in flags
    values=[v for v in flags if v!="--lossless"]
    if len(values)%2:raise SystemExit("provide GLB input/output pairs")
    for i in range(0,len(values),2):pack(values[i],values[i+1],lossless)
