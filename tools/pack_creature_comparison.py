"""Pack only workspace high comparisons; retain originals in a separate verified directory."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import sys

preview, retained, catalog = map(Path, sys.argv[1:4])
stems = sorted({v["stem"] for v in json.loads(catalog.read_text()).values()})
if set(stems) != {p.parent.name for p in preview.glob('*/highpoly.glb')}:
    raise SystemExit('Comparison source roster does not match the catalogue')
if not stems or retained.resolve().is_relative_to(preview.resolve()) or preview.resolve().is_relative_to(retained.resolve()):
    raise SystemExit('Choose a separate backup path')
tasks=[]
for stem in stems:
    source = preview / stem / 'highpoly.glb'
    backup = retained / stem / source.name
    packed = source.with_suffix('.glb.gz')
    if backup.exists() or packed.exists():
        raise SystemExit(f'Existing output; refusing to overwrite: {stem}')
    tasks.append((stem, source, backup, packed))

def compress(task):
    stem, source, backup, packed = task
    raw = source.read_bytes()
    if len(raw) > 32*1024*1024 or raw[:4]!=b'glTF':
        raise ValueError(f'Invalid GLB {source}')
    archive = gzip.compress(raw, compresslevel=9, mtime=0)
    assert gzip.decompress(archive) == raw
    if len(archive) >= len(raw):
        raise ValueError(f'Compression does not save space: {stem}')
    # No original is moved until every compressed file passes an exact byte comparison.
    packed.write_bytes(archive)
    assert gzip.decompress(packed.read_bytes()) == raw
    return {'stem':stem,'rawBytes':len(raw),'packedBytes':len(archive),'sha256':hashlib.sha256(raw).hexdigest()}

with ThreadPoolExecutor(max_workers=4) as pool:
    report=list(pool.map(compress,tasks))
for stem, source, backup, packed in tasks:
    backup.parent.mkdir(parents=True, exist_ok=True)
    source.rename(backup)
    assert gzip.decompress(packed.read_bytes()) == backup.read_bytes()
print(json.dumps(report,indent=2))
