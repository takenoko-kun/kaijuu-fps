import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {inflateSync} from "node:zlib";

const root=process.argv[2]??"dist-workspace/maps";
const atlas=JSON.parse(readFileSync(join(root,"design.json"),"utf8"));
const source=readFileSync(new URL("../src/legacy/runtime.js",import.meta.url));
const plan=readFileSync(new URL("../src/world/pioneer-town.js",import.meta.url));
assert.equal(atlas.sourceHash,createHash("sha256").update(source).update(plan).update(readFileSync(new URL("../src/world/grassland-valley.ts",import.meta.url))).digest("hex"));
assert.equal(atlas.schema,1);
assert.equal(atlas.regions.length,10);
assert.equal(atlas.width,atlas.cell*5);
assert.equal(atlas.height,atlas.cell*2);
const pngs=new Set();
function verifyPNG(name,w,h){
  const img=readFileSync(join(root,name));
  assert.equal(img.subarray(0,8).toString("hex"),"89504e470d0a1a0a",name);
  assert.equal(img.readUInt32BE(16),w,name);
  assert.equal(img.readUInt32BE(20),h,name);
  const chunks=[];
  for(let i=8;i<img.length;){
    const len=img.readUInt32BE(i);if(img.toString("ascii",i+4,i+8)==="IDAT")chunks.push(img.subarray(i+8,i+8+len));
    i+=12+len;
  }
  const pixels=inflateSync(Buffer.concat(chunks));
  assert.equal(pixels.length,h*(w*3+1),name);
  const hash=createHash("sha256").update(pixels).digest("hex");
  assert(!pngs.has(hash),name+" duplicates another view");pngs.add(hash);
}
for(const [i,r] of atlas.regions.entries()){
  assert.equal(r.id,i);
  assert.equal(r.x,(i<5?i:9-i)*atlas.cell);
  assert.equal(r.z,(i<5?0:1)*atlas.cell);
  assert.equal(r.file,String(i+1).padStart(2,"0")+".png");
  assert(r.maxHeight>r.minHeight&&r.objects>400,r.name);
  assert(r.points.some(p=>p.type==="camp")&&r.points.some(p=>p.type==="boss"),r.name);
  assert(r.points.every(p=>p.x>=r.x&&p.x<r.x+atlas.cell&&p.z>=r.z&&p.z<r.z+atlas.cell),r.name);
  verifyPNG(r.file,atlas.pixels,atlas.pixels);
}
assert(atlas.regions[0].points.some(p=>p.label==="開拓者の町"));
assert.equal(atlas.regions.flatMap(r=>r.points.filter(p=>p.kind==="founders-horn")).length,1);
assert(atlas.regions[0].points.some(p=>p.kind==="founders-horn"&&p.label==="巨角の碑"&&p.type==="landmark"));
assert.equal(atlas.regions[9].points.find(p=>p.type==="boss")?.label,"世界を喰らう者");
assert(atlas.regions[3].buildings>65);
verifyPNG("world.png",1090,436);
console.log("Verified the 10 terrain views, world mosaic, bounds, legends, and source checksum.");
