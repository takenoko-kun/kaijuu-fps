import { WEAPON_CATEGORIES } from '../src/game/weapon-categories.ts';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync} from 'node:fs';
import {buildWeaponCatalog,migrateArsenal,parseSlot,nextQuickSlot,hotkeySlot,baseWeaponId,SLOT_COUNT} from '../src/game/weapon-workshop.ts';
const runtime=readFileSync(new URL('../src/legacy/runtime.js',import.meta.url),'utf8');
const base=WEAPON_CATEGORIES;
const catalog=buildWeaponCatalog(base);
test('all ten categories stay visible and get balanced alternatives with material recipes',()=>{
  assert.equal(catalog.length,32);
  assert.equal(new Set(catalog.map(w=>w.id)).size,32);
  for(const c of base){
    const variants=catalog.filter(w=>w.i===c.i);
    assert.ok(variants.length>=3);
    assert.deepEqual(variants[0].cost,c.cost);
    assert.equal(variants[0].rate,c.rate);
    for(const w of variants.slice(1)){
      assert.ok(Object.keys(w.cost).length>0);
      assert.notEqual(w.rate,c.rate);
      assert.ok(w.damage>0&&w.mag>0&&w.reload>0);
    }
  }
});
test('legacy ownership, upgrade, equipped weapon and default numeric keys migrate',()=>{
  const weapons=[2,0,6,0,0,0,0,0,0,7];
  const old=migrateArsenal({weapon:2,weapons,vehicles:[true,false,false,false]},catalog);
  assert.equal(old.weaponId,baseWeaponId(2));
  assert.equal(old.ownedWeapons['standard-2'],6);
  assert.equal(old.ownedWeapons['standard-9'],7);
  assert.equal(old.quickSlots.length,SLOT_COUNT);
  assert.equal(old.quickSlots[1],null);
  assert.equal(old.quickSlots[2],'weapon/standard-2');
  assert.equal(old.quickSlots[9],'weapon/standard-9');
  assert.deepEqual(migrateArsenal(old,catalog),old);
});
test('typed slots validate ownership, accept consumables and preserve chosen empty slots',()=>{
  const current={weaponId:'p90',ownedWeapons:{p90:2},vehicles:[false,true,false,false],
    quickSlots:['weapon/p90','item/med','vehicle/1','attacker/pick','weapon/unknown','vehicle/0'],quickActive:2};
  const result=migrateArsenal(current,catalog);
  assert.deepEqual(result.quickSlots.slice(0,6),['weapon/p90','item/med','vehicle/1',null,null,null]);
  assert.equal(result.weapon,1);assert.equal(result.quickActive,2);
  assert.equal(parseSlot('weapon/__proto__',result.ownedWeapons,current.vehicles),null);
  assert.equal(parseSlot('item/med/extra',result.ownedWeapons,current.vehicles),null);
  assert.equal(migrateArsenal({...current,quickSlots:Array(10).fill(null)},catalog).quickSlots.filter(Boolean).length,0);
});
test('mouse cycling skips empty positions in either direction and 0 selects slot 10',()=>{
  const slots=[null,'weapon/standard-0',null,'item/med',null,null,null,null,null,'vehicle/0'];
  assert.equal(nextQuickSlot(slots,1,1),3);
  assert.equal(nextQuickSlot(slots,1,-1),9);
  assert.equal(nextQuickSlot(slots,9,1),1);
  assert.equal(hotkeySlot('Digit1'),0);
  assert.equal(hotkeySlot('Digit0'),9);
  assert.equal(hotkeySlot('Numpad0'),9);
  assert.equal(hotkeySlot('Escape'),-1);
});
test('input routes share activation and only the explicit commands can consume an item or mount',()=>{
  assert.match(runtime,/if\(kind==='weapon'\).*selectWeapon\(id\)/);
  assert.match(runtime,/else if\(use&&kind==='item'\)useTownItem\(id\)/);
  assert.match(runtime,/else if\(use&&kind==='vehicle'\)/);
  assert.match(runtime,/activateQuick\(nextQuickSlot\(.*\),false\)/);
  assert.match(runtime,/selectQuick\(hotkeySlot\(e.code\)\)/);
  assert.match(runtime,/activateQuick\(i,alreadySelected\)/);
  assert.match(runtime,/activateQuick\(S.quickActive,true\)/);
  assert.match(runtime,/storedAmmo.set\(S.weaponId,ammo\)/);
  assert.match(runtime,/useTownItem/);
});
