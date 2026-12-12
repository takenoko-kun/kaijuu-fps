import assert from 'node:assert/strict';
import { readdir, readFile, access } from 'node:fs/promises';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import { gzipSync, gunzipSync } from 'node:zlib';
import { test } from 'node:test';
import { fetchPackedCreature } from '../src/preview/packed-creature.ts';
const fixture = Buffer.from('676c54460200000018000000040000004a534f4e7b7d2020','hex');
const file = new URL('https://game.example/preview-models/animal/highpoly.glb');
test('workspace requests the packed file and handles raw and transparently decoded bytes',async t=>{
  const signal=new AbortController().signal;
  const fetch=t.mock.method(globalThis,'fetch',async (url,init)=>{
    assert.equal(url.href,file.href+'.gz');
    assert.equal(init.credentials,'same-origin');
    assert.equal(init.signal,signal);
    return new Response(gzipSync(fixture));
  });
  assert.deepEqual(Buffer.from(await fetchPackedCreature(file,signal)),fixture);
  fetch.mock.mockImplementationOnce(async()=>new Response(fixture),1);
  assert.deepEqual(Buffer.from(await fetchPackedCreature(file,signal)),fixture);
});
test('packed loader rejects absent, corrupt and wrong format data',async t=>{
  const fetch=t.mock.method(globalThis,'fetch',async()=>new Response(null,{status:404}));
  await assert.rejects(fetchPackedCreature(file),/404/);
  fetch.mock.mockImplementation(async()=>new Response('<html>Unexpected proxy page</html>'));
  await assert.rejects(fetchPackedCreature(file),/形式/);
  fetch.mock.mockImplementation(async()=>new Response(Buffer.from([31,139,0,3,5,6])));
  await assert.rejects(fetchPackedCreature(file));
  fetch.mock.mockImplementation(async()=>new Response(gzipSync(Buffer.alloc(33*1024*1024))));
  await assert.rejects(fetchPackedCreature(file),/上限/);
});
test('a cancelled request never returns decoded data',async t=>{
  t.mock.method(globalThis,'fetch',async()=>new Response(gzipSync(fixture)));
  const aborter=new AbortController();
  aborter.abort();
  await assert.rejects(fetchPackedCreature(file,aborter.signal),{name:'AbortError'});
});
test('30 current models decode exactly; same-relative PNG references, triangle counts and animation tracks still match',async t=>{
  const p=process.env.CH_CREATURE_PACK, o=process.env.CH_CREATURE_ORIGINALS;
  if(!p||!o) return t.skip('provide the staged deployment and exact archive originals');
  const catalog=JSON.parse(await readFile(new URL('../data/creature-models.json',import.meta.url)));
  const loaded=await readdir(p);
  assert.equal(loaded.length,Object.keys(catalog).length);
  const baseClips=['Idle','Walk','Run','Attack','Hit','Death'];
  let checkedTextures=0;
  for (const c of Object.values(catalog)){
    const body=await readFile(join(p,c.stem,'highpoly.glb.gz'));
    const data=gunzipSync(body);
    const original=await readFile(join(o,c.stem,'highpoly.glb'));
    assert.equal(createHash('sha256').update(data).digest('hex'),createHash('sha256').update(original).digest('hex'),c.stem);
    const gltf=JSON.parse(data.toString('utf8',20,20+data.readUInt32LE(12)));
    for (const im of gltf.images??[]) {
      if(!im.uri) continue;
      assert.match(im.uri,/^pbr-[0-9a-f]+\.png$/);
      await access(join(p,c.stem,im.uri));checkedTextures++;
    }
    const nTris=gltf.meshes.flatMap(m=>m.primitives).reduce((n,m)=>n+gltf.accessors[m.indices].count/3,0);
    assert.equal(nTris,c.counts[0],c.stem);
    for (const clip of [...baseClips,...c.extraClips]) {
      assert.equal(gltf.animations.find(a=>a.name===clip)?.channels.length,c.tracks,c.stem+': '+clip);
    }
  }
  assert.ok(checkedTextures>100);
});
