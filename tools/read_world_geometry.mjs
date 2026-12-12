// Read only the trusted project's pure static world geometry, not the game or any save.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {compileFunction,createContext} from "node:vm";
import ts from "typescript";
import {buildPioneerTown,installPioneerGeometry,pioneerGrade,withinPioneerStreets} from "../src/world/pioneer-town.js";

import * as valley from "../src/world/grassland-valley.ts";

export const source=readFileSync(new URL("../src/legacy/runtime.js",import.meta.url),"utf8");
const ast=ts.createSourceFile("runtime.js",source,ts.ScriptTarget.Latest,true,ts.ScriptKind.JS);
// Only the named static world declarations and the two geometry initialization
// loops. No gameplay, user state, page scripts, storage, or network are loaded.
const variables=new Set("TAU clamp lerp smooth put CELL W H CHUNK HOME TOWN Z bossZ inTown WORLD_DESIGN CHANNELS POOLS PATHS ROAD_BINS GEO".split(" "));
const types=new Set("hash noise MeshData boxGeo cylGeo roofGeo rockGeo quadGeo roundedGeo rgb matrix inst norm cross limb zoneAt regionDistance channelX channelMask rawTerrain roadBin pathHeight pathInfo poolAt channelAt heightAt waterAt surfaceAt generateChunk paintValleyWater".split(" "));
const geo=new Set("oval armor spike branch glow lake crystal column wood slat soil conifer bush egg bone rubble ice energy blades".split(" "));
const seen=new Set();
const program=[];
let initializer=0;
for(const node of ast.statements){
  const text=node.getText(ast);
  if(ts.isVariableStatement(node)){
    for(const v of node.declarationList.declarations){
      const name=v.name.getText(ast);
      if(variables.has(name)){assert(!seen.has(name),name);assert(v.initializer,name);seen.add(name);program.push("const "+v.getText(ast)+";");}
    }
  } else if((ts.isFunctionDeclaration(node)||ts.isClassDeclaration(node))&&types.has(node.name?.text)){
    assert(!seen.has(node.name.text),node.name.text);seen.add(node.name.text);program.push(text);
  } else if(ts.isForOfStatement(node)&&/^for\s*\(let (zr of Z|p of POOLS)\)/.test(text)){
    program.push(text);initializer++;
  } else if(ts.isExpressionStatement(node)&&text==="installPioneerGeometry(GEO,MeshData,cylGeo);"){
    program.push(text);
  } else if(ts.isExpressionStatement(node)&&geo.has(text.match(/^GEO\.(\w+)\s*=/)?.[1])){
    program.push(text);
  }
}
for(const k of [...variables,...types])assert(seen.has(k),"Missing world symbol: "+k);
assert.equal(initializer,2,"World generation loops changed");
const context=createContext({}, {codeGeneration:{strings:false,wasm:false}});
// Explicit imports keep millions of Math/array calls in the terrain kernel
// off the context's global proxy during offline rasterization.
export const world=compileFunction(program.join("\n")+"\n;return {CELL,W,H,CHUNK,Z,HOME,bossZ,WORLD_DESIGN,CHANNELS,POOLS,GEO,heightAt,surfaceAt,hash,generateChunk,pathInfo,waterAt,paintValleyWater,MeshData,PATHS};",
  ["Math","Array","Float32Array","Infinity","buildPioneerTown","installPioneerGeometry","pioneerGrade","withinPioneerStreets",...Object.keys(valley)],
 {parsingContext:context})(Math,Array,Float32Array,Infinity,buildPioneerTown,installPioneerGeometry,pioneerGrade,withinPioneerStreets,...Object.values(valley));
