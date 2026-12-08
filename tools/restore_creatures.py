#!/usr/bin/env python3
"""Restore creature files from repository transfer/*.part (Python 3, standard library only)."""
import argparse, base64, copy, hashlib, json, pathlib, struct

MASTERS = {
    'grassland_beetle_variants': (9725416, '7c24fc3fdf944595e477b1d54d493bd9da312674788c1124f0fc9df865ecb7a6'),
    'green_soldier_ant_highpoly': (10725932, '790db58c11fea635375ec250f7bbb0daefae78881f9b39a2c18f70d2e92d96cc'),
}
CLIPS = ['Idle','Walk','Run','Attack','Hit','Death']

def read_parts(root, name):
    d = root/'transfer'/name
    files = sorted(d.glob('*.part'))
    if [p.name for p in files] != [f'{i:03d}.part' for i in range(7)]:
        raise ValueError(f'{name}: missing or unexpected parts')
    data = b''.join(p.read_bytes() for p in files)
    size, digest = MASTERS[name]
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'{name}: size or SHA-256 mismatch')
    return data

def unpack(data):
    magic, version, size = struct.unpack_from('<4sII', data)
    assert (magic,version,size) == (b'glTF',2,len(data))
    n, tag = struct.unpack_from('<I4s',data,12); assert tag == b'JSON'
    j = json.loads(data[20:20+n]); k, tag = struct.unpack_from('<I4s',data,20+n); assert tag == b'BIN\0'
    assert 28+n+k == len(data)
    return j, data[28+n:28+n+k]

def pack(j,b):
    b = bytes(b); b += b'\0'*(-len(b)%4)
    j['buffers'] = [{'byteLength':len(b)}]
    a = json.dumps(j,ensure_ascii=False,separators=(',',':')).encode(); a += b' '*(-len(a)%4)
    return struct.pack('<4sII',b'glTF',2,28+len(a)+len(b))+struct.pack('<I4s',len(a),b'JSON')+a+struct.pack('<I4s',len(b),b'BIN\0')+b

def select_variant(j0,b0,variant):
    j = copy.deepcopy(j0); j['extras'].pop('variants',None)
    j['extras'].update(triangles=variant['triangles'],vertices=variant['vertices'])
    meshes = []; access = set()
    for node,index in zip(j['nodes'],variant['meshes']):
        if index is None:
            node.pop('mesh',None); continue
        node['mesh'] = len(meshes); mesh = j['meshes'][index]; meshes.append(mesh)
        for p in mesh['primitives']:
            access.update(p['attributes'].values()); access.add(p['indices'])
    j['meshes'] = meshes
    for a in j['animations']:
        for s in a['samplers']: access.update([s['input'],s['output']])
    ids = sorted(access); amap = {old:new for new,old in enumerate(ids)}
    j['accessors'] = [j['accessors'][i] for i in ids]
    for m in meshes:
        for p in m['primitives']:
            p['attributes'] = {k:amap[v] for k,v in p['attributes'].items()}; p['indices'] = amap[p['indices']]
    for a in j['animations']:
        for s in a['samplers']: s['input']=amap[s['input']]; s['output']=amap[s['output']]
    ids = sorted({a['bufferView'] for a in j['accessors']}|{i['bufferView'] for i in j['images']})
    vm = {old:new for new,old in enumerate(ids)}; views=[]; buf=bytearray()
    for i in ids:
        v = j['bufferViews'][i].copy(); start=v.get('byteOffset',0); length=v['byteLength']; buf.extend(b'\0'*(-len(buf)%4)); v['byteOffset']=len(buf); buf.extend(b0[start:start+length]); views.append(v)
    j['bufferViews']=views
    for a in j['accessors']: a['bufferView']=vm[a['bufferView']]
    for i in j['images']: i['bufferView']=vm[i['bufferView']]
    return pack(j,buf)

def stats(data):
    j,_=unpack(data)
    n=sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
    return n,len(j['nodes']),[a['name'] for a in j.get('animations',[])]

def write(root,path,data):
    p=root/path; p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():
        if p.read_bytes()==data: print(f'OK existing: {path}'); return
        raise FileExistsError(f'Refusing to overwrite different existing file: {path}')
    p.write_bytes(data); print(f'Restored: {path} ({len(data):,} bytes)')

def restore(root):
    beetle=read_parts(root,'grassland_beetle_variants'); ant=read_parts(root,'green_soldier_ant_highpoly')
    assert stats(ant)==(195680,28,CLIPS)
    write(root,'asset_sources/highpoly/green_soldier_ant_highpoly.glb',ant)
    j,b=unpack(beetle); variants=j['extras']['variants']
    out=['asset_sources/highpoly/grassland_beetle.glb','asset_sources/legacy/grassland_beetle_game.glb']+[f'public/assets/models/enemies/grassland_beetle/grassland_beetle_{n}.glb' for n in (4000,1500,400)]
    for v,path,n in zip(variants,out,[129680,32182,3946,1435,388]):
        data=select_variant(j,b,v); assert stats(data)==(n,23,CLIPS); write(root,path,data)
    for model,data in [('grassland_beetle_LOD',beetle),('green_soldier_ant',ant)]:
        template=root/f'tools/creature_previews/{model}.template.html'
        if template.is_file():
            s=template.read_text(encoding='utf-8'); assert s.count('__EMBEDDED_GLB_BASE64__')==1
            write(root,f'asset_sources/previews/{model}_restored.html',s.replace('__EMBEDDED_GLB_BASE64__',base64.b64encode(data).decode('ascii')).encode('utf-8'))
    print('Complete. Ant LOD geometry/reference images are in the separate handoff archive; ant LOD animation is unfinished.')

if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--root',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[1]); restore(p.parse_args().root.resolve())
