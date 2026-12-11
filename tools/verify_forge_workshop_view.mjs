import { WEAPON_CATEGORIES } from '../src/game/weapon-categories.ts';
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildWeaponCatalog } from '../src/game/weapon-workshop.ts';
import { emptyForgeSelection, navigateForge, renderWeaponWorkshop } from '../src/game/weapon-workshop-view.ts';

const categories=WEAPON_CATEGORIES;
const weapons=buildWeaponCatalog(categories);
const inputs={categories,weapons,selection:emptyForgeSelection(),level:25,atBase:true,owned:{'standard-0':1},equipped:'standard-0',
 materials:{shell:20,bone:20,fang:20,z0:20},recipe:w=>w.cost,materialName:key=>key,reloadTime:w=>w.reload,
 art:Object.fromEntries(weapons.map(w=>[w.id,'./test/'+w.id+'.webp']))};
const go=(selection,action,key='')=>navigateForge(selection,action,key,categories,weapons);
test('starts with ten vertically listed categories and no selected weapon or craft button',()=>{
 const html=renderWeaponWorkshop(inputs);
 assert.equal((html.match(/data-action="forge-category:/g)||[]).length,10);
 assert.doesNotMatch(html,/data-action="forge-weapon|forge-detail-head/);
 assert.match(html,/カテゴリを選んでください/);
});
test('choosing a category replaces the list; right side opens only on validated selection',()=>{
 const current=go(inputs.selection,'forge-category','0');
 assert.equal(current.weapon,null);
 const html=renderWeaponWorkshop({...inputs,selection:current});
 assert.match(html,/カテゴリに戻る/);
 assert.equal((html.match(/data-action="forge-select:/g)||[]).length,4);
 assert.doesNotMatch(html,/data-action="forge-category|data-action="forge-weapon|MP5/);
 assert.equal(go(current,'forge-select','mp5'),current);
 const sel=go(current,'forge-select','glock17');
 assert.deepEqual(sel,{category:0,weapon:'glock17'});
 assert.deepEqual(go(sel,'forge-back'),inputs.selection);
});
test('selected item shows art, current stats, accurate existing recipe, and locked reasons',()=>{
 const selection={category:0,weapon:'glock17'};
 const html=renderWeaponWorkshop({...inputs,selection});
 for(const label of ['グロック17','ゲーム内性能','射撃間隔','装填時間','必要金額：なし（素材のみ）','必要 3個 ／ 所持 20個'])assert.ok(html.includes(label),label);
 assert.match(html,/forge-illustration.*glock17.webp/);
 assert.match(html,/data-action="forge-weapon:glock17" >製造/);
 const outside=renderWeaponWorkshop({...inputs,selection,atBase:false});
 assert.match(outside,/data-action="forge-weapon:glock17" disabled>製造/);
 assert.match(outside,/製造・強化は拠点/);
 const poor=renderWeaponWorkshop({...inputs,selection,materials:{}});
 assert.match(poor,/素材が足りません/);
});
