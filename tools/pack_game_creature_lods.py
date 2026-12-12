"""Lossless hosting transport for the shared runtime LODs; retain exact originals."""
from concurrent.futures import ThreadPoolExecutor
import gzip,hashlib,json,struct,sys
from pathlib import Path
root,retained,catalog=map(Path,sys.argv[1:4])
if root.resolve().is_relative_to(retained.resolve()) or retained.resolve().is_relative_to(root.resolve()):
 raise SystemExit("Use an independent original retention directory")
rows=json.loads(catalog.read_text()).values()
files=sorted({Path(r["stem"])/(str(lod)+".glb") for r in rows for lod in r["lods"]})
assert len(files)==90 and set(files)=={p.relative_to(root) for p in root.glob("*/*.glb")}
def pack(path):
 source=root/path
 data=source.read_bytes()
 assert 20<len(data)<32*1024*1024 and struct.unpack_from("<4sII",data)==(b"glTF",2,len(data))
 packed=source.with_suffix(".glb.gz")
 saved=retained/path
 assert not packed.exists() and not saved.exists()
 b=gzip.compress(data,compresslevel=6,mtime=0)
 assert len(b)<len(data) and gzip.decompress(b)==data
 packed.write_bytes(b)
 assert gzip.decompress(packed.read_bytes())==data
 return {"path":path.as_posix(),"bytes":len(data),"packed":len(b),"sha256":hashlib.sha256(data).hexdigest()}
with ThreadPoolExecutor(4) as pool:
 records=list(pool.map(pack,files))
for path in files:
 source=root/path
 saved=retained/path
 saved.parent.mkdir(parents=True,exist_ok=True)
 source.rename(saved)
 assert gzip.decompress(source.with_suffix(".glb.gz").read_bytes())==saved.read_bytes()
print(json.dumps(records,indent=2))
