// Pioneer Town visual kit. Metres, Y up. Geometry and layout are pure so the
// overhead atlas can show the same town without starting the game or a save.
const P=Math.PI, Q=P/2;
const clamp=(v)=>Math.max(0,Math.min(1,v));
const smooth=v=>{v=clamp(v);return v*v*(3-2*v);};
const palette={
  stone:0xaaa397, stoneShade:0x7c796b, lime:0xc1b9a4, wood:0x76604a,
  beams:0x514738, teal:0x55776b, tin:0x777d72, rust:0x895643, bronze:0x9c7951,
  patch:0xb7aa8f, dark:0x353633, glass:0x596c6c, cream:0xcab98f, light:0xffc382,
  pavers:0x9c9581, curb:0xc0b9a2, grass:0x788b53, leaves:0x748e4b,
};
const tones=[0x7e6652,0xa18b75,0xb5a386,0x817765,0x9c8b72,0x7f705e];
const roofs=[0x676e64,0x8b6451,0x587668,0x726e61,0x8b8772,0x57685e];
const tone=(c,g)=>[16,8,0].reduce((p,n)=>p|(Math.min(255,Math.round(((c>>n)&255)*g))<<n),0);

export const withinPioneerStreets=(x,z,home)=>Math.abs(x-home.x)<104&&Math.abs(z-home.z)<87;

export function pioneerGrade(x,z,oldY,home){
  const dx=Math.abs(x-home.x),dz=Math.abs(z-home.z);
  if(dx>=141||dz>=126)return oldY;
  const weight=(1-smooth((dx-111)/30))*(1-smooth((dz-98)/28));
  // A locally graded town, not a new larger plateau for the entire grassland.
  const target=2.25+Math.min(.14,dz*.0015);
  return oldY+(target-oldY)*weight;
}

// All centers are town-relative and front doors face the local +Z side.
// The inn/clinic and the vehicle yard read as different structures at a glance.
export const pioneerBuildings=[
 // [id, kind, x, z, width, depth, wall height, street front yaw, palette]
 ['repair','garage',-49,-43,27,19,8.2,Q,2],
 ['forge','forge',-42,30,23,15,8.0,Q,0],
 ['clinic','clinic',38,-37,23,16,8.9,-Q,2],
 ['market','market',38,38,24,14,5.9,-Q,2],
 ['radio','office',-30,-73,12,11,8.7,0,4],
 ['outfit','store',27,-71,13,10,6.0,0,2],
 ['grain','shed',-82,-64,13,9,4.2,0,3],
 ['storewest','store',-57,-11,14,12,5.4,Q,4],
 ['westworker','house',-89,-36,12,9,5.7,Q,5],
 ['westhouse','house',-94,-12,12,10,5.4,Q,1],
 ['weststore','shed',-94,14,13,9,4.5,Q,5],
 ['weststock','shed',-87,40,13,9,4.8,Q,0],
 ['woodshop','shed',-70,68,12,10,4.5,P,2],
 ['rent','house',-34,69,15,11,6.2,P,2],
 ['tailor','store',27,71,14,10,5.7,P,1],
 ['worker','house',57,71,14,10,6.7,P,3],
 ['eastrow','house',84,63,13,12,6.7,-Q,2],
 ['eastwork','shed',90,38,13,10,4.2,-Q,0],
 ['eastyard','shed',93,13,13,10,4.6,-Q,4],
 ['eastinn','house',84,-11,14,10,6.6,-Q,4],
 ['eastpantry','store',87,-37,14,11,5.6,-Q,3],
 ['northhome','house',60,-71,13,9,6.1,0,5],
 ['eastcabin','house',87,-66,12,9,5.3,0,1],
];
// A streamed GLB can replace these fallback primitives once it is ready.
export const pioneerBespokeBuildings=['repair','clinic','forge','market','radio','outfit'];
export const townFallbackShape=key=>key.startsWith('town-fallback:')?key.split(':')[2]:key;
export const pioneerResidents=[
 [-26,-6,'mechanic'],[-12,16,'elder'],[22,-10,'medic'],
 [34,22,'farmer'],[-32,28,'artisan'],[7,-27,'traveller'],
];

export function installPioneerGeometry(GEO,MeshData,cylGeo) {
  const quad=(m,a,b,c,d,t,col=[1,1,1])=>m.quad(a,b,c,d,t,col);
  const prism=(profile,top,wall)=>{
    // Profile is Z/Y; extruded along X. Closed underside and two end faces.
    const g=new MeshData(),at=(i,s)=>[s,profile[i][1],profile[i][0]];
    for(let i=0;i<profile.length;i++){
      const j=(i+1)%profile.length;
      quad(g,at(i,-.5),at(j,-.5),at(j,.5),at(i,.5),i<profile.length-2?top:wall);
    }
    for(let i=1;i<profile.length-1;i++){
      g.tri(at(0,-.5),at(i,-.5),at(i+1,-.5),wall,[[0,0],[1,0],[.5,1]]);
      g.tri(at(0,.5),at(i+1,.5),at(i,.5),wall,[[0,0],[.5,1],[1,0]]);
    }
    return g.finish();
  };
  // Hipped roof: facets and ridges are geometry, not painted boxes.
  const h=new MeshData(),e=[[-.5,-.5,-.5],[.5,-.5,-.5],[.5,-.5,.5],[-.5,-.5,.5]];
  const l=[-.26,.5,0],r=[.26,.5,0];
  quad(h,e[0],l,r,e[1],12);quad(h,e[3],e[2],r,l,12,[.89,.89,.89]);
  h.tri(e[1],r,e[2],12,[[0,0],[.5,1],[1,0]]);
  h.tri(e[0],e[3],l,12,[[0,0],[1,0],[.5,1]]);
  quad(h,e[0],e[1],e[2],e[3],3);GEO.townHip=h.finish();
  GEO.townTin=prism([[-.5,-.5],[0,.5],[.5,-.5],[.5,-.62],[-.5,-.62]],12,3);
  GEO.townSaw=prism([[-.5,-.49],[-.25,-.35],[.24,.49],[.42,.50],[.50,-.47],[.50,-.61],[-.5,-.61]],12,3);
  GEO.townLean=prism([[-.5,.46],[.5,-.36],[.5,-.51],[-.5,.31]],12,3);
  GEO.townForgeWall=prism([[-.5,.5],[.5,-.5],[-.5,-.5]],3,3);
  const cloth=new MeshData();
  const pt=(i,j)=>{const u=i/12,v=j/6;return [u-.5,.38-v*.65-.12*Math.sin(v*P)+.06*Math.cos(u*3*P)*Math.sin(v*P),v-.5];};
  for(let i=0;i<12;i++)for(let j=0;j<6;j++){
    const fac=i>=10||i<=1?.84:1;
    quad(cloth,pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j),15,[fac,fac,fac]);
    quad(cloth,pt(i+1,j),pt(i+1,j+1),pt(i,j+1),pt(i,j),15,[fac*.76,fac*.76,fac*.76]);
  }
  for(let i=0;i<12;i++){
    const a=pt(i,6),b=pt(i+1,6),m=[(a[0]+b[0])*.5,(a[1]+b[1])*.5-.145,.5];
    cloth.tri(a,m,b,15,[[0,1],[.5,0],[1,1]],[.84,.84,.84]);
    cloth.tri(b,m,a,15,[[1,1],[.5,0],[0,1]],[.69,.69,.69]);
  }
  GEO.townCanvas=cloth.finish();
  // Rounded market canopy visible before its streamed textured replacement.
  const marketArch=new MeshData();
  for(let j=0;j<10;j++){
    const a=j*P/10,b=(j+1)*P/10;
    const v=(q,z)=>[-.5*Math.cos(q),.5*Math.sin(q)-.25,z];
    quad(marketArch,v(a,.5),v(b,.5),v(b,-.5),v(a,-.5),15);
    quad(marketArch,v(a,-.5),v(b,-.5),v(b,.5),v(a,.5),15,[.76,.76,.76]);
  }
  GEO.townMarketArch=marketArch.finish();
  // Tilted shallow bowl; low-cost stand-in for the GLB's curved relay dish.
  const dish=new MeshData(),normal=[0.73794,0.55844,0.37894],side=[-0.45680,0.00000,0.88957],
    up=[-0.49677,0.82955,-0.25510];
  const dp=(r,a)=>normal.map((n,i)=>.16*r*r*n+r*(side[i]*Math.cos(a)+up[i]*Math.sin(a)));
  for(let i=0;i<12;i++){
    const a=i*P/6,b=(i+1)*P/6,A=dp(.55,a),B=dp(.55,b),C=dp(1,b),D=dp(1,a);
    for(const q of [1,-1]){
      const shade=q===1?[1,1,1]:[.80,.80,.80];
      const order=q===1?[A,B,C,D]:[D,C,B,A];
      quad(dish,...order,4,shade);
      dish.tri([0,0,0],...(q===1?[A,B]:[B,A]),4,[[.5,0],[0,1],[1,1]],shade);
    }
  }
  GEO.townRadioDish=dish.finish();
  const arch=new MeshData(); // properly open semicircular opening between piers
  for(let i=0;i<12;i++){
    const s=i*P/12,t=(i+1)*P/12;
    const v=(a,r,z)=>[Math.cos(a)*r,Math.sin(a)*r-.28,z];
    for(const d of [-.5,.5])quad(arch,v(s,.35,d),v(t,.35,d),v(t,.50,d),v(s,.50,d),2);
    quad(arch,v(s,.35,-.5),v(s,.35,.5),v(t,.35,.5),v(t,.35,-.5),2);
    quad(arch,v(s,.50,-.5),v(t,.50,-.5),v(t,.50,.5),v(s,.50,.5),2);
  }
  GEO.townArch=arch.finish();GEO.townTank=cylGeo(12,14,.5,.5);GEO.townCap=cylGeo(12,14,.07,.50);
}

