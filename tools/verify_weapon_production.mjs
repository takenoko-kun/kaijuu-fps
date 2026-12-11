import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { after, test } from 'node:test';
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

test('Ember-Heart is a real preview candidate, not an integrated gameplay model', () => {
  const [concept, source, game, integrated] = data.getWeaponProductionSteps('bio-flare');
  assert.match(concept.image.src, /ember-heart-concept\.webp$/);
  assert.equal(source.measuredTriangles, 181484);
  assert.equal(game.measuredTriangles, 9692);
  assert.match(source.glb.filename, /-high\.glb$/);
  assert.match(game.glb.filename, /-game\.glb$/);
  assert.ok(source.measuredTriangles / game.measuredTriangles > 18);
  assert.equal(integrated.status, 'pending');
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
    searchInput.value = 'Ｐ９０';
    searchInput.fire('input');
    const results = collect(panel, child => child.dataset.weapon);
    assert.equal(results.length, 1);
    assert.equal(results[0].dataset.weapon, 'p90');
    results[0].fire('click');
    assert.equal(results[0].getAttribute('aria-pressed'), 'true');
    assert.match(panel.textContent, /現行ゲームモデルの静止画（比較用）/);
    assert.match(panel.textContent, /デザイン画未作成.*ゲーム用モデル未制作.*ゲームに反映未反映/);
    assert.ok(collect(panel, child => child.tag === 'img').every(img => img.src.includes('p90.webp')));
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
