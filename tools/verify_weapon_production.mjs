import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { after, test } from 'node:test';
import { gunzipSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import { fetchPackedCreature as fetchPackedGlb } from '../src/preview/packed-creature.ts';
import { build } from 'esbuild';
import { WEAPON_CATEGORIES } from '../src/game/weapon-categories.ts';
import { buildWeaponCatalog } from '../src/game/weapon-workshop.ts';

const temp = await mkdtemp(join(tmpdir(), 'colossus-weapon-production-'));
after(() => rm(temp, { recursive: true, force: true }));
const workspace = fileURLToPath(new URL('../src/workspace/', import.meta.url));
await build({
  entryPoints: [join(workspace, 'weapon-production-data.ts'), join(workspace, 'shell.ts')],
  outdir: temp, outExtension: { '.js': '.mjs' }, bundle: true, format: 'esm',
});
const modulePath = name => pathToFileURL(join(temp, name + '.mjs')).href;
const data = await import(modulePath('weapon-production-data'));

test('production inventory lists the exact same 32 weapons and all 10 runtime categories', () => {
  const roster = buildWeaponCatalog(WEAPON_CATEGORIES);
  assert.equal(roster.length, 32);
  assert.deepEqual(data.weaponProductionEntries.map(row => [row.id, row.categoryId, row.name]),
    roster.map(w => [w.id, w.i, w.name]));
  assert.deepEqual(data.weaponProductionCategoryCounts.map(c => c.count), [4,4,3,3,3,3,3,3,3,3]);
  assert.equal(new Set(data.weaponProductionEntries.map(row => row.id)).size, 32);
});

test('category filtering, full-width input, hiragana aliases and multiword search', () => {
  assert.deepEqual(data.filterWeaponProductionEntries(0, 'はんどがん').map(row => row.id),
    ['standard-0', 'glock17', 'revolver', 'm1911']);
  assert.deepEqual(data.filterWeaponProductionEntries(null, 'ｐ９０ サブマシン').map(row => row.id), ['p90']);
  assert.deepEqual(data.filterWeaponProductionEntries(0, 'p90'), []);
  assert.deepEqual(data.filterWeaponProductionEntries(null, 'no such weapon'), []);
});

test('stage states distinguish unverified work from real produced assets', () => {
  assert.equal(data.countIntegratedWeaponProduction(),
    data.weaponProductionEntries.filter(row => data.getWeaponProductionSteps(row.id).at(-1).status === 'complete').length);
  const unscheduled = data.getWeaponProductionSteps('unknown-id');
  assert.deepEqual(unscheduled.map(s => s.statusLabel), ['未作成', '未制作', '未制作', '未反映']);
  assert.ok(unscheduled.every(s => !s.image && s.measuredTriangles === undefined));
  for (const row of data.weaponProductionEntries) {
    for (const step of data.getWeaponProductionSteps(row.id)) {
      if (step.status === 'pending') assert.ok(!step.image && step.measuredTriangles === undefined);
    }
  }
});

test('Ember-Heart is wired, but the ledger does not claim live QA', () => {
  const [concept, source, game, integrated] = data.getWeaponProductionSteps('bio-flare');
  assert.match(concept.image.src, /ember-heart-concept\.webp$/);
  assert.equal(source.measuredTriangles, 181484);
  assert.equal(game.measuredTriangles, 9692);
  assert.match(source.glb.filename, /-high\.glb$/);
  assert.match(game.glb.filename, /-game\.glb$/);
  assert.ok(source.measuredTriangles / game.measuredTriangles > 18);
  assert.equal(integrated.status, 'review');
  assert.match(integrated.statusLabel, /実画面未確認/);
  assert.ok(data.countWiredWeaponProduction() >= 1);
  assert.ok(data.countIntegratedWeaponProduction() < data.countWiredWeaponProduction());
});

test('the two new models are distinct and both ledger entries remain pending a live check', () => {
  const rows = ['standard-0','laser-dawn'].map(data.getWeaponProductionSteps);
  assert.notEqual(rows[0][2].glb.src, rows[1][2].glb.src);
  for (const [concept, high, game, integrated] of rows) {
    assert.ok(concept.image.src.endsWith('-concept.webp'));
    assert.ok(high.measuredTriangles > game.measuredTriangles * 2.5);
    assert.match(integrated.statusLabel,/実画面未確認/);
  }
});

test('Mist and Afterglow are distinct new entries and do not claim real rendered QA',()=>{
  const rows=['laser-mist','rail-dusk'].map(data.getWeaponProductionSteps);
  assert.notEqual(rows[0][2].glb.src,rows[1][2].glb.src);
  for (const [concept,high,game,visible] of rows) {
    assert.match(concept.image.src,/-concept\.webp$/);
    assert.ok(high.measuredTriangles>game.measuredTriangles*3);
    assert.match(visible.statusLabel,/実画面未確認/);
  }
});
test('Storm Crescent and Jade Nacre have independent models and honest production statuses',()=>{
  const rows=['rail-thunder','standard-9'].map(data.getWeaponProductionSteps);
  assert.notEqual(rows[0][1].glb.src,rows[1][1].glb.src);
  assert.notEqual(rows[0][2].glb.src,rows[1][2].glb.src);
  for (const [concept,high,game,live] of rows) {
    assert.ok(concept.image.src.endsWith('-concept.webp'));
    assert.ok(game.measuredTriangles<=12000);
    assert.ok(high.measuredTriangles>game.measuredTriangles*3);
    assert.match(live.statusLabel,/実画面未確認/);
  }
});
test('the standard laser, standard rail and Hail Rotor each have an independent light model, high source and concept',()=>{
  const keys=['standard-7','standard-8','rotor-hail'];
  const models=new Set();
  for(const id of keys){
    const [concept,high,game,live]=data.getWeaponProductionSteps(id);
    assert.ok(concept.image.src.endsWith('-concept.webp'));
    assert.ok(high.measuredTriangles>game.measuredTriangles*2.5);
    assert.ok(game.measuredTriangles<=12000);
    assert.match(live.statusLabel,/実画面未確認/);
    models.add(high.glb.src); models.add(game.glb.src);
  }
  assert.equal(models.size,6);
});
test('Crag, Ember Bloom and Moon Gong are distinct in all production stages',()=>{
  const keys=['rotor-crag','rocket-ember','rocket-echo'];
  const models=new Set();
  for(const id of keys){
    const [concept,high,game,live]=data.getWeaponProductionSteps(id);
    assert.ok(concept.image.src.endsWith('-concept.webp'));
    assert.ok(high.measuredTriangles>game.measuredTriangles*2.5);
    assert.ok(game.measuredTriangles<=12000);
    assert.match(live.statusLabel,/実画面未確認/);
    models.add(high.glb.src); models.add(game.glb.src);
  }
  assert.equal(models.size,6);
});
test('standard issue rosette and lilac lantern retain independently authored shapes and review status',()=>{
  const models=new Set();
  for(const id of ['standard-5','standard-6']){
    const [concept,high,game,live]=data.getWeaponProductionSteps(id);
    assert.ok(concept.image.src.endsWith('-concept.webp'));
    assert.ok(high.measuredTriangles>game.measuredTriangles*2.5);
    assert.ok(game.measuredTriangles<=12000);
    assert.match(live.statusLabel,/実画面未確認/);
    models.add(high.glb.src);models.add(game.glb.src);
  }
  assert.equal(models.size,4);
});
test('Cicada Lantern and Dawn Reliquary have unique concept and GLB files and no live status claim',()=>{
  const ids=['standard-1','standard-2'], assets=new Set();
  for(const id of ids){
    const [concept,high,game,live]=data.getWeaponProductionSteps(id);
    assert.ok(concept.image.src.endsWith('-concept.webp'));
    assert.ok(high.measuredTriangles>game.measuredTriangles*2.5);
    assert.ok(game.measuredTriangles<=12000);
    assert.match(live.statusLabel,/実画面未確認/);
    for(const asset of [concept.image.src,high.glb.src,game.glb.src]) assets.add(asset);
  }
  assert.equal(assets.size,6);
  assert.equal(data.countWiredWeaponProduction(),32);
});
test('Citadel Ward and Azure Navigator are distinct models, with an explicit live QA limit',()=>{
  for(const id of ['standard-3','standard-4']){
    const [concept,high,game,live]=data.getWeaponProductionSteps(id);
    assert.match(concept.image.src,/-concept\.webp$/);
    assert.ok(high.measuredTriangles>game.measuredTriangles*2.5);
    assert.ok(game.measuredTriangles<=12000);
    assert.equal(high.glb.packed,true);
    assert.ok(!game.glb.packed);
    assert.match(live.statusLabel,/実画面未確認/);
  }
  const parts=['standard-3','standard-4'].flatMap(id=>data.getWeaponProductionSteps(id).slice(0,3).map(x=>x.image.src));
  assert.equal(new Set(parts).size,6);
});
test('the packed inspection GLBs decompress byte-for-byte; gameplay GLBs stay on the direct route', async t=>{
  const root=process.env.CH_WEAPON_ASSETS;
  const originals=process.env.CH_WEAPON_REVIEW_ORIGINALS;
  const ids=["p90","mp5","l96","m1014","m870","vector","revolver","glock17","m24","m4","m1911","ak","rocket-echo","standard-8","rail-thunder","rail-dusk","laser-mist","standard-0","bio-night", "bio-flare", "standard-9", "rocket-ember", "standard-1", "standard-5", "rotor-crag", "standard-6", "rotor-hail", "standard-2", "standard-7", "laser-dawn", "standard-3", "standard-4"];
  assert.equal(data.weaponProductionEntries.filter(row=>data.getHistoricalWeaponProductionSteps(row.id)[1].glb?.packed).length,ids.length);
  assert.ok(data.weaponProductionEntries.every(row=>!data.getHistoricalWeaponProductionSteps(row.id)[2].glb?.packed));
  if(!root||!originals) return t.skip('provide both serving and original model dirs');
  for(const id of ids){
    const ref=data.getHistoricalWeaponProductionSteps(id)[1].glb;
    assert.equal(ref.packed,true);
    const original=await readFile(join(originals,ref.filename));
    const gzip=await readFile(join(root,ref.filename+'.gz'));
    assert.deepEqual(gunzipSync(gzip),original);
    assert.equal(original.toString('ascii',0,4),'glTF');
    const mock=t.mock.method(globalThis,'fetch',async (url,init)=>{
      assert.equal(url.pathname,'/weapon-models/'+ref.filename+'.gz');
      assert.equal(init.credentials,'same-origin');
      return new Response(gzip);
    });
    try {
      const bytes=await fetchPackedGlb(new URL(ref.src,'https://preview.invalid/'));
      assert.equal(createHash('sha256').update(bytes).digest('hex'),createHash('sha256').update(original).digest('hex'));
    } finally {mock.mock.restore();}
  }
});
class FixtureElement {
  children = [];
  listeners = new Map();
  attributes = new Map();
  dataset = {};
  classList = { remove() {}, toggle() {} };
  text = '';
  value = '';
  constructor(tag = 'div', id = '') {
    this.tag = tag;
    this.id = id;
    this.hidden = false;
    if (tag === 'iframe') {
      this.messages = [];
      this.contentWindow = { postMessage: payload => this.messages.push(payload) };
      this.sandbox = { add() {} };
    }
  }
  get textContent() { return this.text + this.children.map(e => e.textContent).join(''); }
  set textContent(value) { this.text = value; this.children = []; }
  setAttribute(name, value) { this.attributes.set(name, value); }
  getAttribute(name) { return this.attributes.get(name); }
  append(...nodes) { this.children.push(...nodes); }
  replaceChildren(...nodes) { this.children = nodes; }
  addEventListener(kind, callback) { this.listeners.set(kind, callback); }
  fire(kind, event = {}) { this.listeners.get(kind)?.(event); }
  focus() { this.focused = true; }
  querySelectorAll(selector) {
    assert.equal(selector, 'button[data-weapon]');
    return collect(this, child => child.tag === 'button' && child.dataset.weapon);
  }
}
function collect(node, predicate) {
  return [...(predicate(node) ? [node] : []), ...node.children.flatMap(child => collect(child, predicate))];
}

test('workspace lists Weapon Review as a top-level development tab, not a debug subtab', async () => {
  const html = await readFile(new URL('../workspace.html', import.meta.url), 'utf8');
  assert.match(html, /class="tabs"[\s\S]*id="tab-buildings"[\s\S]*id="tab-weapons"[^>]+aria-controls="panel-weapons"[^>]*>武器確認<\/button>[\s\S]*id="tab-debug"[^>]+aria-controls="panel-game"/);
  assert.match(html, /id="panel-weapons"[^>]+aria-labelledby="tab-weapons"/);
  assert.doesNotMatch(html, /id="(?:debug-tabs|tab-debug-weapons)"/);
});

test('top-level Weapon Review retains the ledger and reuses the inactive game iframe', async () => {
  const saved = new Map();
  for (const key of ['document','location','Option','addEventListener','localStorage']) {
    saved.set(key, Object.getOwnPropertyDescriptor(globalThis, key));
  }
  try {
    const ids = ['tab-game','tab-units','tab-maps','tab-buildings','tab-weapons','tab-debug',
      'panel-game','panel-units','panel-maps','panel-buildings','panel-weapons'];
    const dom = Object.fromEntries(ids.map(id => [id, new FixtureElement('div', id)]));
    const frames = [];
    globalThis.document = {
      body: new FixtureElement(),
      querySelector: id => dom[id.slice(1)],
      createElement: tag => {
        const element = new FixtureElement(tag);
        if (tag === 'iframe') frames.push(element);
        return element;
      },
    };
    globalThis.location = { hash: '', origin: 'http://preview.invalid' };
    globalThis.Option = class extends FixtureElement {
      constructor(label, value) { super('option'); this.textContent = label; this.value = value; }
    };
    globalThis.addEventListener = () => {};
    Object.defineProperty(globalThis, 'localStorage', {
      configurable: true, value: {
        getItem: () => assert.fail('Production catalogue should not read save data'),
        setItem: () => assert.fail('Production catalogue should not write save data'),
      },
    });
    await import(modulePath('shell'));
    assert.equal(frames.length, 1);
    assert.equal(dom['panel-weapons'].hidden, true);
    dom['tab-debug'].fire('click');
    assert.equal(dom['panel-weapons'].hidden, true);
    assert.equal(frames.at(0).messages.at(-2).enabled, true);
    assert.equal(frames.at(0).messages.at(-1).active, true);

    dom['tab-weapons'].fire('click');
    const panel = dom['panel-weapons'];
    assert.equal(panel.hidden, false);
    assert.equal(dom['panel-game'].hidden, true);
    assert.equal(frames.length, 1);
    assert.equal(frames.at(0).messages.at(-2).enabled, false);
    assert.equal(frames.at(0).messages.at(-1).active, false);
    assert.equal(collect(panel, child => child.dataset.weapon).length, 32);
    assert.match(panel.textContent, /武器制作台帳.*現行モデル/);

    const categorySelect = collect(panel, child => child.tag === 'select')[0];
    assert.equal(categorySelect.children.length, 11);
    categorySelect.value = '1';
    categorySelect.fire('change');
    assert.equal(collect(panel, child => child.dataset.weapon).length, 4);
    const searchInput = collect(panel, child => child.tag === 'input')[0];
    searchInput.value = 'Ｖｅｃｔｏｒ';
    searchInput.fire('input');
    const results = collect(panel, child => child.dataset.weapon);
    assert.equal(results.length, 1);
    assert.equal(results[0].dataset.weapon, 'vector');
    results[0].fire('click');
    assert.equal(results[0].getAttribute('aria-pressed'), 'true');
    assert.match(panel.textContent, /現行ゲームモデルの静止画（比較用）/);
    assert.match(panel.textContent, /斜め下へ落ちるフロント.*組込済・実画面未確認/);
    const srcs = collect(panel, child => child.tag === 'img').map(img => img.src);
    assert.ok(srcs.some(src => src?.includes('vector.webp')));
    assert.ok(srcs.some(src => src?.includes('mantis-arch-game.webp')));
    assert.ok(srcs.some(src => src?.includes('field-v75-vector-game.webp')));
    searchInput.value = 'no match';
    searchInput.fire('input');
    assert.match(panel.textContent, /条件に合う武器はありません/);

    dom['tab-weapons'].fire('keydown', { key: 'ArrowRight', preventDefault() {} });
    assert.equal(panel.hidden, true);
    assert.ok(dom['tab-debug'].focused);
    assert.equal(frames.length, 1);
    assert.equal(frames.at(0).messages.at(-2).enabled, true);
    assert.equal(frames.at(0).messages.at(-1).active, true);
    dom['tab-game'].fire('click');
    assert.equal(panel.hidden, true);
    assert.equal(frames.length, 1);
    assert.equal(frames.at(0).messages.at(-2).enabled, false);
    assert.equal(dom['panel-game'].getAttribute('aria-labelledby'), 'tab-game');

    for (const route of ['#weapons', '#debug-weapons']) {
      const existingFrames = frames.length;
      globalThis.location.hash = route;
      await import(modulePath('shell') + '?route=' + encodeURIComponent(route));
      assert.equal(dom['tab-weapons'].getAttribute('aria-selected'), 'true');
      assert.equal(dom['panel-weapons'].hidden, false);
      assert.equal(frames.length, existingFrames, 'The direct ledger route should not boot the game.');
    }
  } finally {
    for (const [key, descriptor] of saved) {
      if (descriptor) Object.defineProperty(globalThis, key, descriptor);
      else Reflect.deleteProperty(globalThis, key);
    }
  }
});

test('P90 and MP5 have distinct solid artwork and actual GLBs, with no live QA claim',()=>{
  const rows=['p90','mp5'].map(data.getHistoricalWeaponProductionSteps);
  assert.notEqual(rows[0][2].glb.src,rows[1][2].glb.src);
  assert.notEqual(rows[0][0].image.src,rows[1][0].image.src);
  for(const [concept,high,game,live] of rows){
    assert.match(concept.note,/ゲーム用に外観を簡略化/);
    assert.equal(high.glb.packed,true);
    assert.ok(game.measuredTriangles<=12000);
    assert.ok(high.measuredTriangles>=2.5*game.measuredTriangles);
    assert.match(live.statusLabel,/実画面未確認/);
  }
});

test('M1911 and AK inventory entries use different dedicated exterior visual assets', () => {
  const a = data.getHistoricalWeaponProductionSteps('m1911'), b = data.getHistoricalWeaponProductionSteps('ak');
  for (const [concept, high, game, live] of [a,b]) {
    assert.match(concept.note, /ゲーム用に外観を簡略化/);
    assert.ok(game.measuredTriangles > 300 && game.measuredTriangles <= 12000);
    assert.ok(high.measuredTriangles >= game.measuredTriangles * 2.5);
    assert.match(live.statusLabel, /実画面未確認/);
  }
  for (const i of [0,1,2]) assert.notEqual(a[i].image.src, b[i].image.src);
});

test('M4 and M24 have their own lightweight and high-detail exterior assets', () => {
  const rows = ['m4', 'm24'].map(data.getHistoricalWeaponProductionSteps);
  for (const [concept, high, game, live] of rows) {
    assert.match(concept.note, /ゲーム用に外観を簡略化/);
    assert.ok(high.measuredTriangles >= 2.5 * game.measuredTriangles);
    assert.ok(game.measuredTriangles > 300 && game.measuredTriangles <= 12000);
    assert.match(live.statusLabel, /実画面未確認/);
  }
  assert.deepEqual(rows.map(r=>r[2].measuredTriangles),[3596,6188]);
  for(const i of [0,1,2]) assert.notEqual(rows[0][i].image.src,rows[1][i].image.src);
  assert.equal(data.countWiredWeaponProduction(),32);
});

test('the V74 historical six visuals remain independently described', () => {
  assert.equal(data.countWiredWeaponProduction(),32);
  assert.equal(data.countIntegratedWeaponProduction(),0); // live gaming confirmation stays independent
  const ids=['glock17','revolver','vector','m870','m1014','l96'];
  const seen=new Set();
  for (const id of ids) {
    const [concept,high,game,live]=data.getHistoricalWeaponProductionSteps(id);
    assert.match(concept.note,/ゲーム独自の外観/);
    assert.ok(high.measuredTriangles>2.5*game.measuredTriangles);
    assert.ok(game.measuredTriangles>300&&game.measuredTriangles<=12000);
    assert.ok(high.glb.packed&&!game.glb.packed);
    assert.match(live.statusLabel,/実画面未確認/);
    for(const stage of [concept,high,game]) seen.add(stage.image.src);
  }
  assert.equal(seen.size,18);
});

test('V75 changes exactly twelve game asset slots and retains their old versions as comparisons', async()=>{
  const expected=['glock17','revolver','m1911','mp5','p90','vector','m4','ak','m870','m1014','m24','l96'];
  const shapes=new Set();
  const root=process.env.CH_WEAPON_ASSETS;
  for(const row of data.weaponProductionEntries){
    const id=row.id, previous=data.getHistoricalWeaponProductionSteps(id), current=data.getWeaponProductionSteps(id);
    if(!expected.includes(id)){
      assert.deepEqual(current,previous);
      continue;
    }
    const [concept,old,game,inGame]=current;
    assert.equal(concept.label,'今回の外装');
    assert.equal(old.label,'旧ゲーム用モデル');
    assert.deepEqual(old.glb,previous[2].glb);
    assert.equal(game.glb.filename,'field-v75-'+id+'-game.glb');
    assert.match(game.image.caption,/新しいゲーム用GLB/);
    assert.equal(inGame.statusLabel,'組込済・実画面未確認');
    assert.ok(game.measuredTriangles>300&&game.measuredTriangles<=12000);
    if(root){
      const bytes=await readFile(join(root,game.glb.filename));
      const len=bytes.readUInt32LE(12), doc=JSON.parse(bytes.toString('utf8',20,20+len));
      assert.equal(doc.meshes.flatMap(m=>m.primitives).reduce((n,p)=>n+doc.accessors[p.indices].count/3,0),game.measuredTriangles);
      assert.equal(doc.animations,undefined);
      assert.ok(doc.images.every(x=>!x.uri&&Number.isInteger(x.bufferView)));
      const coords=doc.meshes.flatMap(m=>m.primitives).map(p=>{
        const a=doc.accessors[p.attributes.POSITION], v=doc.bufferViews[a.bufferView];
        return bytes.subarray(28+len+(v.byteOffset??0)+(a.byteOffset??0),28+len+(v.byteOffset??0)+(a.byteOffset??0)+a.count*12);
      });
      shapes.add(createHash('sha256').update(Buffer.concat(coords)).digest('hex'));
    }
  }
  if(root) assert.equal(shapes.size,12,'Each new exterior must have distinct geometry, not only colors.');
});
