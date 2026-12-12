import { WEAPON_CATEGORIES } from '../src/game/weapon-categories.ts';
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildWeaponCatalog } from '../src/game/weapon-workshop.ts';
import { describeForgeMaterialSource, emptyForgeSelection, navigateForge, renderWeaponWorkshop } from '../src/game/weapon-workshop-view.ts';

const categories=WEAPON_CATEGORIES;
const weapons=buildWeaponCatalog(categories);
const regions=[
 {i:0,name:'草原',names:['草原甲虫','緑野蟻','巨角甲虫']},
 {i:1,name:'森林',names:['森蜘蛛','毒羽蟲','深森の大蜘蛛']},
 {i:2,name:'廃墟住宅街',names:['廃街蟻','鎧蜥蜴','廃墟の鎧獣']},
 {i:5,name:'雪山',names:['雪原獣','氷翼竜','氷河の巨竜']},
];
const inputs={categories,weapons,selection:emptyForgeSelection(),level:25,atBase:true,owned:{'standard-0':1},equipped:'standard-0',
 materials:{shell:20,bone:20,fang:20,z0:20},recipe:w=>w.cost,materialName:key=>key,reloadTime:w=>w.reload,
 materialSource:key=>describeForgeMaterialSource(key,regions),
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
test('new hunters can open the first-craft recommendation without crafting or bypassing its level gate',()=>{
 const empty=renderWeaponWorkshop(inputs);
 assert.match(empty,/初めて作るなら 開拓者SMG/);
 assert.match(empty,/製造はLv\.2から/);
 assert.match(empty,/data-action="forge-starter"/);
 assert.doesNotMatch(renderWeaponWorkshop({...inputs,owned:{...inputs.owned,'standard-1':1}}),/data-action="forge-starter"/);
 assert.doesNotMatch(renderWeaponWorkshop({...inputs,weapons:weapons.filter(w=>w.id!=='standard-1')}),/data-action="forge-starter"/);
 const selection=go(inputs.selection,'forge-starter');
 assert.deepEqual(selection,{category:1,weapon:'standard-1'});
 const recommended=weapons.find(w=>w.id==='standard-1');
 assert.deepEqual(recommended.cost,{shell:3,fang:2,z0:2});
 const locked=renderWeaponWorkshop({...inputs,selection,level:1});
 assert.match(locked,/ハンターLv\.2以上が必要です/);
 assert.match(locked,/data-action="forge-weapon:standard-1" disabled/);
});
test('each ingredient displays its actual deficit, possessed amount, and source; extra stock never displays negative shortages',()=>{
 const html=renderWeaponWorkshop({...inputs,selection:{category:1,weapon:'standard-1'},materials:{shell:1,fang:90}});
 const rows=Array.from(html.matchAll(/<li class="([^"]*)">([\s\S]+?)<\/li>/g),m=>[m[1],m[2]]);
 assert.deepEqual(rows.map(([classes,row])=>[classes,row.match(/forge-material-state">([^<]+)/)?.[1]]),
   [['forge-short','不足 2個'],['','充足'],['forge-short','不足 2個']]);
 assert.match(rows[0][1],/必要 3個 ／ 所持 1個/);
 assert.match(rows[1][1],/必要 2個 ／ 所持 90個/);
 assert.match(rows[2][1],/必要 2個 ／ 所持 0個/);
 assert.ok(rows.every(([,row])=>row.includes('入手先：')&&row.includes('草原甲虫・緑野蟻')));
 assert.match(html,/data-action="forge-weapon:standard-1" disabled/);
});
test('material hints distinguish guaranteed drops, regional quests, and boss-only part breaks',()=>{
 const hint=id=>describeForgeMaterialSource(id,regions);
 assert.match(hint('shell'),/各地の敵を討伐/);
 assert.match(hint('fang'),/草原甲虫・緑野蟻を討伐（確率）／巨獣を討伐/);
 assert.match(hint('bone'),/森林以降の敵.*草原の通常敵からはときどき/);
 assert.match(hint('wing'),/毒羽蟲.*氷翼竜.*巨獣の翼を破壊/);
 assert.equal(hint('heart'),'各地の巨獣を討伐');
 assert.equal(hint('core'),'各地の巨獣を討伐');
 assert.match(hint('plate'),/巨獣を討伐.*甲殻・胴体を破壊/);
 assert.equal(hint('limb'),'巨獣の脚を破壊');
 assert.equal(hint('tail'),'尾のある巨獣の尾を破壊');
 assert.equal(hint('horn'),'巨獣の頭部を破壊');
 assert.equal(hint('z1'),'森林の敵を討伐／町で森林の討伐依頼を報告');
 assert.equal(hint('z99'),undefined);
 assert.equal(hint('unlisted'),undefined);
});