// One owning chunk, as in the original settlement, avoids duplicate buildings.
export function buildPioneerTown({home,heightAt,add,seg,solidBox}){
  const ox=home.x,oz=home.z,y0=heightAt(ox,oz);
  const W=(x,z)=>heightAt(ox+x,oz+z);
  const put=(k,x,y,z,w,h,l,c,ry=0,rx=0,rz=0,near=false)=>add(k,ox+x,y,oz+z,w,h,l,c,ry,rx,rz,near);
  const box=(x,z,w,l,y,h,extra={})=>solidBox(ox+x,oz+z,w,l,y,h,{town:true,...extra});
  const beam=(k,a,b,w,c,near=false,d=w)=>seg(k,[a[0]+ox,a[1],a[2]+oz],[b[0]+ox,b[1],b[2]+oz],w,c,near,d);
  const flat=(k,x,z,w,l,h,c)=>put(k,x,W(x,z)+.165-(h+.20)/2,z,w,h+.20,l,c);
  const rand=i=>{let v=Math.sin(i*1087.371+.519)*9517.63;return v-Math.floor(v)};
  function lane(x,z,w,l,col,flag=0){
    // Short strips follow the small grade instead of floating above it.
    const n=Math.max(1,Math.ceil(Math.max(w,l)/9)),vert=l>=w;
    for(let j=0;j<n;j++){
      const xx=vert?x:x-w/2+(j+.5)*w/n, zz=vert?z-l/2+(j+.5)*l/n:z;
      const rw=vert?w:w/n,rl=vert?l/n:l;
      put(flag?'concrete':'road',xx,W(xx,zz)+.039+(flag?.022:0),zz,rw-.038,.070,rl-.038,
          tone(col,.94+rand(j+Math.abs(x)*17+Math.abs(z)*9)*.11));
    }
  }
  function approach(nodes,w){
    for(let k=1;k<nodes.length;k++){
      const [x0,z0]=nodes[k-1],[x1,z1]=nodes[k],dx=x1-x0,dz=z1-z0,n=Math.ceil(Math.hypot(dx,dz)/4);
      for(let i=0;i<n;i++){
        const a=(i+.5)/n,x=x0+a*dx,z=z0+a*dz,y=W(x,z);
        const angle=Math.atan2(dx,dz),grade=Math.atan2(W(x+dx*.5/n,z+dz*.5/n)-W(x-dx*.5/n,z-dz*.5/n),Math.hypot(dx,dz)/n);
        put('road',x,y+.075,z,w,.09,Math.hypot(dx,dz)/n+.19,0x8e8672,angle,-grade);
      }
    }
  }
  function yard(x,z,w,l,base){
    // Larger reclaimed slabs and dirt patches continue from doors to the lane.
    const X=Math.ceil(w/5.5),Z=Math.ceil(l/5.75);
    for(let j=0;j<Z;j++)for(let i=0;i<X;i++){
      const a=x-w/2+(i+.5)*w/X,b=z-l/2+(j+.5)*l/Z;
      const shade=rand(i+j*81+x*17+z*31),v=tone(base,.90+shade*.20);
      put(shade<.13?'soil':'concrete',a,W(a,b)+.034,b,w/X-(shade<.09?.20:.055),.058,l/Z-.057,v,0,0,0,shade<.13);
    }
  }
  function marketStall(x,z,w,yaw,col,seed){
    const y=W(x,z),h=2.76,l=2.88,sn=Math.sin(yaw),cs=Math.cos(yaw);
    const abs=(a,b)=>[x+cs*a+sn*b,z-sn*a+cs*b];
    put('townCanvas',x,y+h,z,w+.61,.68,l+.54,col,yaw);
    for(let a of [-w*.47,w*.47])for(let b of [-l*.44,l*.44]){
      const [p,q]=abs(a,b),y2=W(p,q);
      put('wood',p,(y+h-.18+y2)*.5,q,.125,y+h-.18-y2,.125,palette.beams,yaw);
      box(p,q,.15,.15,y2,2.58);
    }
    const [tx,tz]=abs(0,-l*.22);
    put('wood',tx,y+.88,tz,w-.37,.23,1.19,0x917653,yaw);
    box(tx,tz,Math.abs(cs)*(w-.37)+Math.abs(sn)*1.19,Math.abs(sn)*(w-.37)+Math.abs(cs)*1.19,y,.99);
    for(let i=0;i<4;i++){
      const [a,b]=abs((i-1.5)*w*.18,-l*.25);
      put(i%2?'wood':'metal',a,y+1.15,b,.39,.33,.43,[0x9a6f4a,0x7e9272,0xa59b72,0x906b51][(i+seed)%4],yaw,0,0,true);
    }
    const [x0,z0]=abs(-w*.48,-l*.31);crate(x0,z0,.50,seed%2===0);
  }
  function lamp(x,z,y=W(x,z)){
    put('metal',x,y+1.90,z,.15,3.8,.15,0x4c5652);
    put('metal',x,y+3.71,z+.48,.12,.12,1.16,0x4c5652,0,0,0,true);
    put('metal',x,y+3.59,z+.94,.43,.14,.32,0x4c5652);
    put('glow',x,y+3.47,z+.94,.26,.15,.24,0xe0ae66,0,0,0,true);
  }
  function planter(x,z,l=.95,seed=0){
    const y=W(x,z);
    put('concrete',x,y+.25,z,l,.5,1.05,0xa29b85);
    put('soil',x,y+.52,z,l*.88,.06,.82,0x6b5c48,0,0,0,true);
    for(let j=0;j<Math.ceil(l*1.1);j++){
      const q=x-l*.40+(j+.52)*l/Math.ceil(l*1.1);
      put('bush',q,y+.79,z+.15*Math.sin(j+seed),.66,.63,.69,j%2?0x839449:0x6e864b,j,0,0,true);
    }
    box(x,z,l,1.05,y,.5);
  }
  function tree(x,z,s=1,seed=0){
    const y=W(x,z);
    put('trunk',x,y+2.15*s,z,.42*s,4.3*s,.44*s,0x7b6650);
    for(let j=0;j<7;j++){
      const a=j*2.399+seed,r=j===0?0:(1.3+rand(seed+j))*s;
      const xf=x+Math.cos(a)*r,zf=z+Math.sin(a)*r,top=y+(4.4+rand(j+seed)*1.9)*s;
      if(j<5)beam('branch',[x,y+2.8*s,z],[xf,top-.42*s,zf],.125*s,palette.wood,true);
      put('bush',xf,top,zf,(3.05+rand(j+2*seed)*1.57)*s,(2.0+rand(j+44)*1.24)*s,3.6*s,
        tone(palette.leaves,.90+rand(j+seed)*.26),a,0,0,j>3);
    }
    box(x,z,.42*s,.44*s,y,3.6*s);
  }
  function crate(x,z,size=.65,stack=false){
    const y=W(x,z);
    put('wood',x,y+size*.41,z,size,size*.83,size,0x927553);
    if(stack)put('wood',x+.09,y+size*1.15,z-.05,size*.83,size*.66,size*.77,0xa7875e,.08,0,0,true);
    const tall=size*(stack?1.48:.83);
    for(let side of [-1,1])put('metal',x+side*size*.38,y+size*.42,z,size*.076,size*.84,size*1.025,0x7b7568,0,0,0,true);
    box(x,z,size,size,y,tall);
  }
  function barrel(x,z,c,seed=0){
    const y=W(x,z);
    put('townTank',x,y+.43,z,.59,.86,.59,c,seed);
    for(let d of [.17,.65])put('townTank',x,y+d,z,.61,.045,.61,tone(c,1.24),0,0,0,true);
    box(x,z,.49,.49,y,.86);
  }
  function fence(ax,az,bx,bz,stone=false){
    const n=Math.ceil(Math.hypot(bx-ax,bz-az)/(stone?3.2:3.6));
    const dx=(bx-ax)/n,dz=(bz-az)/n,L=Math.hypot(dx,dz),a=Math.atan2(dz,dx);
    for(let i=0;i<n;i++){
      const x=ax+(i+.5)*dx,z=az+(i+.5)*dz,y=W(x,z);
      if(stone){
        put('concrete',x,y+.47,z,L+.045,.94,.55,tone(palette.stoneShade,.94+.18*rand(i+ax)), -a);
        put('concrete',x,y+.987,z,L+.11,.10,.68,palette.stone,-a,0,0,true);
      }else{
        put('wood',x-dx*.5,y+.61,z-dz*.5,.18,1.22,.19,palette.wood);
        for(let f of [.35,.89])put('wood',x,y+f,z,L,.13,.17,tone(palette.wood,.92+rand(i+ax)*.22),-a);
      }
      box(x,z,Math.abs(dx)+.36,Math.abs(dz)+.36,y,stone?1.04:1.20);
    }
  }
  function awning(x,z,y,w,l,d,c,angle,post=true){
    const cs=Math.cos(angle),sn=Math.sin(angle),map=(u,v)=>[x+cs*u+sn*v,z-sn*u+cs*v];
    const [xx,zz]=map(0,l/2+d*.44);
    put('townCanvas',xx,y,zz,w,.93,d,c,angle);
    if(post)for(const s of [-1,1]){
      const [ax,az]=map(s*w*.47,l/2+d*.89),ground=W(ax,az),ht=y-.34-ground;
      if(ht>.5){
        put('wood',ax,ground+ht/2,az,.145,ht,.145,palette.beams,angle);
        box(ax,az,.15,.15,ground,ht);
      }
    }
  }
  function build([id,kind,x,z,w,l,h,angle,pal],seed){
    const y=W(x,z),cs=Math.cos(angle),sn=Math.sin(angle);
    const map=(u,v)=>[x+cs*u+sn*v,z-sn*u+cs*v];
    const part=(k,u,b,v,sx,sy,sz,c,ry=0,rx=0,rz=0,near=false)=>{
      const [a,d]=map(u,v);put(pioneerBespokeBuildings.includes(id)?'town-fallback:'+id+':'+k:k,a,y+b,d,sx,sy,sz,c,ry+angle,rx,rz,near);
    };
    const collide=(u,v,w,l,b,h)=>{
      const [a,d]=map(u,v);box(a,d,Math.abs(cs)*w+Math.abs(sn)*l,Math.abs(cs)*l+Math.abs(sn)*w,y+b,h,{structure:id});
    };
    const isClinic=kind==='clinic',isGarage=kind==='garage',isForge=kind==='forge',isMarket=kind==='market',isRadio=id==='radio',isOutfit=id==='outfit',
      timber=kind==='shed'||kind==='house'||kind==='store';
    const wall=tones[pal];
    const roof=roofs[pal];
    const plinth=timber?.53:.95;
    if(isGarage)part('concrete',0,.017,0,w+.25,.077,l+.46,0x828278);
    else if(!isClinic&&!isForge&&!isMarket&&!isRadio&&!isOutfit)part('concrete',0,plinth*.45-.03,0,w+.28,plinth+.16,l+.26,palette.stoneShade);
    if(isGarage){
      // Repair shop reference: left gabled hangar with a raised shutter, right
      // plaster office with lean-to. Collision data matches the model interior.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townTin',-4.35,8.96,0,19.0,4.10,18.32,0x935e4a,Q);
      part('building',-13.07,3.28,-.10,.38,6.45,18.3,0x537273);
      part('building',4.42,3.28,-.10,.40,6.45,18.3,0x537273);
      part('building',-4.20,3.55,-9.25,18.1,7.10,.41,0x537273);
      for(const u of [-12.71,3.96])part('building',u,3.50,8.85,1.43,6.83,.35,0x537273);
      part('metal',-4.2,5.69,9.02,15.07,1.45,.20,0x884538);
      part('concrete',8.76,2,.415,9.08,4,16.39,0xa8977a);
      part('townLean',8.69,4.93,.46,16.9,1.63,9.47,0x626c54,-Q);
      part('glass',8.12,2.43,8.85,4.97,1.72,.11,0x435a5a);
      part('metal',12.0,1.52,8.80,1.31,2.70,.15,0x52664f);
      part('column',11.28,7.55,-5.10,.71,5.60,.71,0x4a4940);
      part('metal',11.28,10.4,-5.10,1.49,.12,1.49,0x50453a);
      for(const xx of [-8,-.7])part('metal',xx,2.20,-.10,.42,4.40,.46,0x536e78);
      for(const xx of [-11.84,3.44]){
        part('metal',xx,3.16,9.06,.31,6.13,.39,0x444840);
        for(let i=0;i<6;i++)part('metal',xx,.38+i*.403,9.315,.395,.18,.033,0xcda340,0,0,.56,true);
        collide(xx,9.05,.72,.72,0,6);
      }
      collide(-13.07,-.10,.52,18.3,0,6.75);
      collide(4.42,-.10,.53,18.3,0,6.75);
      collide(-4.2,-9.25,18.10,.56,0,7.1);
      collide(-12.71,8.85,1.43,.42,0,6.83);
      collide(3.96,8.85,1.43,.42,0,6.83);
      collide(8.76,.415,9.08,16.39,0,4.25);
      collide(12.0,9.17,1.85,.68,0,.18);
      collide(-10.79,2.0,2.30,4.44,0,1.14);
      collide(2.17,4.99,2.30,2.6,0,3.56);
      for(const xx of [-8,-.7])collide(xx,-.1,.70,1.44,0,4.44);
    }else if(isClinic){
      // Bespoke clinic skin and its shared collision layout. The side benches
      // and columns are solid but the central portico and the recess are open.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('concrete',0,.02,0,23,.08,15.96,0xa89d86);
      part('concrete',0,2.30,-2.23,23,4.54,11.54,0xb6a889);
      for(const [u,ww] of [[-5.935,11.13],[7.16,8.68]]){
        part('concrete',u,2.29,4.77,ww,4.56,2.46,0xb6a889);
        collide(u,4.77,ww,2.46,0,4.57);
      }
      collide(0,-2.23,23,11.54,0,4.57);
      part('concrete',0,6.6,-.105,23,4.62,15.81,0xbeb193);
      part('townHip',0,10.255,0,23.96,2.77,16.76,0x59695d);
      part('concrete',7.96,9.21,-5.66,3.47,6.32,3.36,0xb5a887);
      part('concrete',7.96,12.54,-5.66,3.76,.42,3.65,0xc1b698);
      part('concrete',-2.67,4.61,7.11,16.97,.37,2.61,0xc4b89c);
      part('wood',-2.67,5.97,8.39,16.89,.148,.18,0x655643);
      part('wood',-2.67,4.85,8.39,16.89,.148,.18,0x655643);
      for(let j=0;j<20;j++)part('wood',-11.05+(j+.5)*.84,5.4,8.39,.105,1.05,.11,0x655643,0,0,0,true);
      for(const u of [-8.03,-3.4,1.23])part('townArch',u,3.55,8.25,4.92,2.42,.63,0xbcaf90);
      for(const u of [-10.6,-5.72,-1.08,3.8]){
        part('concrete',u,1.26,8.15,.59,2.28,.90,0xc2b79f);
        collide(u,8.15,.8,1.02,0,2.48);
      }
      for(const u of [-7,-.04,7.13]){
        part('wood',u,6.24,7.89,2.41,2.70,.15,0x5d5d46);
        part('glass',u,6.24,8.02,1.95,2.20,.09,0x43463a);
      }
      part('metal',1.23,4.95,8.687,3.76,1.36,.148,0x45625c);
      part('wood',1.49,4.93,8.824,1.78,.35,.059,0xcebd9b,0,0,-.35);
      part('column',.65,5.12,8.861,.68,.13,.68,0xd8c6a1,0,Q);
      part('column',.65,5.12,8.941,.32,.04,.32,0x9c8b62,0,Q);
      part('townCanvas',8,3.89,7.67,6.25,.95,2.83,0xc8b88b);
      for(const u of [4.90,11.10]){
        part('wood',u,1.94,8.98,.18,3.88,.18,0x645744);
        collide(u,8.98,.18,.18,0,3.88);
      }
      for(const [u,v,ww] of [[-8.08,6.72,2.98],[8.18,6.87,3.32]]){
        part('wood',u,.46,v,ww,.25,.66,0x645744);
        collide(u,v,ww,.70,0,1.24);
      }
      for(const [u,v,ww] of [[-4.35,6.72,1.05],[-3.3,6.68,.91],[2.12,4.27,.60]]){
        part('wood',u,.47,v,ww,.94,.83,0x6d6450);
        collide(u,v,ww,.83,0,.57+ww*.49);
      }
      part('concrete',1.23,.08,8.55,3.45,.17,1.07,0xbfb397);
      // Lintel and upper rooms are above standing height; an open doorway has
      // no new NPC, heal action, loading zone or other gameplay change.
    }else if(isForge){
      // Solid back together with a genuinely open work canopy. Gameplay and
      // existing game-menu forge service are independent of this world model.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('concrete',0,.015,.46,23.05,.105,16.2,0x91836d);
      for(const [a,b] of [[-11.38,-6.15],[-6.1,-1.55],[2.15,10.95]]){
        const cx=(a+b)/2,hh=a<-11?2.90:4.66;
        part('concrete',cx,hh/2,-2.08,b-a,hh,8.60,0x8d7a65);
        collide(cx,-2.08,b-a,8.60,0,hh);
      }
      part('concrete',.30,2.35,-6.91,3.83,4.70,.42,0x897765);
      collide(.30,-6.91,3.83,.42,0,4.70);
      part('townForgeWall',2.45,7.39,-2.42,9.80,5.68,16.99,0xa29176,-Q);
      part('townLean',2.40,7.49,-2.30,10.63,6.75,18.02,0x885a45,-Q);
      part('townLean',2.285,4.36,5.04,18.25,1.35,5.64,0x885a45);
      part('townLean',-8.925,3.70,.555,14.89,1.90,5.76,0x7a6354,-Q);
      part('wood',-11.46,1.47,2.67,.28,2.93,9.16,0x675341);
      collide(-11.46,2.67,.28,9.16,0,2.93);
      part('wood',-8.94,1.37,6.17,4.18,2.69,1.58,0x71563d);
      collide(-8.94,6.17,4.18,1.58,0,2.69);
      part('wood',2.11,3.54,7.26,17.5,.37,.62,0x69523e);
      for(const u of [-6.28,-1.85,3.12,10.65]){
        part('concrete',u,.25,7.16,.94,.48,1.01,0x87705b);
        part('wood',u,1.98,7.16,.53,3.03,.63,0x62503b);
        collide(u,7.16,.94,1.01,0,3.50);
      }
      for(const u of [-1.62,2.24]){
        part('wood',u,2.18,2.21,.30,4.36,.42,0x62503b);collide(u,2.21,.30,.42,0,4.36);
      }
      part('brick',9.14,7.86,2.26,2.44,8.46,2.44,0x544839);
      part('concrete',9.14,12.55,2.26,2.86,.42,2.86,0xa99978);
      part('wood',5.69,6.84,2.63,1.54,2.04,.135,0x62503b);
      part('glass',5.69,6.90,2.714,1.29,1.87,.081,0x37392f);
      part('concrete',7.9,.54,4.38,4.68,1.11,2.23,0x88755e);
      part('townArch',7.9,2.77,5.57,3.36,1.67,.67,0x895a45);
      part('metal',7.9,1.25,4.82,1.91,.20,.80,0xed8c38);
      collide(7.9,4.66,4.77,2.62,0,4.33);
      part('column',-4.37,.53,5.59,1.32,1.06,1.32,0x7f6044);
      part('metal',-4.37,1.82,5.59,1.78,.52,.76,0x4c4b45);
      collide(-4.32,5.59,1.54,1.38,0,2.13);
      for(const u of [-5.10,3.68])collide(u,2.49,1.92,.64,0,.95);
    }else if(isMarket){
      // Open central market alley, not a decorative door on a solid block.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('concrete',0,-.035,.045,23.5,.18,14.07,0x8e8272);
      part('townTin',0,5.01,-4.95,24.0,1.78,4.19,0x75624f);
      part('townTin',0,5.66,-.02,14.33,2.13,6.03,0x75624f,Q);
      part('brick',9.05,5.49,-6.09,1.0,2.53,1.07,0x958372);
      part('concrete',9.05,6.83,-6.09,1.31,.24,1.35,0xa4937f);
      part('wood',0,5.42,7.03,3.10,1.15,.26,0x735334);
      part('metal',0,5.58,7.19,1.42,.09,.06,0xbd8b44);
      part('metal',0,5.40,7.19,.09,.90,.06,0xbd8b44);
      for(const q of [-.61,.61])part('metal',q,5.11,7.19,.40,.085,.06,0xbd8b44);
      for(const sign of [-1,1]){
        const u=sign*6.90;
        part('concrete',u,.045,6.45,9.7,.18,1.33,0xa4937f);
        part('concrete',u,2.05,-5.22,9.04,4.10,3.12,0x958372);
        collide(u,-5.22,9.04,3.12,0,4.10);
        part('wood',u,3.95,-5.27,9.35,.25,3.31,0x795638);
        part('glass',sign*6.39,2.36,-6.82,1.56,1.18,.15,0x51402f);
        part('concrete',sign*11.42,1.88,-1.65,.34,3.76,3.66,0x958372);
        collide(sign*11.42,-1.65,.34,3.66,0,3.76);
        for(const v of [-6.94,.48,6.76]){
          part('wood',sign*2.40,2.32,v,.39,4.65,.39,0x795638);
          part('concrete',sign*2.40,.245,v,.59,.50,.59,0xa4937f);
          collide(sign*2.40,v,.59,.59,0,4.65);
        }
      }
      part('townCanvas',-7.02,4.61,1.94,9.25,2.76,9.86,0xa35543);
      for(const u of [-9.51,-7.01,-4.48])part('townCanvas',u,4.628,1.94,.67,2.76,9.86,0xc2aa84);
      part('townMarketArch',4.76,4.57,1.89,4.63,4.00,9.88,0x4e7473);
      part('townMarketArch',9.47,4.29,1.61,4.56,3.28,9.34,0x4e7473);
      for(const [u,v] of [[-11.47,6.81],[-7.14,6.81],[7.11,6.31],[11.49,6.23]]){
        part('wood',u,1.82,v,.39,3.64,.39,0x795638);
        part('concrete',u,.245,v,.59,.50,.59,0xa4937f);
        collide(u,v,.59,.59,0,3.64);
      }
      for(const [u,v,a,d,col] of [[-9.43,5.32,3.28,1.48,0x788949],[-4.82,5.60,3.05,1.50,0xc39945],[4.77,5.65,3.18,1.38,0x9c9a49],[9.26,4.72,3.06,1.48,0xc39945]]){
        part('wood',u,.59,v,a,1.18,d,0x97704b);
        part('wood',u,1.18,v,a+.14,.14,d+.16,0x795638);
        for(const j of [-.29,-.09,.13,.31])part('solid',u+j*a,1.34,v,.36,.27,.52,col);
        collide(u,v,a+.14,d+.16,0,1.52);
        for(const h2 of [.80,1.60,2.24])part('wood',u,h2,-2.17,a+.08,.128,.67,0x594333);
        collide(u,-2.17,a+.16,.70,0,2.37);
      }
      for(const [u,v] of [[-11.03,4.03],[7.15,5.73],[10.34,6.26],[-9.45,-7.00],[10.42,-7.00]]){
        part('column',u,.51,v,.86,.98,.86,0x97704b);collide(u,v,.86,.86,0,.99);
      }
      for(const [u,v] of [[-8.72,1.20],[-10.18,-.45],[8.96,-.12],[9.18,-6.99]]){
        part('wood',u,.39,v,1.27,.78,.87,0x97704b);
        part('wood',u-.13,1.08,v,.81,.59,.64,0x97704b);
        collide(u,v,1.29,.89,0,1.37);
      }
    }else if(isRadio){
      // A short vestibule ends at the existing noninteractive service door.
      // The transponder and freestanding town mast are separate world objects.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('concrete',-.03,.035,-.25,11.95,.15,10.6,0x8d7964);
      part('concrete',-4.12,3.86,-.46,3.45,7.72,10,0xa28e74);
      collide(-4.12,-.46,3.62,10,0,7.72);
      part('metal',3.35,2.61,-.48,4.93,5.22,9.97,0x566b62);
      collide(3.35,-.48,4.99,9.97,0,5.22);
      part('metal',-.82,2.50,-1.55,3.20,5.00,7.83,0x566b62);
      collide(-.82,-1.55,3.20,7.83,0,5.0);
      part('townForgeWall',-2.50,8.20,-.45,10.19,1.10,6.72,0x566b62,Q);
      part('townLean',-2.55,8.40,-.45,10.65,1.40,7.05,0x756a63,Q);
      part('metal',3.35,5.38,-.39,5.25,.28,10.48,0x756a63);
      part('townLean',-.767,4.25,3.60,3.71,.76,3.22,0x756a63);
      for(const u of [-2.31,.75]){
        part('wood',u,1.90,4.91,.27,3.80,.30,0x836c50);
        collide(u,4.91,.29,.32,0,3.8);
      }
      part('metal',-.81,1.82,2.56,1.9,3.06,.16,0x60574e);
      collide(-.81,2.57,1.90,.20,0,3.42);
      for(let i=0;i<3;i++)part('wood',-.81,.11+.082*i,5.65-.37*i,2.96,.15+.095*i,.47,0x836c50);
      part('glow',-.80,3.41,2.75,.23,.18,.24,0xedaa5b);
      part('glass',-4.1,6.89,4.72,1.36,2.04,.11,0x4d514a);
      for(const u of [1.73,3.33,4.91])part('glass',u,2.84,4.73,1.30,1.45,.084,0x4d514a);
      for(const [u,b,v,a,h] of [[3.43,.72,4.88,1.69,1.43],[-3.08,3.16,4.73,1.02,1.13]]){
        part('metal',u,b,v,a,h,.45,0x7e8277);
        collide(u,v,a,.45,b-h*.5,h);
      }
      part('metal',-4.565,2.45,4.87,.83,4.85,.104,0x424540);
      collide(-4.56,4.87,.87,.20,0,5.45);
      for(const u of [-3.43,-3.18])part('metal',u,6.23,4.98,.105,5.20,.105,0x424540,0,0,0,true);
      const bar=(a,b,w,c,near=false)=>{
        const dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],L=Math.hypot(dx,dy,dz);
        part('metal',(a[0]+b[0])*.5,(a[1]+b[1])*.5,(a[2]+b[2])*.5,
          w,L,w,c,Math.atan2(dx,dz),Math.atan2(Math.hypot(dx,dz),dy),0,near);
      };
      for(const u of [-1,1])for(const v of [-1,1])
        bar([-4.34+u*.72,8.83,1.89+v*.72],[-4.34+u*.42,12.07,1.89+v*.42],.115,0x945f46);
      for(const h2 of [9.03,9.93,11.03,12.07]){
        const r=.72-(h2-8.83)*.091;
        for(const q of [-1,1])part('metal',-4.34,h2,1.89+q*r,2*r,.097,.091,0x424540,0,0,0,q<0);
      }
      bar([-4.97,9.0,2.51],[-3.82,10.87,2.42],.082,0x945f46,true);
      bar([-4.86,10.9,2.41],[-3.94,12.04,2.33],.082,0x7e8277,true);
      part('metal',-4.34,12.48,1.89,.10,.88,.104,0x424540);
      part('metal',-4.34,12.57,1.89,2.12,.07,.07,0x7e8277);
      part('glow',-4.34,13.06,1.89,.21,.236,.21,0xedaa5b);
      part('townRadioDish',3.35,7.61,.65,2.46,2.46,2.46,0xbeaf94);
      for(let j=0;j<3;j++){
        const a=2*P*j/3+.18;
        bar([3.34+1.39*Math.cos(a),5.55,.38+1.30*Math.sin(a)],[3.08,7.41,.51],.19,0x424540);
      }
      bar([3.35,7.61,.65],[4.50,8.48,1.24],.15,0x424540);
    }else if(isOutfit){
      // Fixed shop footprint with a walkable recessed entry and a separate,
      // solid front display. No new shop/menu or NPC interactions.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('concrete',.25,.05,5.02,12.22,.12,2.83,0xa48c72);
      for(const [u,v,a,d,h1,c] of [[-3.72,-.23,5.06,9.39,5.56,0x907051],[1.04,-1.68,4.3,6.2,5.50,0x907051],[4.69,-.45,3.32,8.46,5.50,0x907051]]){
        part('wood',u,h1*.5,v,a,h1,d,c);
        part('concrete',u,.31,v,a+.01,.62,d+.02,0xbaaa91);
        collide(u,v,a,d,0,h1);
      }
      part('townTin',-3.72,7.03,-.14,10.25,3.17,5.94,0x846050,Q);
      part('townTin',2.56,6.28,-.27,8.19,2.17,9.89,0x846050);
      part('wood',-3.72,5.43,4.54,5.11,.24,.21,0x584033);
      part('glass',-4.63,2.07,4.52,1.52,1.63,.077,0x526167);
      part('wood',-2.75,3.09,4.92,1.53,1.63,.17,0xbd9467);
      part('wood',-2.75,4.15,4.66,1.90,.113,.56,0x463a2f,0,0,0,true);
      part('townLean',2.54,4.70,5.44,7.96,1.11,2.34,0x8e844f);
      for(const u of [-1.26,2.00,6.32]){
        part('concrete',u,.235,6.36,.61,.46,.57,0xbaaa91);
        part('wood',u,2.20,6.36,.28,3.75,.31,0x907051);
        collide(u,6.36,.61,.57,0,4.08);
      }
      part('wood',2.54,4.087,6.36,7.91,.24,.24,0x584033);
      for(const u of [-1.09,1.82]){
        part('wood',u,2.02,4.48,.26,3.82,.29,0xb18c65);
        collide(u,4.48,.26,.29,0,3.90);
      }
      part('wood',.37,2.08,1.50,3.07,3.90,.26,0x584033);
      collide(.37,1.50,3.07,.26,0,4.04);
      part('wood',4.17,1.71,4.00,4.03,3.26,.14,0x584033);
      collide(4.16,4.58,4.07,1.37,0,3.39);
      for(const b of [.23,1.35,2.29,3.32])part('wood',4.16,b,4.65,4.07,.13,1.22,0xb18c65,0,0,0,b===.23);
      for(let i=0;i<3;i++){
        part('wood',2.77+i*.85,2.80,4.82,.69,.88,.61,i===1?0x948455:0x79754a,0,0,0,true);
        part('metal',2.68+i*1.13,.69,4.72,.93,.76,.73,0x74664b,0,0,0,true);
      }
      for(let i=0;i<4;i++)part('wood',2.66+i*.62,1.73,4.60,.48,.48,.76,0xbea887,0,0,0,true);
      part('column',.82,7.36,-2.01,.35,1.45,.35,0x463a2f,0,0,0,true);
    }else{
      const baseType=timber?'wood':'concrete';
      part(baseType,0,h/2+.02,0,w,h,l,wall);
      collide(0,0,w,l,0,h+.18);
      const peak=kind==='shed'?1.92:2.45+(seed%3)*.37;
      const key=kind==='office'?'townHip':kind==='shed'&&seed%2?'townLean':'townTin';
      part(key,0,h+peak*.49,0,w+.96,peak,l+.98,roof);
      if(key==='townTin'){
        part('metal',0,h+peak-.05,0,w+1.04,.16,.35,tone(roof,1.17));
        // Low-cost near-only standing-seam ribs across the two sloped roof facets.
        const n=Math.ceil(w/1.12),slope=Math.atan(peak/((l+.98)*.5)),d=Math.hypot((l+.98)*.5,peak);
        const span=l*.25+.23;
        for(let s of [-1,1])for(let i=0;i<n;i++){
          const px=-w*.43+(i+.5)*w*.86/n;
          part('metal',px,h+peak*.49+.055,s*span,.065,.047,d-.17,tone(roof,i%5===0?1.25:.86),0,s*slope,0,true);
        }
        part('metal',0,h+.06,l*.5+.42,w+.91,.16,.25,palette.beams);
        part('metal',0,h+.06,-l*.5-.42,w+.91,.16,.25,palette.beams);
      }
      // Broad visible foundations, exposed columns, divided windows and shutters.
      for(let s of [-1,1]){
        for(let px of [-.42,.42])part('wood',px*w,h*.49,s*(l*.5+.085),.28,h,.21,palette.beams);
        part('wood',0,plinth+.09,s*(l*.5+.076),w,.19,.20,palette.beams);
        if(h>6.2)part('wood',0,h*.48,s*(l*.5+.075),w,.22,.25,palette.beams);
        const face=s===1,skipDoor=kind==='shed'&&seed%3===1&&!face;
        for(let row=0;row<(h>6.05?2:1);row++){
          for(let j of [-1,0,1]){
            if(face&&row===0&&j===0&&!skipDoor)continue;
            const X=j*w*.256,B=row?h*.70:Math.min(2.47,h*.55);
            const a=row?1.52:1.61,v=s*(l*.5+.065),c=seed%4===1?palette.teal:palette.wood;
            part('wood',X,B,v,a+.37,1.43,.15,c,0,0,0,!face);
            part('glass',X,B+.025,v+s*.061,a,1.15,.11, row?0x789399:0x617375,0,0,0,!face);
            part('wood',X,B-.61,v+s*.12,a+.49,.135,.30,palette.beams,0,0,0,!face);
            part('wood',X,B,v+s*.14,.07,1.17,.08,c,0,0,0,true);
            part('wood',X,B+.01,v+s*.14,a,.064,.07,c,0,0,0,true);
            if(face&&((seed+j+row)%3!==0))for(let q of [-1,1])
              part('wood',X+q*(a*.65),B,v+s*.11,.34,1.18,.10,tone(c,.81),0,0,0,true);
          }
        }
      }
      for(let side of [-1,1]){
        for(let j of [-1,1])for(let row=0;row<(h>6.65?2:1);row++){
          const v=j*l*.23,b=row?h*.70:2.64,u=side*(w*.5+.086);
          part('wood',u,b,v,.16,1.31,1.66,palette.beams,0,0,0,true);
          part('glass',u+side*.075,b+.02,v,.064,1.05,1.38,0x6a8388,0,0,0,true);
          part('concrete',u+side*.12,b-.53,v,.29,.119,1.81,palette.stoneShade,0,0,0,true);
        }
        if(timber){
          for(let j=0;j<4;j++)part('wood',side*(w*.5+.057),1.2+(h-1.6)*j/4,0,.11,.037,l,palette.beams,0,0,0,true);
        }
      }
      part('wood',0,1.29,l*.5+.09,1.54,2.45,.22,palette.beams);
      part('metal',0,1.17,l*.5+.21,1.17,2.13,.096,seed%2?palette.wood:palette.teal);
      part('metal',.41,1.19,l*.5+.274,.068,.076,.049,palette.bronze,0,0,0,true);
      part('concrete',0,.11,l*.5+.34,2.27,.24,.63,palette.stoneShade);
      if(kind!=='shed'||seed%2===0){
        const height=1.17,xx=w*.31,zz=-l*.23;
        part('brick',xx,h+peak*.57+height*.53,zz,1.08,peak*.53+height*1.07,1.09,0x866755);
        part('concrete',xx,h+peak*.84+height*1.08,zz,1.29,.24,1.34,palette.stone);
        part('solid',xx,h+peak*.84+height*1.08+.126,zz,.72,.032,.79,palette.dark);
      }
      if(kind==='office'){
        const s=seed%2?1:-1,anW=6.85,anL=6.5;
        const along=s*(w/2+anW*.42),behind=-l*.24,hh=4.15;
        part('wood',along,hh*.5,behind,anW,hh,anL,tone(wall,.91));
        part('townLean',along,hh+.90,behind,anW+.92,2.1,anL+.84,tone(roof,.84),s*Q);
        collide(along,behind,anW,anL,0,hh);
        part('glass',along,2.38,behind+anL*.5+.07,2.15,1.14,.105,0x667d79);
      }
      if(kind==='store'||(kind==='house'&&seed%3===1)){
        awning(x,z,y+2.95,w*.59,l,2.12,seed%3===1?0x9d6553:0xb5aa7f,angle,kind==='store');
      }
      if(seed%3===1&&kind==='house'){
        part('townLean',w*.35,2.74,l*.5+.78,w*.42,1.36,2.08,tone(roof,.86));
        part('wood',w*.53,1.07,l*.5+1.64,.15,2.14,.15,palette.beams);
      }
    }
    if(isGarage||(kind==='store'&&!isOutfit)){
      const [q,u]=map(-w*.409,l*.5+(isGarage?.93:1.70));
      crate(q,u,.61,seed%2===0);
      const [q1,u1]=map(w*.446,l*.5+(isGarage?1.70:1.08));
      barrel(q1,u1,isGarage?0x8b6946:0x646d5c,seed);
    }
  }

  // Arrival lanes meet the existing world roads. Frontage alleys wrap both
  // sides of the civic block; the main street has generous clear margins.
  lane(0,0,27.5,25,palette.pavers,1);
  lane(0,-57,10.6,88,0x77796c); lane(0,56,10.6,86,0x77796c);
  lane(-61,0,100,10.8,0x78796c); lane(61,0,100,10.8,0x78796c);
  lane(-74,4,5.5,144,0x867f6b); lane(68,-1,6.1,147,0x867f6b);
  lane(-48,54,51,6.1,0x84816e); lane(49,-56,43,5.7,0x84816e);
  approach([[-131,16],[-111,24],[-93,25],[-81,18],[-74,7]],5.1);
  approach([[68,-1],[77,-6],[84,-20],[104,-25],[116,-36],[134,-46]],5.6);
  for(let i=-4;i<=4;i++)for(let j=-3;j<=3;j++){
    if((i+j)%7===-6)continue;
    const x=i*3.05,z=j*3.06;
    put('concrete',x,W(x,z)+.108,z,2.99,.07,3.0,tone(palette.pavers,.95+rand(i*19+j*7)*.14),0,0,0,true);
  }
  for(let s of [-1,1])for(let sign of [-1,1]){
    flat('concrete',s*6.23,sign*52.7,1.32,78,.13,palette.curb);
    flat('concrete',s*60.6,sign*5.91,95,1.26,.13,palette.curb);
  }
  // Distinct high-use yards give the town its density without putting
  // obstacles across the open street. Small workshops, stools and counters
  // sit on the same apron as the associated main building.
  for(const [x,z,w,l,c] of [
    [-28,-41,28,30,0x92927b],[-25,31,25,28,0x9d8c73],[24,-36,28,29,0xa19e88],
    [24,39,29,26,0x9d927a],[-47,-13,14,12,0x948774],[74,-14,14,13,0x8e8370],
    [-78,43,17,16,0x8d8263],[78,44,14,16,0xa09880],[39,66,25,14,0x8d806c],
  ])yard(x,z,w,l,c);
  for(const [i,b] of pioneerBuildings.entries())build(b,i+1);
  marketStall(-18,23,4.5,Q,0xa36b4f,1);
  marketStall(-19,37,4.9,Q,0xb3a378,2);
  marketStall(16,25,4.5,-Q,0xab674e,3);
  marketStall(18,42,5.2,-Q,0xc0a177,4);
  marketStall(16,-28,4.25,-Q,0xb59266,5);
  marketStall(-16,-34,4.6,Q,0x687d65,0);
  for(const [x,z] of [[-24,-49],[-23,-51],[-22,-47],[27,48],[24,49],[-26,44],[54,36],[53,38]])crate(x,z,.89,rand(x+z)>.37);
  for(const [x,z] of [[-30,-48],[-27,-52],[-34,-54],[-23,38],[23,-22],[30,49],[59,34]])barrel(x,z,0x887653);
  // Two off-road workbenches, a lumber rack and a parked utility trailer.
  for(const [x,z] of [[-30,24],[-30,37],[52,34]]){
    const h=W(x,z);put('wood',x,h+.90,z,3.2,.21,.95,0x907555,0);
    for(const a of [-1.35,1.35])for(const b of [-.33,.33])put('wood',x+a,h+.44,z+b,.14,.85,.14,palette.beams,0,0,0,true);
    box(x,z,3.2,.95,h,1.01);
  }
  for(let i=0;i<7;i++){
    const x=-22+(i%3)*.37,z=-43+Math.floor(i/3)*.38,h=W(x,z);
    put('wood',x,h+.31,z,.36,.34,5.3,0x837059,.07,0,0,true);
  }
  {
    const x=-32,z=-32,h=W(x,z);
    put('metal',x,h+.88,z,2.63,.65,4.43,0x7a806d,.20);
    for(let a of [-1,1])for(let zoff of [-1.32,1.32])put('wheel',x+a*1.15,h+.54,z+zoff,.77,.31,.77,palette.dark,.20,0,Q);
    put('wood',x,h+1.38,z-1.16,2.03,.40,1.39,0x8d7253,.20);
    box(x,z,2.63,4.45,h,1.20);
  }

  // Existing transponder, with a light market shelter and lattice mast just
  // behind it. Arrival at HOME (z + 4) stays beside the plinth, not inside it.
  put('concrete',0,y0+.16,0,5.9,.32,5.9,0x9c9b85);
  put('metal',0,y0+1.64,0,4.75,2.96,4.64,0x6b8785);
  put('metal',0,y0+3.23,0,5.04,.34,4.91,0x6e7c6d);
  put('townHip',0,y0+4.11,0,5.38,1.63,5.28,0x6b7968);
  put('wood',0,y0+1.91,2.38,2.84,.41,.121,0x917e5d);
  put('glass',0,y0+2.35,2.365,2.59,.67,.095,0x6d9190);
  put('glow',0,y0+5.02,0,1.36,.19,1.52,0xe0bd79);
  box(0,0,5.78,5.78,y0,3.48,{structure:'supply'});
  awning(5.2,.6,y0+3.30,3.51,1.16,2.20,0xae785a,Q,true);
  for(let s of [-1,1])for(let f of [-1,1]){
    beam('metal',[s*1.27,y0+.15,-7+f*1.27],[s*.35,y0+18.55,-7+f*.35],.13,0x625e54);
    if(f===1)beam('metal',[s*.35,y0+13.8,-6.5],[s*2.12,y0+13.8,-6.5],.14,0x67665c);
  }
  for(let i=0;i<7;i++){
    const u=i/7,h=2.4+i*2.1,a=1.19-.80*u,top=a-.08;
    beam('metal',[-a,y0+h,-7+ a],[top,y0+h+1.98,-7+top],.083,0x685c4d);
    beam('metal',[ a,y0+h,-7-a],[-top,y0+h+1.98,-7-top],.083,0x685c4d);
    put('metal',0,y0+h,-7,2.48-1.52*u,.096,.11,0x60655e);
  }
  put('metal',0,y0+18.20,-7,.24,4.3,.24,palette.tin);
  put('glow',0,y0+20.45,-7,.19,.31,.18,0xe3a065);
  put('concrete',0,y0+.27,-7,3.35,.54,3.35,palette.stoneShade);
  box(0,-7,3.35,3.35,y0,2.08,{structure:'radio-mast'});
  for(let s of [-1,1]){
    put('metal',s*1.23,y0+15.8,-7.1,.52,2.36,.14,0xc5ba9f);
    put('oval',s*.62,y0+11.8,-6.14,1.62,1.62,.57,0xa49f89,0,.23);
  }
  put('wood',-1.39,y0+7.16,-6.55,1.14,2.72,.09,0x9e6753);

  // Retaining walls, a back gate and low planted edges. Gaps are real and
  // deliberately aligned to the paved roads; no invisible full-width walls.
  for(let s of [-1,1]){
    fence(-s*11,-91,-s*47,-91,true);fence(-s*51,90,-s*10,90,true);
    fence(s*106,-83,s*106,-38,false);
    fence(s*105,s===-1?39:11,s*105,76,true);
    const z=-94,x=s*8.08,h=W(x,z);
    put('concrete',x,h+2.67,z,2.65,5.37,2.62,0xa19984);
    put('concrete',x,h+5.37,z,2.90,.35,2.75,0xbbb39e);
    put('brick',x,h+4.52,z,2.76,.51,2.70,0x866b58);
    put('glow',x,h+5.66,z,.37,.35,.37,0xe6af65);
    box(x,z,2.65,2.62,h,5.74);
    const zz=85,hh=W(x,zz);
    put('concrete',x,hh+1.77,zz,1.98,3.54,1.68,0x9d927d);
    put('glow',x,hh+3.81,zz,.31,.28,.32,0xe6af65);
    box(x,zz,1.98,1.68,hh,3.55);
  }
  put('metal',0,y0+5.66,-94,18.55,.59,.78,0x777667);
  put('wood',0,y0+5.18,-93.49,6.99,1.45,.15,0x887458);
  for(let s of [-1,1])put('wood',s*6.56,y0+4.23,-93.65,1.16,2.13,.12,palette.rust);
  const tankX=-65,tankZ=-69,ty=W(tankX,tankZ);
  for(let s of [-1,1])for(let t of [-1,1]){
    beam('metal',[tankX+s*2.2,ty,tankZ+t*2.27],[tankX+s*1.6,ty+9.3,tankZ+t*1.6],.21,palette.beams);
    beam('metal',[tankX+s*2.09,ty+1.8,tankZ+t*2],[tankX+s*1.98,ty+7.3,tankZ-t*1.94],.115,palette.beams,true);
    box(tankX+s*2.2,tankZ+t*2.27,.28,.28,ty,9.0);
  }
  put('townTank',tankX,ty+11.21,tankZ,6.49,4.63,6.49,0x6f8f7e);
  put('townCap',tankX,ty+14.051,tankZ,6.72,1.36,6.72,0x777565);
  for(let m of [8.88,9.91,11.54,13.49])put('townTank',tankX,ty+m,tankZ,6.59,.19,6.59,0x7d6b55);
  beam('metal',[tankX+2.81,ty+10.6,tankZ+1.6],[tankX+3.71,ty+10.6,tankZ+2.25],.23,0x766b57);
  beam('metal',[tankX+3.71,ty+10.6,tankZ+2.25],[tankX+3.91,ty+.23,tankZ+2.25],.23,0x766b57);

  for(const [x,z] of [[-13,-33],[11,-56],[-12,32],[12,50],[-31,-8],[31,-8],[-77,8],[80,8],[-11,-81],[10,79]])lamp(x,z);
  for(const [x,z,len,k] of [[-9,-11,3.7,1],[9,-11,3.7,2],[-10,12,3.2,3],[10,12,3.3,4],[-25,9,4,5],
      [22,-16,4.2,6],[67,9,3.4,7],[-52,-7,3.6,8],[20,50,3.5,9],[-19,-55,2.7,10]])planter(x,z,len,k);
  for(const [x,z,s,i] of [[-15,16,.88,2],[15,-12,.74,6],[-27,-57,1.03,3],[24,55,.99,8],
       [-101,-66,1.31,5],[100,73,1.18,8],[102,-67,1.45,7],[-101,66,1.09,4],
       [66,-23,.89,9],[-73,29,.90,11],[91,-89,1.10,13]])tree(x,z,s,i);
  for(const [x,z] of [[-77,-23],[-72,-24],[-79,27],[74,37],[76,40],[55,54],[58,54],[-51,-60]])crate(x,z,.69,rand(x+z)>.4);
  for(const [x,z] of [[-70,43],[78,16],[80,16],[-67,-52],[-68,-53]])barrel(x,z,0x796954);
  for(const [x,z,id] of pioneerResidents){
    // Load the town's CC0 human GLB at the original NPC position and point
    // its +Z front toward the plaza. It is a visual marker, not a collider.
    put('pioneer-npc:'+id,x,W(x,z),z,1,1,1,0xffffff,Math.atan2(-x,-z));
  }
}
