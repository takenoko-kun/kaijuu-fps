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
export const pioneerBespokeBuildings=['repair','clinic','forge','market','radio','outfit','grain','storewest','westworker','westhouse','weststore','weststock','woodshop','rent','tailor','worker','eastrow','eastwork','eastyard','eastinn','eastpantry','northhome','eastcabin'];
// Civic artwork is loaded by the same static GLB system without changing the 23-building list.
export const pioneerMonument={id:'founders-horn',label:'巨角の碑',x:0,z:-2.35,yaw:0};
export const pioneerStaticModels=[...pioneerBespokeBuildings,pioneerMonument.id];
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
  // The supply shed has a shallow, single sloping roof and side walls filled to the same pitch.
  GEO.townSupplyRoof=prism([[-.5,-.5],[.5,.5],[.5,.37],[-.5,-.63]],12,3);
  GEO.townSupplyWall=prism([[-.5,.365],[.5,.5],[.5,-.5],[-.5,-.5]],3,3);
  // Local positions match the carpenter's bent saltbox silhouette and front glazing.
  // Local vertices match the raised cargo apron, not the default shed plinth.
  GEO.townCargoRamp=prism([[4.66,.325],[6.50,.017],[6.50,-.061],[4.66,.247]],3,3);
  // The inn's bent front gable remains recognizable at the distance cutoff.
  const innShape=[[-6.86,3.59],[-4.67,7.42],[-4.40,7.53],[-3.48,6.77],[-1.55,5.62],[.45,4.76],[3.16,3.96],[6.93,3.34]];
  const innRoof=new MeshData(),innWall=new MeshData();
  for(let i=0;i<innShape.length-1;i++){
    const [a,b]=innShape[i],[c,d]=innShape[i+1];
    const p=[a,b,-5.06],q=[c,d,-5.06],r=[c,d,4.66],s=[a,b,4.66];
    const down=a=>[a[0],a[1]-.135,a[2]];
    quad(innRoof,p,s,r,q,12);quad(innRoof,down(p),down(q),down(r),down(s),3);
    for(const [x,y] of [[p,q],[s,r]])quad(innRoof,x,y,down(y),down(x),3);
    // Through the vestibule below this wall. Do not block the open arch.
    if(c<=-1.55||a<2.17){
      const z=4.38,lb=c<=-1.55?.18:3.48;
      const u=Math.min(c,2.17),line=b+(d-b)*(u-a)/(c-a);
      if(u>a&&line-.19>lb)
        quad(innWall,[a,lb,z],[u,lb,z],[u,line-.19,z],[a,b-.19,z],3);
    }
  }
  GEO.townEastInnRoof=innRoof.finish();GEO.townEastInnGable=innWall.finish();
  const bedSign=new MeshData();
  const bar=(a,b,c,d,t)=>quad(bedSign,[a,b,0],[c,b,0],[c,d,0],[a,d,0],t,[1,1,1]);
  bar(-.51,-.33,-.44,.15,3);bar(.44,-.33,.51,.15,3);bar(-.44,-.28,.44,-.11,3);bar(-.38,-.105,.39,-.031,3);
  for(let i=0;i<9;i++){
    const point=(t,j)=>{let a=(.47+1.53*t)*Math.PI;return [.048+.16*Math.cos(a)+(j?.117*Math.sin(Math.PI*t):0),.247+.16*Math.sin(a),0];};
    quad(bedSign,point(i/9,0),point((i+1)/9,0),point((i+1)/9,1),point(i/9,1),3,[1,1,1]);
  }
  GEO.townInnBedSign=bedSign.finish();
  // Distinct bakery/grocery roofline even while using the lightweight far geometry.
  const pantryRoof=new MeshData(),pantryTeeth=new MeshData(),pantryJar=new MeshData();
  const pantrySlab=(m,a,b,c,d,tile=12)=>{
    const down=p=>[p[0],p[1]-.13,p[2]];
    quad(m,a,d,c,b,tile);quad(m,down(a),down(b),down(c),down(d),3);
    for(const [p,q] of [[a,b],[b,c],[c,d],[d,a]])quad(m,p,q,down(q),down(p),3);
  };
  for(const [z,y,Z,Y] of [[-5.34,3.84,-3.64,4.48],[-3.64,4.48,5.05,3.578]])
    pantrySlab(pantryRoof,[-6.91,y,z],[6.91,y,z],[6.91,Y,Z],[-6.91,Y,Z]);
  for(const [a,y,b,h] of [[-5.25,4.063,-3.39,5.276],[-3.39,5.276,-.99,3.968]])
    pantrySlab(pantryRoof,[a,y,2.02],[b,h,2.02],[b,h,5.125],[a,y,5.125]);
  for(const [a,b,h] of [[-1.78,.89,5.57],[.93,3.57,5.41],[3.62,6.18,5.24]]){
    const l=h-.76,z=-.365,Z=-3.64;
    pantrySlab(pantryRoof,[a-.11,l+.095,Z],[b+.13,h+.105,Z],[b+.13,h+.105,z],[a-.11,l+.095,z]);
    quad(pantryTeeth,[a,4.05,z],[b,4.05,z],[b,h,z],[a,l,z],3);
    quad(pantryTeeth,[b,4.05,Z],[a,4.05,Z],[a,l,Z],[b,h,Z],3);
    quad(pantryTeeth,[b,4.05,z],[b,4.05,Z],[b,h,Z],[b,h,z],3);
    quad(pantryTeeth,[a,4.05,Z],[a,4.05,z],[a,l,z],[a,l,Z],3);
  }
  const jarOutline=[[-.28,-.41],[.28,-.41],[.406,-.13],[.369,.25],[.22,.50],[.22,.61],[-.22,.61],[-.22,.50],[-.369,.25],[-.406,-.13]];
  const uv=[[.5,.5],[0,0],[1,0]];
  for(let i=0;i<jarOutline.length;i++){
    const a=[...jarOutline[i],0], b=[...jarOutline[(i+1)%jarOutline.length],0];
    pantryJar.tri([0,0,0],a,b,3,uv);pantryJar.tri([0,0,0],b,a,3,uv);
  }
  for(const q of [-1,1])quad(pantryJar,[.36*q,.37,.01],[.58*q,.34,.01],[.56*q,.09,.01],[.49*q,.11,.01],3);
  GEO.townPantryRoof=pantryRoof.finish();GEO.townPantryTeeth=pantryTeeth.finish();GEO.townPantryJar=pantryJar.finish();
  // North Street family home: a tall left gable and low cedar wing.
  const northRoof=new MeshData(),northWalls=new MeshData();
  for(const [a,y,b,h,l,r] of [
    [-6.37,3.694,-3.204,7.571,-4.47,3.987],[-3.204,7.571,.98,3.694,-4.47,3.987],
    [-.82,4.361,5.566,2.991,-4.49,3.723],[-.114,3.941,2.247,3.421,2.80,4.451],
    [4.91,3.132,6.548,2.473,-4.36,3.704]
  ]) pantrySlab(northRoof,[a,y,l],[b,h,l],[b,h,r],[a,y,r]);
  for(const z of [-4.25,3.535]){
    const a=[-6.095,3.473,z],b=[-6.095,3.878,z],c=[-3.20,7.458,z],d=[-.036,3.818,z],e=[-.036,3.473,z];
    quad(northWalls,a,b,d,e,3);
    northWalls.tri(b,c,d,3,[[0,0],[.5,1],[1,0]]);
    northWalls.tri(d,c,b,3,[[1,0],[.5,1],[0,0]]);
  }
  GEO.townNorthRoof=northRoof.finish();GEO.townNorthWalls=northWalls.finish();


  // Short stone cabin: retain the exact hipped outline and the doorway canopy at a distance.
  const cabinRoof=new MeshData(),cabinCanopy=new MeshData();
  const ca=[-6.10,3.51,3.46],cb=[6.10,3.51,3.46],cc=[6.10,3.51,-4.57],cd=[-6.10,3.51,-4.57],
        cl=[-3.46,5.39,-.56],cr=[3.48,5.39,-.56];
  pantrySlab(cabinRoof,ca,cb,cr,cl);pantrySlab(cabinRoof,cc,cd,cl,cr);
  cabinRoof.tri(cb,cc,cr,12,[[0,0],[1,0],[.5,1]]);
  cabinRoof.tri(cd,ca,cl,12,[[0,0],[1,0],[.5,1]]);
  pantrySlab(cabinCanopy,[-.338,3.203,4.47],[2.873,3.203,4.47],[2.873,3.554,3.11],[-.338,3.554,3.11]);
  GEO.townCabinRoof=cabinRoof.finish();GEO.townCabinCanopy=cabinCanopy.finish();

  // Graceful geometry while the PBR landmark loads, also used by the atlas.
  const hornBase=new MeshData(),hornArch=new MeshData(),hornSculpture=new MeshData();
  const basePoint=(i,r,y)=>[Math.cos(P/8+i*Q/2)*r,y,Math.sin(P/8+i*Q/2)*r];
  for(const [a,b,B,A] of [[-.045,4.07,4.07,.10],[.10,4.07,3.94,.14],[.14,3.94,3.86,.23],
    [.23,3.86,3.52,.63],[.63,3.52,3.52,.647]]){
    for(let i=0;i<8;i++)quad(hornBase,basePoint(i,b,a),basePoint(i+1,b,a),basePoint(i+1,B,A),basePoint(i,B,A),3);
  }
  for(let i=0;i<8;i++)hornBase.tri([0,.647,0],basePoint(i+1,3.52,.647),basePoint(i,3.52,.647),3,[[.5,.5],[0,0],[1,0]]);
  const ring=(a,r,z)=>[r*Math.cos(a),3.15+r*Math.sin(a),z];
  for(let i=0;i<18;i++){
    const a=(110+320*i/18)*P/180,b=(110+320*(i+1)/18)*P/180;
    quad(hornArch,ring(a,2.475,-.45),ring(b,2.475,-.45),ring(b,2.736,-.45),ring(a,2.736,-.45),3);
    quad(hornArch,ring(a,2.736,-.77),ring(b,2.736,-.77),ring(b,2.475,-.77),ring(a,2.475,-.77),3);
    for(const r of [2.475,2.736])quad(hornArch,ring(a,r,-.45),ring(b,r,-.45),ring(b,r,-.77),ring(a,r,-.77),3);
  }
  const stem=(nodes)=>{
    const faces=9,at=(row,edge)=>{
      const [x,y,z,rx,rz]=nodes[row];
      const lo=nodes[Math.max(0,row-1)],hi=nodes[Math.min(nodes.length-1,row+1)];
      const len=Math.hypot(hi[0]-lo[0],hi[1]-lo[1]),theta=edge*2*P/faces,r=rx*Math.cos(theta)/len;
      return [x-(hi[1]-lo[1])*r,y+(hi[0]-lo[0])*r,z+rz*Math.sin(theta)];
    };
    for(let r=0;r<nodes.length-1;r++)for(let j=0;j<faces;j++)
      quad(hornSculpture,at(r,j),at(r,j+1),at(r+1,j+1),at(r+1,j),3,j%4===1?[.65,.65,.65]:[1,1,1]);
  };
  stem([[-.58,.70,.22,1.21,.83],[-.61,1.35,.28,1.37,1.01],[-.40,2.18,.22,1.10,.90],
    [.10,3.05,.17,.80,.67],[.88,3.85,.08,.60,.52],[1.57,4.83,-.04,.45,.37],
    [2.18,5.87,-.08,.34,.27],[2.59,6.44,-.11,.23,.205],[2.65,6.84,-.12,.15,.13],
    [2.47,7.14,-.15,.095,.081],[2.06,7.16,-.12,.016,.014]]);
  stem([[2.38,6.07,-.08,.295,.252],[2.78,6.49,-.07,.23,.195],
    [3.23,6.65,-.04,.15,.12],[3.55,6.93,-.03,.10,.079],[3.66,7.18,-.02,.014,.011]]);
  stem([[-1.05,1.20,.19,.80,.63],[-1.48,2.08,.16,.60,.47],[-1.58,2.91,.09,.40,.28],
    [-1.39,3.63,.05,.22,.17],[-.98,4.17,.04,.016,.013]]);
  GEO.pioneerHornBase=hornBase.finish();GEO.pioneerHornArch=hornArch.finish();GEO.pioneerHornSculpture=hornSculpture.finish();

  const joineryRoof=new MeshData(),joineryGable=new MeshData();
  const joineryProfile=[[-6.35,4.18],[-4.38,7.20],[-3.09,5.87],[-1.56,4.77],[.15,4.07],[3.20,3.51],[6.25,2.96]];
  for(let i=1;i<joineryProfile.length;i++){
    const [u,y]=joineryProfile[i-1],[v,b]=joineryProfile[i];
    const A=[u,y,-5.31],B=[v,b,-5.31],C=[v,b,5.38],D=[u,y,5.38];
    const down=p=>[p[0],p[1]-.132,p[2]];
    quad(joineryRoof,A,D,C,B,12);
    quad(joineryRoof,down(A),down(B),down(C),down(D),3);
    for(const [p,q] of [[A,B],[D,C]])quad(joineryRoof,p,q,down(q),down(p),3);
  }
  for(const z of [-5.028,5.028]){
    for(const [[u,y],[v,h]] of [
      [[-5.88,4.90],[-4.38,7.02]],
      [[-4.38,7.02],[-3.09,5.69]],
      [[-3.09,5.69],[-1.64,4.647]]
    ]){
      const a=[u,3.68,z],b=[v,3.68,z],c=[v,h,z],d=[u,y,z];
      if(z>0)quad(joineryGable,a,b,c,d,3);else quad(joineryGable,d,c,b,a,3);
    }
  }
  GEO.townJoineryRoof=joineryRoof.finish();GEO.townJoineryGable=joineryGable.finish();
  // Coherent long standing-seam gable + porch awning and gallery silhouette.
  const rentRoof=new MeshData(),rentGallery=new MeshData();
  const rentalPanel=(mesh,u,v,z0,y0,z1,y1,m)=>{
    const a=[u,y0,z0],b=[v,y0,z0],c=[v,y1,z1],d=[u,y1,z1];
    const [aa,bb,cc,dd]=[a,b,c,d].map(p=>[p[0],p[1]-.112,p[2]]);
    quad(mesh,a,d,c,b,m);quad(mesh,aa,bb,cc,dd,3);
    for(const [p,q,r,s] of [[a,b,bb,aa],[a,aa,dd,d],[b,c,cc,bb],[d,dd,cc,c]])quad(mesh,p,q,r,s,3);
  };
  rentalPanel(rentRoof,-7.42,7.46,-5.45,6.20,-.31,8.42,12);
  rentalPanel(rentRoof,-7.42,7.46,-.31,8.42,5.55,6.20,12);
  rentalPanel(rentRoof,-7.19,5.84,1.69,3.15,5.21,2.72,12);
  for(const u of [-7.06,7.07]){
    const p=[u,6.10,-5.13],q=[u,6.10,1.85],r=[u,7.49,1.85],s=[u,8.27,-.31];
    if(u<0)quad(rentRoof,p,q,r,s,3);else quad(rentRoof,s,r,q,p,3);
  }
  rentalPanel(rentGallery,-7.13,5.88,1.78,3.27,4.67,3.27,3);
  rentalPanel(rentGallery,5.927,7.113,1.84,3.27,4.98,.16,3);
  for(const [z,y,u,v] of [[4.55,4.31,-7.01,5.74],[4.55,3.45,-7.01,5.74]]){
    const a=[u,y-.046,z],b=[v,y-.046,z],c=[v,y+.046,z],d=[u,y+.046,z];
    quad(rentGallery,a,b,c,d,3);quad(rentGallery,d,c,b,a,3);
  }
  for(let i=0;i<17;i++){
    const x=-6.88+i*.77,z=4.56;
    const p=[x,3.44,z],q=[x+.065,3.44,z],r=[x+.065,4.30,z],s=[x,4.30,z];
    quad(rentGallery,p,q,r,s,3);quad(rentGallery,s,r,q,p,3);
  }
  for(const x of [5.93,7.11]){
    const p=[x,1.05,4.98],q=[x,4.22,1.84],r=[x,4.33,1.84],s=[x,1.16,4.98];
    quad(rentGallery,p,q,r,s,3);quad(rentGallery,s,r,q,p,3);
  }
  GEO.townRentRoof=rentRoof.finish();GEO.townRentGallery=rentGallery.finish();
  // Close-ups use the actual GLB; the inexpensive silhouettes remain identifiable
  // while loading or when towns are seen from farther away.
  const tailorRoof=new MeshData(),tailorBay=new MeshData(),tailorAwning=new MeshData(),tailorSign=new MeshData();
  const roofSlab=(m,a,b,c,d,mat)=>{
    const [aa,bb,cc,dd]=[a,b,c,d].map(p=>[p[0],p[1]-.117,p[2]]);
    quad(m,a,d,c,b,mat);quad(m,aa,bb,cc,dd,3);
    for(const [q,r,s,t] of [[a,b,bb,aa],[b,c,cc,bb],[c,d,dd,cc],[d,a,aa,dd]])quad(m,q,r,s,t,3);
  };
  for(const [z,y,Z,Y] of [[-5.17,4.8,-.97,7.06],[-.97,7.06,3.88,4.8]])
    roofSlab(tailorRoof,[-7.09,y,z],[7.09,y,z],[7.09,Y,Z],[-7.09,Y,Z],12);
  for(const [x,y,X,Y] of [[-2.30,4.87,.02,7.65],[.02,7.65,2.34,4.87]]){
    roofSlab(tailorRoof,[x,y-.62,-.978],[X,Y-.62,-.978],[X,Y,2.062],[x,y,2.062],12);
    roofSlab(tailorRoof,[x,y,2.062],[X,Y,2.062],[X,Y,4.33],[x,y,4.33],12);
  }
  const bay=[[-6.69,2.80],[-6.69,3.76],[-6.08,4.55],[-2.12,4.55],[-1.54,3.81],[-1.54,2.8]];
  for(let i=0;i<bay.length-1;i++){
    const [u,z]=bay[i],[v,w]=bay[i+1];
    quad(tailorBay,[u,0,z],[v,0,w],[v,1.21,w],[u,1.21,z],3);
    quad(tailorBay,[u,3.80,z],[v,3.80,w],[v,3.99,w],[u,3.99,z],3);
    tailorBay.tri([u,3.99,z],[v,3.99,w],[-4.12,4.46,3.274],12,[[0,0],[1,0],[.5,1]]);
  }
  quad(tailorAwning,[1.66,4.14,3.04],[6.40,4.14,3.04],[6.40,3.52,4.29],[1.66,3.52,4.29],15);
  for(let i=0;i<10;i++){
    const a=1.66+i*.474,b=a+.237,c=b+.237;
    quad(tailorAwning,[a,3.52,4.293],[b,3.52,4.293],[b,3.28,4.31],[a,3.40,4.31],15);
    quad(tailorAwning,[b,3.52,4.293],[c,3.52,4.293],[c,3.40,4.31],[b,3.28,4.31],15);
  }
  for(const k of [-1,1]){
    const v=(x,y)=>[k*x,y,4.70];
    const a=v(-.11,4.48),b=v(.10,4.43),c=v(.73,3.77),d=v(.42,3.92);
    quad(tailorSign,a,b,c,d,3);quad(tailorSign,d,c,b,a,3);
    for(let i=0;i<8;i++){
      const a=i*2*P/8,b=(i+1)*2*P/8;
      const pt=(t,R)=>v(.66+R*Math.cos(t),4.90+R*Math.sin(t));
      quad(tailorSign,pt(a,.27),pt(b,.27),pt(b,.19),pt(a,.19),3);
    }
  }
  GEO.townTailorRoof=tailorRoof.finish();GEO.townTailorBay=tailorBay.finish();
  GEO.townTailorAwning=tailorAwning.finish();GEO.townTailorSign=tailorSign.finish();
  // Market Lane Home: steep green cedar front gable, low cross-wing and stoop.
  // Identity remains legible when the dedicated model hasn't loaded yet.
  const marketHomeRoof=new MeshData(),marketHomeGables=new MeshData();
  for(const [x,y,X,Y] of [[-7.30,4.51,-3.68,8.79],[-3.68,8.79,-.145,4.515]])
    roofSlab(marketHomeRoof,[x,y,-5.02],[X,Y,-5.02],[X,Y,3.884],[x,y,3.884],12);
  for(const [z,y,Z,Y] of [[-4.96,3.951,-.24,5.84],[-.24,5.84,3.74,4.009]])
    roofSlab(marketHomeRoof,[-1.05,y,z],[7.125,y,z],[7.125,Y,Z],[-1.05,Y,Z],12);
  roofSlab(marketHomeRoof,[-1.02,3.97,3.36],[3.08,3.97,3.36],[3.08,3.22,5.4],[-1.02,3.22,5.4],12);
  for(const v of [-4.75,3.68]){
    const a=[-6.925,4.46,v],b=[-3.685,8.595,v],c=[-.50,4.46,v];
    marketHomeGables.tri(...(v>0?[a,c,b]:[a,b,c]),3,[[0,1],[1,1],[.5,0]]);
  }
  marketHomeGables.tri([6.86,3.98,-4.72],[6.86,5.72,-.24],[6.86,3.98,3.67],3,[[0,1],[.5,0],[1,1]]);
  GEO.townMarketHomeRoof=marketHomeRoof.finish();GEO.townMarketHomeGables=marketHomeGables.finish();
  // East edge home: broad saltbox roof, shorter striped-metal service annex.
  const edgeRoof=new MeshData(),edgeWalls=new MeshData();
  for(const [z,y,Z,Y] of [[-5.94,4.82,-3.73,7.15],[-3.73,7.15,5.43,3.40]])
    roofSlab(edgeRoof,[-4.32,y,z],[6.38,y,z],[6.38,Y,Z],[-4.32,Y,Z],12);
  roofSlab(edgeRoof,[-6.55,4.61,-4.69],[-3.89,4.61,-4.69],[-3.89,3.19,2.205],[-6.55,3.19,2.205],12);
  for(const x of [-3.98,6.075])for(const [z,y,Z,Y] of [[-5.55,4.91,-3.72,7.02],[-3.72,7.02,2.92,4.36]]){
    const a=[x,4.33,z],b=[x,4.33,Z],c=[x,Y,Z],d=[x,y,z];
    quad(edgeWalls,...(x>0?[a,d,c,b]:[a,b,c,d]),3);
  }
  GEO.townEdgeHomeRoof=edgeRoof.finish();GEO.townEdgeHomeWalls=edgeWalls.finish();
  const edgeWorkRoof=new MeshData(),edgeWorkClerestory=new MeshData();
  for(const [z,y,Z,Y] of [[-5.24,3.665,-2.17,4.601],[-2.17,4.601,5.28,3.469]])
    roofSlab(edgeWorkRoof,[-6.66,y,z],[6.65,y,z],[6.65,Y,Z],[-6.66,Y,Z],12);
  roofSlab(edgeWorkClerestory,[-6.69,4.659,-5.253],[1.307,4.659,-5.253],[1.307,5.636,-1.947],[-6.69,5.636,-1.947],12);
  quad(edgeWorkClerestory,[-6.383,4.47,-2.19],[-6.383,5.55,-2.19],[1.105,5.55,-2.19],[1.105,4.47,-2.19],3);
  for(const x of [-6.383,1.105]){
    const a=[x,4.591,-5.09],b=[x,5.60,-2.19],c=[x,4.476,-2.19],d=[x,3.74,-5.09];
    quad(edgeWorkClerestory,...(x>0?[a,b,c,d]:[d,c,b,a]),3);
  }
  GEO.townEastWorkRoof=edgeWorkRoof.finish();GEO.townEastWorkClerestory=edgeWorkClerestory.finish();
  GEO.townForgeWall=prism([[-.5,.5],[.5,-.5],[-.5,-.5]],3,3);
  // The mechanics' home keeps its long descending left roof at distance;
  // these low-poly forms do not require the streamed dedicated GLB.
  const houseRoof=new MeshData(),houseGable=new MeshData();
  const houseY=(x,z)=>{
    const l=Math.max(0,-.64-x)/5.15;
    const low=5.73-l*2.36,high=7.50-l*2.76;
    return low+(high-low)*Math.max(0,1-Math.abs(z+.39)/(z>=-.39?5.06:4.31));
  };
  for(const [u,v] of [[-6.19,-.64],[-.64,6.23]])for(const [a,b] of [[-4.72,-.39],[-.39,4.65]]){
    const A=[u,houseY(u,a),a],B=[v,houseY(v,a),a],C=[v,houseY(v,b),b],D=[u,houseY(u,b),b];
    quad(houseRoof,A,D,C,B,12);
    const down=p=>[p[0],p[1]-.14,p[2]];
    quad(houseRoof,down(A),down(B),down(C),down(D),3);
    for(const [p,q] of [[A,B],[B,C],[C,D],[D,A]])quad(houseRoof,p,q,down(q),down(p),3);
  }
  for(const [z,sgn] of [[-4.25,-1],[3.13,1]]){
    const a=[-5.78,3.13,z],b=[-.64,3.13,z],c=[-.64,houseY(-.64,z)-.12,z],d=[-5.78,houseY(-5.78,z)-.12,z];
    if(sgn>0)quad(houseGable,a,b,c,d,3);else quad(houseGable,d,c,b,a,3);
  }
  for(const u of [-5.78,5.78]){
    const z=u<0?3.14:4.12;
    for(const [a,b] of [[-4.25,-.39],[-.39,z]]){
      const p=[u,3.13,a],q=[u,3.13,b],r=[u,houseY(u,b)-.12,b],s=[u,houseY(u,a)-.12,a];
      if(u>0)quad(houseGable,p,s,r,q,3);else quad(houseGable,q,r,s,p,3);
    }
  }
  GEO.townWorkerRoof=houseRoof.finish();GEO.townWorkerGable=houseGable.finish();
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
    const isClinic=kind==='clinic',isGarage=kind==='garage',isForge=kind==='forge',isMarket=kind==='market',isRadio=id==='radio',isOutfit=id==='outfit',isGrain=id==='grain',isWestStore=id==='storewest',isWestWorker=id==='westworker',isWestHouse=id==='westhouse',isWestSupply=id==='weststore',isWestStock=id==='weststock',isWoodshop=id==='woodshop',isRent=id==='rent',isTailor=id==='tailor',isMarketHome=id==='worker',isEastHome=id==='eastrow',isEastWork=id==='eastwork',isEastYard=id==='eastyard',isEastInn=id==='eastinn',isEastPantry=id==='eastpantry',isNorthHome=id==='northhome',isEastCabin=id==='eastcabin',
      timber=kind==='shed'||kind==='house'||kind==='store';
    const wall=tones[pal];
    const roof=roofs[pal];
    const plinth=timber?.53:.95;
    if(isGarage)part('concrete',0,.017,0,w+.25,.077,l+.46,0x828278);
    else if(!isClinic&&!isForge&&!isMarket&&!isRadio&&!isOutfit&&!isGrain&&!isWestStore&&!isWestWorker&&!isWestHouse&&!isWestSupply&&!isWestStock&&!isWoodshop&&!isRent&&!isTailor&&!isMarketHome&&!isEastHome&&!isEastWork&&!isEastYard&&!isEastInn&&!isEastPantry&&!isNorthHome&&!isEastCabin)part('concrete',0,plinth*.45-.03,0,w+.28,plinth+.16,l+.26,palette.stoneShade);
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
    }else if(isGrain){
      // Raised, dry grain store. The existing legacy deck predicate owns the
      // shallow steps under the visual ramp, not the loaded GLB.
      const deck=(u,v,w,l,top)=>{
        const [a,d]=map(u,v);
        box(a,d,w,l,y+top-.14,.14,{structure:id,deck:true});
      };
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('wood',0,.81,.53,11.68,.22,10.22,0x785b46);
      deck(0,.53,11.68,10.22,.92);
      for(let i=0;i<7;i++){
        const z2=7.895-(i+.5)*.329,hh=.104+i*.131;
        deck(.23,z2,3.54,.35,hh);
        part('wood',.23,hh-.077,z2,3.54,.154,.337,0x81664e,0,0,0,i%2===1);
      }
      for(const [u,v] of [[-5.26,-3.92],[5.26,-3.92],[-5.26,.01],[5.26,.01],[-5.26,5.29],[5.26,5.29]]){
        part('concrete',u,.359,v,.96,.74,.93,0x9d8870);
        collide(u,v,.91,.90,0,.74);
      }
      for(const u of [-5.47,5.47]){
        part('wood',u,2.86,-.13,.38,3.89,8.56,0x826a54);
        collide(u,-.13,.40,8.62,.89,4.1);
        part('wood',u,3.64,5.37,.31,5.55,.33,0x645140);
        collide(u,5.37,.36,.39,.90,5.48);
        for(const v of [-2.2,.70,2.88])part('wood',u,2.81,v,.28,3.86,.29,0x665141,0,0,0,true);
      }
      part('wood',0,2.87,-4.38,11.08,3.90,.28,0x74604f);
      collide(0,-4.38,11.12,.34,.88,4.15);
      for(const [u,a] of [[-3.71,3.79],[3.91,3.42]]){
        part('wood',u,2.82,4.11,a,3.79,.31,0x80664e);
        collide(u,4.11,a,.38,.89,4.05);
      }
      part('townForgeWall',0,6.27,4.14,.21,2.90,11.30,0x665141,Q);
      part('townTin',0,6.39,-.13,9.60,3.12,12.97,0x4e5460,Q);
      part('wood',0,8.015,-.20,1.11,.60,7.96,0x6a5241);
      part('townTin',0,8.50,-.20,8.33,.53,1.62,0x555964,Q);
      part('townLean',0,4.71,4.89,12.34,.61,2.21,0x525662);
      part('wood',3.50,2.60,4.36,2.72,3.35,.22,0x947555);
      collide(3.50,4.36,2.72,.27,.92,3.38);
      for(const [u,v,a,l2] of [[-3.09,2.48,1.95,2.20],[3.11,2.48,1.95,2.20],[-4.14,4.78,1.39,.79]]){
        part('wood',u,1.14,v,a,.41,l2,0x967451,0,0,0,true);
        collide(u,v,a,l2,.93,v>4?.32:1.27);
      }
      for(const u of [-3.09,3.11])for(let j=0;j<3;j++)
        part('wood',u,1.22+j*.29,2.41-.10*j,1.76-j*.14,.34,1.87-j*.12,0xb8a37b,0,0,0,true);
      part('wood',0,6.05,4.365,1.68,1.74,.12,0x6c5645);
      for(const u of [-.27,0,.27])part('wood',u,6.03,4.45,.09,.86,.10,0xd3ad5f,0,0,-u, true);
    }else if(isWestStore){
      // +Z faces the street at yaw +90°. The right entrance is independent
      // of the left trade counter; no gameplay/shop interactions change.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      const wallSpan=(a,b,c,d)=>{
        const u=(a+b)/2,v=(c+d)/2,sx=b-a,sz=d-c;
        part('concrete',u,.485,v,sx,.99,sz,0x8a8074);
        part('concrete',u,2.80,v,sx,3.74,sz,0xc3b18f);
        collide(u,v,sx,sz,-.05,4.72);
      };
      const deck=(u,v,w,l,top)=>{
        const [a,d]=map(u,v);
        box(a,d,l,w,y+top-.115,.115,{structure:id,deck:true});
      };
      wallSpan(-6.98,-6.53,-5.96,5.81);wallSpan(6.53,6.98,-5.96,5.81);
      wallSpan(-6.53,6.53,-5.95,-5.46);
      wallSpan(-6.53,-5.80,5.26,5.82);wallSpan(1.25,2.27,5.22,5.82);wallSpan(5.19,6.53,5.22,5.82);
      part('concrete',-.12,.020,.23,13.20,.106,11.60,0x958570);deck(-.12,.23,13.20,11.60,.073);
      part('concrete',3.74,.055,5.63,2.92,.11,1.16,0xa2917b,0,0,0,true);deck(3.74,5.63,2.92,1.16,.110);
      part('concrete',4.46,1.83,1.38,4.12,3.60,.25,0xab987b);collide(4.46,1.38,4.12,.25,0,3.63);
      part('wood',1.72,1.85,3.18,.24,3.63,3.91,0x605045);collide(1.72,3.18,.24,3.91,0,3.63);
      part('concrete',-.22,4.21,5.50,12.65,.91,.54,0xbdab89);
      part('wood',-.19,4.58,5.81,13.07,.29,.36,0x573e2e);
      part('townTin',0,5.80,-.19,12.64,2.39,14.72,0x52606d,Q);
      part('wood',0,7.05,-.57,14.9,.16,.34,0x6e777d);
      part('concrete',-4.85,7.00,-1.83,1.22,2.74,1.15,0x837e73);
      part('metal',-4.85,8.72,-1.83,1.26,.44,1.17,0x514d44);
      part('wood',.84,4.36,6.58,8.52,1.22,.22,0x34566e);
      part('metal',-.34,3.72,6.19,12.4,.10,1.32,0x446782,0,.255);
      part('wood',-2.27,.62,5.31,6.96,1.21,.75,0x755437);
      part('wood',-2.27,1.22,5.36,7.06,.15,.88,0x906445);
      collide(-2.27,5.36,7.06,.88,0,1.29);
      part('wood',-2.31,1.78,3.14,6.97,3.54,.23,0x5a4839);
      collide(-2.31,3.62,7.08,.89,0,3.59);
      for(const u of [-6.55,-5.78,1.29,2.28,5.18,6.55]){
        part('wood',u,2.52,5.76,.21,3.59,.27,0x5c4734,0,0,0,true);
      }
      for(const u of [-7.02,7.02])for(const v of [-3,.99]){
        part('wood',u,2.68,v,.22,1.64,1.30,0x7b5c44,0,0,0,true);
        for(const dy of [-.53,.53])part('metal',u+Math.sign(u)*.12,2.68+dy,v,.051,.09,1.32,0x4e4538,0,0,0,true);
      }
      for(let i=0;i<16;i++)part('metal',-6.15+i*.75,3.749,6.20,.056,.058,1.31,0x567185,0,.255,0,true);
      for(const [u,v,b,r,a,c] of [[-5.25,5.31,1.55,.44,.52,0xaf825e],[-4.67,5.31,1.63,.56,.66,0xc8b9a4],
           [-3.99,5.31,1.59,.52,.58,0x929287],[-3.35,5.39,1.49,.37,.39,0xb68b66],
           [-2.7,5.38,1.47,.28,.34,0x89713a],[-2.37,5.37,1.51,.27,.43,0x766132],
           [.05,5.28,1.47,.81,.36,0xb58d57],[-1.88,3.73,3.21,.72,.33,0xaf8a57]]){
        part('townTank',u,b,v,r,a,r*.83,c,0,0,0,true);
      }
      for(const b of [.23,1.28,2.10,2.99,3.53])part('wood',-2.28,b,3.62,7.08,.12,.89,0x886246,0,0,0,true);
      part('metal',5.82,2.70,6.21,.32,.48,.28,0x806638,0,0,0,true);
      part('glow',5.82,2.69,6.37,.17,.27,.09,0xffcb7f,0,0,0,true);
      for(const [u,b,a,h] of [[-.89,4.37,.36,.62],[.83,4.39,.17,.62],[2.64,4.33,.58,.30]])
        part('wood',u,b,6.706,a,h,.027,0xccb78e,0,0,0,true);
    }else if(isWestWorker){
      // Residence is private indoors as before. The inset porch may be
      // approached directly without intersecting its bench or the woodpile.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      const base=(a,b,c,d)=>{
        const u=(a+b)/2,v=(c+d)/2;
        part('concrete',u,.39,v,b-a,.81,d-c,0x827b70);
        part('concrete',u,1.96,v,b-a,2.40,d-c,0xb4aea0);
        collide(u,v,b-a,d-c,-.045,3.20);
      };
      base(-5.78,5.78,-4.25,3.14);base(-.10,5.78,3.14,4.12);
      part('wood',2.57,4.485,-.06,6.44,2.71,8.34,0x794539);
      part('townWorkerGable',0,0,0,1,1,1,0x794539);
      part('townWorkerRoof',0,0,0,1,1,1,0x516558);
      part('townLean',-2.94,3.06,3.895,5.94,.52,1.75,0x4f6056);
      part('concrete',-2.93,.037,3.91,5.65,.141,1.91,0x756b60);
      const deck=(u,v,w,l,top)=>{
        const [a,d]=map(u,v);
        box(a,d,l,w,y+top-.116,.116,{structure:id,deck:true});
      };
      deck(-2.93,3.91,5.65,1.91,.1075);deck(-3.21,4.84,2.21,.46,.085);
      for(const u of [-5.65,-.24]){
        part('wood',u,1.65,4.44,.31,2.88,.31,0x594536);
        part('concrete',u,.255,4.44,.48,.49,.51,0x716c62,0,0,0,true);
        collide(u,4.44,.48,.51,0,3.04);
      }
      part('wood',-2.94,2.98,4.52,5.95,.19,.23,0x594536);
      part('brick',2.39,7.52,-1.16,1.03,2.12,.91,0x7d594a);
      part('metal',2.39,8.78,-1.16,1.15,.31,1.03,0x5f5950);
      for(const [u,b,w,h] of [[1.18,4.63,1.17,1.22],[3.82,4.63,1.22,1.22],[2.69,1.85,3.19,1.49]]){
        part('glass',u,b,4.23,w,h,.12,0xb99462);
        part('wood',u,b-h*.57,4.30,w+.27,.154,.26,0xad987d,0,0,0,true);
        for(const i of [-.39,0,.39])part('wood',u+i*w,b,4.31,.056,h,.077,0x63513e,0,0,0,true);
      }
      part('wood',-3.16,1.48,3.45,1.81,2.51,.20,0x785d47);
      collide(-3.16,3.40,1.82,.27,0,2.69);
      part('wood',-4.94,.46,4.02,1.54,.76,.86,0x845e40);
      collide(-4.94,4.04,1.54,.84,.106,.81);
      part('wood',-1.10,.673,3.90,1.69,.13,.59,0x9b795b);
      for(const u of [-1.76,-.44])part('wood',u,.35,3.90,.11,.69,.53,0x6d533c,0,0,0,true);
      collide(-1.10,3.90,1.70,.60,.103,.64);
      part('wood',3.29,.28,4.49,2.61,.58,.71,0x84664a);
      collide(3.29,4.49,2.61,.71,0,.63);
      part('wood',2.57,3.14,4.15,6.46,.21,.23,0x8b715b);
      for(const u of [-1.62,-1.31,-1.00,-.69])part('metal',u,2.455,3.32,.069,.083,.10,0x896c43,0,0,0,true);
      part('wood',-1.06,1.85,3.42,.74,.94,.13,0x667050,0,0,0,true);
      part('wood',-3.88,1.49,3.59,.20,2.33,.10,0xb4a081,0,0,0,true);
      part('glow',-2.02,2.36,3.56,.16,.25,.15,0xe9b574,0,0,0,true);
      for(let i=0;i<7;i++)part('bush',2.20+i*.35,.72,4.51,.32,.32,.26,0x708356,0,0,0,true);
    }else if(isWestHouse){
      // The blue cottage remains a private home. Stone tread and porch
      // floor share legacy collision data; the actual closed door is solid.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      const body=(a,b,c,d)=>{
        const u=(a+b)/2,v=(c+d)/2,sx=b-a,sz=d-c;
        part('concrete',u,.274,v,sx,.573,sz,0x8e8778);
        part('wood',u,2.237,v,sx,3.38,sz,0x7b9098);
        collide(u,v,sx,sz,-.03,4.03);
      };
      body(-5.84,5.84,-4.90,3.06);body(-5.84,.32,3.06,4.81);
      part('townHip',0,5.23,.04,12.68,2.59,10.60,0xa0654e);
      part('metal',0,6.57,-.26,4.34,.15,.23,0x9b604b);
      part('wood',0,3.81,5.28,12.86,.231,.25,0xbaab92);
      part('metal',3.54,5.99,-1.88,.72,1.84,.76,0x6d7f73);
      part('metal',3.54,7.08,-1.88,.95,.31,.97,0x59524b);
      part('concrete',3.03,.192,4.04,5.48,.385,2.65,0xa39480);
      part('concrete',2.83,.087,5.40,4.58,.19,.40,0xa89c85);
      const deck=(u,v,w,l,top)=>{
        const [a,d]=map(u,v);
        box(a,d,l,w,y+top-.18,.18,{structure:id,deck:true});
      };
      deck(3.02,4.04,5.48,2.65,.3845);
      deck(2.83,5.40,4.58,.40,.182);
      for(const u of [.55,5.58]){
        part('wood',u,2.13,4.88,.33,2.95,.36,0xc5b495);
        part('concrete',u,.55,4.88,.52,.47,.54,0xa2947e,0,0,0,true);
        collide(u,4.88,.53,.56,.32,3.50);
      }
      part('wood',2.98,3.76,4.91,6.21,.249,.33,0xbdae91);
      part('wood',2.38,1.70,3.31,1.88,2.62,.22,0xc4b295);
      collide(2.38,3.22,1.9,.31,.36,2.71);
      // Faceted domestic bay; the separate collider sections follow the projection.
      part('concrete',-3.19,.365,5.06,3.65,.75,.58,0x8d8676);
      part('wood',-3.19,.99,5.13,3.78,.18,.68,0xb7a88b);
      part('glass',-3.235,2.03,5.53,2.71,1.83,.13,0x837b67);
      for(const [u,v,a,w] of [[-4.825,5.137,-.973,.84],[-1.615,5.137,.916,.87]]){
        part('glass',u,2.03,v,w,1.83,.14,0x847865,a);
        part('wood',u,1.10,v,w,.13,.18,0xbdab8f,a,0,0,true);
      }
      part('townLean',-3.2,3.365,5.13,3.90,.675,.96,0x758276);
      collide(-3.235,5.165,2.73,.74,0,3.05);
      collide(-4.75,4.99,.46,.45,0,3.05);collide(-1.63,4.99,.55,.45,0,3.05);
      for(const u of [-4.59,-3.68,-2.79,-1.88])part('wood',u,2.03,5.625,.066,1.86,.085,0xc4b495,0,0,0,true);
      part('wood',-3.235,2.06,5.63,2.75,.051,.091,0xc4b495,0,0,0,true);
      for(const v of [-3.07,.37])part('glass',5.91,2.11,v,.13,1.73,1.14,0x9e8a70,0,0,0,true);
      for(const u of [-2.75,2.27]){
        part('glass',u,2.18,-4.965,1.30,1.62,.14,0x857a6a,0,0,0,true);
        for(const du of [-.91,.91])part('wood',u+du,2.19,-4.985,.41,1.64,.14,0xbaaa91,0,0,0,true);
      }
      part('wood',4.37,.83,3.96,1.69,.133,.63,0x967659);
      part('wood',4.37,1.14,3.68,1.68,.62,.13,0x87674b,0,0,0,true);
      collide(4.37,3.96,1.71,.64,.38,1.07);
      part('townTank',-.79,.394,5.00,.72,.75,.72,0x925341);
      collide(-.79,5.00,.66,.66,0,.76);
      part('bush',-.79,.99,5.00,.67,.52,.58,0x809166,0,0,0,true);
      part('townTank',5.34,.51,-4.99,.78,.98,.78,0x8e6d55,0,0,0,true);
      collide(5.34,-4.99,.77,.76,0,1.01);
      part('glow',1.01,2.40,3.59,.19,.11,.18,0xf6c072,0,0,0,true);
    }else if(isWestSupply){
      // Broad loading bay, with a clear floor and genuine storage at its sides.
      // Collision runs against its fixed racks and walls, not the GLB triangles.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townSupplyRoof',0,3.795,.11,13.46,1.25,9.69,0x565955);
      part('concrete',0,.025,.12,12.53,.15,8.76,0x978671);
      {
        const [a,d]=map(0,.12);
        box(a,d,8.76,12.53,y-.05,.15,{structure:id,deck:true});
      }
      for(const side of [-1,1]){
        part('townSupplyWall',side*6.244,2.21,-.025,.205,3.61,8.61,0x807063);
        part('concrete',side*6.225,.233,0,.35,.512,8.57,0x8f8170);
        part('wood',side*5.05,2.126,4.24,2.46,4.16,.23,0x7e6c5e);
        part('wood',side*3.77,2.20,4.266,.30,4.19,.32,0x72563f);
        collide(side*6.23,0,.39,8.59,-.038,4.30);
        collide(side*5.06,4.25,2.47,.25,-.033,4.28);
        collide(side*3.77,4.26,.40,.42,0,4.26);
        part('wood',side*4.68,.57,-.44,1.64,.99,6.14,0xae8766);
        part('wood',side*4.68,1.48,-.44,1.58,.65,6.00,0xb29571);
        collide(side*4.68,-.44,1.68,6.18,.095,2.17);
        for(const v of [-3.45,2.56])for(const dx of [-.80,.80])
          part('wood',side*4.68+dx,1.15,v,.14,2.18,.14,0x77593e,0,0,0,true);
      }
      part('wood',0,1.80,-4.28,12.56,3.64,.245,0x706053);
      part('wood',0,4.00,4.33,12.69,.32,.35,0x6c503c);
      part('wood',-6.43,1.77,.24,.20,.20,7.46,0x9e785a,0,.336,0);
      collide(0,-4.24,12.59,.32,-.038,3.29);
      for(const [u,v,sx,sz,h] of [[-2.96,3.24,1.14,1.12,.997],[3,3.30,1.14,1.12,.288],
          [-4.22,4.64,.96,.95,.79],[3.21,-3.47,1.02,1.03,.89]]){
        part('wood',u,h*.50,v,sx,h,sz,0x9c7657,0,0,0,true);
        collide(u,v,sx,sz,0,h);
      }
      for(const [u,v,r,h] of [[-5.62,4.76,.43,1.08],[5.45,4.70,.45,1.09],[4.50,4.77,.37,.81],[-2.25,-3.33,.42,1.01]]){
        part('townTank',u,h*.5+.05,v,r*2,h,r*2,0x84684f,0,0,0,true);
        collide(u,v,r*1.93,r*1.93,.017,h+.096);
      }
      part('wood',6.13,1.02,4.66,.37,2,.17,0xa78767,0,-.28,0,true);
      collide(6.16,4.68,.52,.67,.02,2.14);
    }else if(isWestStock){
      // Heavy receiving hall with a shallow loading tread and inset sorting counter.
      // The two iron doors are visibly slid aside; stock never blocks the approach.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townTin',0,5.145,-.04,13.40,1.82,9.51,0x575b50);
      part('townTin',.74,6.34,-.075,8.41,.50,1.42,0x626057);
      part('wood',.74,6.165,-.09,8.03,.423,.73,0x625544);
      part('concrete',0,.028,.235,12.79,.164,9.28,0xa0947e);
      part('concrete',1.80,.012,4.96,4.58,.126,.37,0xa89b86);
      const deck=(u,v,w,l,top)=>{const [a,d]=map(u,v);box(a,d,l,w,y+top-.16,.16,{structure:id,deck:true});};
      deck(.01,.235,12.79,9.28,.11);
      deck(1.80,4.96,4.58,.37,.075);
      for(const side of [-1,1]){
        part('wood',side*6.25,2.122,-.035,.284,4.08,8.73,0x797566);
        part('concrete',side*6.25,.34,0,.343,.71,8.94,0x958579);
        collide(side*6.245,-.01,.405,8.94,-.04,4.21);
        for(const v of [-4.343,4.313])collide(side*6.265,v,.556,.565,0,4.38);
      }
      part('wood',0,2.221,-4.37,12.62,4.33,.299,0x797466);
      collide(0,-4.37,12.6,.385,-.042,4.18);
      for(const [u,v,sx,sz] of [[-4.56,2.98,3.54,.27],[-1.415,4.24,3.07,.35],[4.94,4.24,2.65,.35]]){
        part('wood',u,2.11,v,sx,4.08,sz,0x747260);
        collide(u,v,sx,sz,-.034,4.10);
      }
      part('wood',0,4.129,4.31,12.46,.480,.35,0x785d45);
      for(const u of [.18,3.57]){
        part('wood',u,2.11,4.32,.205,4.03,.35,0x79614e,0,0,0,true);
        collide(u,4.32,.268,.38,.10,4.04);
      }
      for(const u of [-1.02,4.788]){
        part('metal',u,2.00,4.55,2.26,3.71,.31,0x74634f);
        part('metal',u,2.0,4.722,.108,4.10,.087,0x534c3e,0,0,u>0?-.462:.462,true);
        collide(u,4.56,2.29,.35,.103,3.94);
      }
      part('metal',1.78,4.10,4.598,9.98,.133,.097,0x5d5243,0,0,0,true);
      // Incline the canopy plane rather than putting a second copied shed roof here.
      part('metal',-4.57,3.26,3.892,3.76,.129,1.82,0x66665a,0,.165,0);
      for(const u of [-6.19,-3.006]){
        part('wood',u,1.8,4.66,.211,2.54,.238,0x79604a,0,0,0,true);
        collide(u,4.66,.42,.42,.105,2.99);
      }
      part('wood',-5.18,.551,4.13,1.97,1.01,.78,0x946e4a);
      collide(-5.18,4.13,2.06,.88,.09,1.04);
      for(const y of [.44,1.31,2.17])part('wood',-4.74,y,3.32,2.86,.365,.58,0xa49073,0,0,0,true);
      collide(-4.74,3.28,2.87,.62,.10,2.48);
      for(const [u,v,sx,sz,h,c] of [[-.62,-3,1.08,1.15,.81,0xa28766],[5.04,-1.04,1.10,1.16,.81,0xa28766],
          [5.18,-2.05,1.21,1.13,1.32,0xa38768],[4.79,-3.16,1.81,1.20,1.26,0xb2a78e]]){
        part('wood',u,h*.5+.07,v,sx,h,sz,c,0,0,0,true);
        collide(u,v,sx,sz,.10,h);
      }
      for(const [u,v] of [[-2.715,.45],[4.05,-3.47]]){
        part('wood',u,2.03,v,.279,3.87,.246,0x6d5544,0,0,0,true);
        collide(u,v,.36,.36,.10,3.91);
      }
    }else if(isWoodshop){
      // Left: closed mill room. Right: roofed passage, with a bench and
      // sash racks outside its center. Preserve the path at both openings.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townJoineryRoof',0,0,0,1,1,1,0x48545f);
      part('townJoineryGable',0,0,0,1,1,1,0x737875);
      part('concrete',.02,.014,0,11.91,.132,9.90,0xa09280);
      {
        const [a,d]=map(.02,0);
        box(a,d,11.91,9.90,y-.052,.132,{structure:id,deck:true});
      }
      part('concrete',-3.90,.325,0,4.28,.71,9.96,0x9c9284);
      part('concrete',-3.86,2.172,0,4.14,3.684,9.91,0xb9aa94);
      collide(-3.865,0,4.36,10.10,-.059,4.69);
      for(const v of [-4.97,4.97]){
        part('wood',-3.86,3.669,v,4.24,.189,.272,0x7c5f45);
        for(const u of [-5.88,-1.773])part('wood',u,2.29,v,.24,3.42,.272,0x84664e);
      }
      part('glass',-3.80,2.104,5.16,1.609,1.612,.13,0x64777a);
      part('wood',-3.87,1.81,-5.16,1.485,2.29,.18,0x7d6651,0,0,0,true);
      for(const [u,b] of [[-1.621,4.46],[5.689,2.75]])for(const v of [-4.756,0,4.756]){
        part('wood',u,b*.5+.045,v,.326,b,.324,0x7c614b);
        part('concrete',u,.241,v,.512,.385,.487,0x8f8578,0,0,0,true);
        collide(u,v,.517,.493,0,b+.055);
      }
      part('wood',5.804,.817,0,.179,1.454,9.42,0x866850);
      collide(5.804,0,.209,9.42,0,1.55);
      part('wood',-.963,1.094,2.241,1.17,.169,2.74,0xae835e);
      part('wood',-.961,.66,2.24,1.139,.77,2.68,0x927054,0,0,0,true);
      collide(-.963,2.241,1.195,2.757,.077,1.26);
      part('wood',4.279,1.409,3.49,1.46,2.68,.22,0xa9825d,0,-.227,0);
      collide(4.279,3.24,1.56,1.35,.078,2.78);
      for(const [u,v,w,l,h] of [[-1.06,4.108,1.13,.823,.68],[4.87,-2.75,.916,.877,.743],[-.99,-2.34,1.16,1.15,.733]]){
        part('wood',u,h*.5,v,w,h,l,0xa07955,0,0,0,true);
        collide(u,v,w,l,.08,h);
      }
    }else if(isRent){
      // Closed rooms and tenants' latched stair; the ground porch is an open
      // part of the street. These deck and props follow the bespoke GLB.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townRentRoof',0,0,0,1,1,1,0x975c48);
      part('townRentGallery',0,0,0,1,1,1,0x85634b);
      part('concrete',0,.243,-1.64,14.14,.52,6.98,0x928575);
      part('wood',0,3.32,-1.64,14.13,5.76,6.98,0xb29a7d);
      part('wood',0,.095,3.50,14.33,.13,3.44,0x9c795a);
      {
        const [a,d]=map(0,3.5);
        box(a,d,14.33,3.44,y-.02,.18,{structure:id,deck:true});
      }
      collide(0,-1.64,14.19,7.16,-.035,7.65);
      for(const u of [-7.01,-3.72,-.43,2.86,5.74]){
        part('wood',u,3.326,4.55,.205,6.40,.212,0x624936);
        collide(u,4.55,.32,.33,0,6.55);
      }
      for(const u of [-5.52,-2.23,1.06,4.35]){
        for(const b of [.16,3.27]){
          part('wood',u-.446,b+1.12,1.95,1.21,2.26,.17,0x654735,0,0,0,b<1);
          part('glass',u+.795,b+1.38,1.95,.99,1.29,.15,0x7d8270,0,0,0,b<1);
        }
      }
      part('wood',-6.49,1.79,3.86,.65,.87,.156,0x4a392b);
      part('wood',-6.49,1.80,3.96,.075,.55,.03,0xc5a775);
      part('wood',-6.50,.423,2.44,1.10,.53,.59,0x8f724b,0,0,0,true);
      part('wood',.05,.59,2.27,1.48,.17,.47,0x9f7958,0,0,0,true);
      collide(6.52,3.40,1.27,3.31,0,4.22);
      collide(-6.56,2.44,.66,.59,.16,.55);
      collide(-5.93,2.38,.49,.48,.16,.38);
      collide(.05,2.27,1.48,.48,.16,.53);
    }else if(isTailor){
      // The centre alcove is accessible. The dressed window, fabric counter,
      // back door and walls are solid and don't introduce a new shop menu.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townTailorRoof',0,0,0,1,1,1,0x5f6872);
      part('townTailorBay',0,0,0,1,1,1,0x526862);
      part('townTailorAwning',0,0,0,1,1,1,0x8b5b61);
      part('townTailorSign',0,0,0,1,1,1,0xc4a069);
      part('concrete',0,2.37,-1.998,13.61,4.70,5.64,0xbba88d);
      part('concrete',-4.118,2.33,1.85,5.366,4.63,2.35,0xbba88d);
      part('concrete',4.123,2.33,1.85,5.353,4.63,2.35,0xbba88d);
      part('wood',0,4.96,4.188,3.79,1.58,.22,0x485e55);
      part('glass',.02,5.04,4.327,3.52,1.19,.095,0x68787c);
      part('wood',.02,5.00,4.409,.13,1.35,.075,0x485e55);
      part('glass',-4.09,2.516,4.52,3.90,2.52,.081,0x58615f,0,0,0,true);
      for(const u of [-6.07,-2.12])part('wood',u,2.30,4.55,.19,3.14,.20,0x405a51);
      part('wood',4.08,1.12,3.47,5.28,.19,.39,0x4e695e);
      part('glass',4.09,2.44,3.37,4.95,2.33,.11,0x5a6b68,0,0,0,true);
      part('wood',.07,1.487,.930,1.25,2.54,.177,0x4a5e53);
      part('wood',0,4.06,2.60,3.06,1.19,3.0,0x807158);
      for(const u of [-1.429,1.447]){
        part('wood',u,2.21,2.62,.23,4.33,.29,0x485e55);
        collide(u,2.62,.25,.31,0,4.31);
      }
      part('concrete',0,.074,3.284,2.78,.12,4.907,0x9e8a70);
      part('concrete',0,.036,5.62,2.92,.072,.46,0x9b886d);
      for(const [v,l,w,t] of [[5.62,.46,2.92,.072],[3.284,4.907,2.78,.134]]){
        const [a,d]=map(0,v);
        box(a,d,w,l,y-.025,t+.025,{structure:id,deck:true});
      }
      collide(0,-1.998,13.66,5.73,-.041,4.91);
      collide(-4.118,1.85,5.366,2.38,-.041,4.78);
      collide(4.123,1.85,5.353,2.38,-.041,4.78);
      collide(-4.105,3.68,5.0,1.76,-.041,3.99);
      collide(4.10,3.22,5.30,.57,-.041,3.60);
      collide(5.12,3.36,1.85,.69,.10,1.53);
    }else if(isMarketHome){
      // The entrance is an exterior stoop, not new gameplay or an interior.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townMarketHomeRoof',0,0,0,1,1,1,0x657060);
      part('townMarketHomeGables',0,0,0,1,1,1,0x68816c);
      part('concrete',-3.714,2.47,-.53,6.52,4.95,8.35,0xbaaa90);
      part('concrete',3.12,2.03,-.69,7.29,4.01,8.10,0xbaaa90);
      part('concrete',4.81,1.95,2.945,4.15,3.89,1.54,0xc0ad90);
      part('concrete',-3.714,.33,-.53,6.60,.70,8.43,0x928578);
      part('concrete',3.12,.29,-.70,7.36,.63,8.17,0x928578);
      part('concrete',4.55,6.27,-.734,.995,2.42,.972,0x9d6956);
      part('wood',4.55,7.70,-.734,.90,.17,.85,0x645143);
      part('wood',.85,1.586,3.55,1.35,2.53,.18,0xa78950);
      part('glass',-3.67,2.37,3.803,1.65,1.54,.095,0x606758);
      part('glass',4.82,2.237,3.84,1.78,1.48,.10,0x626557);
      for(const u of [-4.51,-3.03])
        part('glass',u,5.884,3.88,.865,1.23,.12,0x9b805d);
      for(const u of [-.645,2.66]){
        part('wood',u,1.86,4.782,.251,2.72,.252,0x79634a);
        collide(u,4.782,.48,.49,0,3.23);
      }
      for(const [u,v,w,l,h] of [[.981,5.659,2.45,.352,.1225],[.906,5.313,2.145,.543,.198],[.971,5.126,2.54,.62,.258],[1.021,4.233,3.54,1.475,.2945]]){
        const [a,d]=map(u,v);
        part('concrete',u,h*.47,v,w,h*.94,l,0x9f8872);
        box(a,d,w,l,y-.035,h+.035,{structure:id,deck:true});
      }
      part('wood',4.788,.161,4.680,3.67,.323,1.7,0x78634a);
      for(const u of [3.40,4.28,5.16,5.97])part('leaf',u,.417,4.64,.63,.38,1.29,0x708456,0,0,0,true);
      part('wood',-3.67,1.399,3.947,1.83,.33,.47,0x80664d,0,0,0,true);
      for(const u of [1.72,2.11,2.36])part('townTank',u,.48,4.23,.37,.36,.35,0x937759,0,0,0,true);
      collide(-3.714,-.53,6.615,8.43,-.04,4.99);
      collide(3.12,-.69,7.335,8.15,-.04,4.075);
      collide(4.81,2.96,4.21,1.61,-.04,3.99);
      collide(4.788,4.680,3.68,1.72,.003,.505);
      collide(-3.67,3.973,1.86,.49,1.20,.39);
      for(const [u,v,w,l,h] of [[1.72,4.273,.34,.35,.24],[2.11,4.177,.48,.49,.43],[2.36,4.23,.372,.369,.33]])
        collide(u,v,w,l,.292,h);
    }else if(isEastHome){
      // Front faces west at this lot. The old road stays open; the three
      // shallow treads lead to a reversible approach on a covered porch.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townEdgeHomeRoof',0,0,0,1,1,1,0x555c64);
      part('townEdgeHomeWalls',0,0,0,1,1,1,0x6d818b);
      part('wood',1.05,2.76,-1.315,10.05,3.19,8.47,0x6e818b);
      part('concrete',1.05,.58,-1.315,10.05,1.22,8.47,0x948778);
      part('wood',-5.115,1.96,-1.30,2.355,2.86,6.48,0x627480);
      part('concrete',-5.115,.54,-1.30,2.355,1.126,6.48,0x84786e);
      collide(1.05,-1.315,10.10,8.55,-.037,4.60);
      collide(-5.115,-1.30,2.40,6.53,-.032,3.49);
      for(const [u,v,w,l,h] of [[.983,6.032,10.22,.470,.101],[.983,5.577,10.27,.493,.184],[.983,5.133,10.32,.446,.264],[.981,3.92,10.39,2.02,.344]]){
        const [a,d]=map(u,v);
        part('concrete',u,h*.5-.011,v,w,h+.022,l,0xa69a87);
        box(a,d,l,w,y-.036,h+.036,{structure:id,deck:true});
      }
      part('wood',1.018,3.348,4.72,10.24,.229,.274,0x80644f);
      for(const u of [-3.965,-.84,3.061,5.984]){
        part('wood',u,2.032,4.72,.235,2.57,.235,0x8f7056);
        part('concrete',u,.551,4.72,.515,.51,.55,0x8f8175,0,0,0,true);
        collide(u,4.72,.52,.552,.326,3.02);
      }
      part('concrete',4.48,7.20,-2.19,.93,2.20,.94,0x908277);
      part('metal',4.48,8.474,-2.19,1.07,.352,.99,0xa37d5a);
      part('wood',1.54,1.707,3.108,1.60,2.63,.20,0x506578);
      collide(1.54,3.211,1.48,.367,.339,2.80);
      for(const [u,b,W,H] of [[-1.78,2.295,2.42,1.26],[4.71,2.232,1.48,1.36]])
        part('glass',u,b,3.142,W,H,.13,0xa57b58);
      part('glass',6.19,4.53,-2.42,.13,1.45,1.60,0xa67857);
      part('wood',4.737,.854,3.566,2.32,.18,.56,0x8e7257,0,0,0,true);
      collide(4.737,3.54,2.36,.64,.344,.91);
      part('townTank',-5.81,.514,2.56,.94,1.05,.94,0x78614c,0,0,0,true);
      collide(-5.81,2.56,.93,.92,0,1.031);
      part('wood',-2.63,.88,3.67,1.77,.97,.62,0x9e7955,0,0,0,true);
      collide(-2.63,3.67,1.76,.65,.343,1.08);
      for(const [u,v,w,h] of [[-.238,3.769,.56,.596],[-.721,3.644,.46,.415]]){
        part('townTank',u,.347+h*.5,v,w,h,w,0x9a735d,0,0,0,true);
        collide(u,v,w,w,.344,h);
      }
    }else if(isEastWork){
      // Open working bay and a closed adjacent store. West-facing loading
      // lip does not change the road, shops or resident routes.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townEastWorkRoof',0,0,0,1,1,1,0xa37a51);
      part('townEastWorkClerestory',0,0,0,1,1,1,0x9d764e);
      part('wood',-6.303,1.825,-.242,.229,3.52,8.67,0x8b7967);
      part('concrete',-1.987,1.845,-4.627,8.65,3.57,.285,0xa69784);
      part('concrete',4.324,1.862,-.087,4.19,3.56,9.47,0xb4a28c);
      collide(-6.304,-.242,.365,8.67,-.039,3.69);
      collide(-1.987,-4.59,8.73,.39,-.04,3.70);
      collide(4.324,-.087,4.23,9.49,-.039,3.70);
      for(const [u,v,w,l,h] of [[0,.091,12.83,9.85,.115],[-.12,5.145,12.94,.424,.064]]){
        const [a,d]=map(u,v);
        part('concrete',u,h*.5-.025,v,w,h+.05,l,0xa39682);
        box(a,d,l,w,y-.04,h+.04,{structure:id,deck:true});
      }
      part('wood',-.033,3.438,4.485,12.83,.27,.247,0x775f48);
      for(const [u,sg] of [[-6.235,-1],[2.235,1]]){
        part('wood',u,1.943,4.467,.267,3.31,.276,0x856b52);
        collide(u,4.467,.546,.579,.114,3.49);
        const j=u-sg*.26;
        part('wood',j,1.436,4.637,.44,2.61,.68,0x67705f);
        collide(j,4.60,.53,.71,.11,2.67);
      }
      for(const u of [-5.092,-2.673,-.250])part('glass',u,4.996,-2.014,2.048,.584,.106,0x777e78);
      part('glass',4.058,2.770,4.851,2.203,.777,.135,0x777b70);
      part('wood',5.555,1.514,4.848,1.362,2.587,.21,0x697460,0,0,0,true);
      collide(5.55,4.758,1.37,.32,.113,2.75);
      part('wood',-4.66,.994,2.067,2.70,.16,1.17,0xa78561);
      part('wood',-4.672,1.972,1.421,2.424,1.71,.141,0xa0835c,0,0,0,true);
      collide(-4.66,2.067,2.72,1.22,.11,2.76);
      part('wood',-4.656,1.247,-2.897,2.02,.24,.69,0x857258,0,0,0,true);
      collide(-4.656,-2.85,2.06,.80,.108,2.57);
      for(const [u,v,w,h,c] of [[3.337,4.907,.71,.61,0x847e75],[4.216,4.939,.510,.432,0x9b7457]]){
        part('townTank',u,.105+h*.5,v,w,h,w,c,0,0,0,true);
        collide(u,v,w,w,.104,h+.018);
      }
      for(const [u,v,w,l,h] of [[-5.06,-3.93,1.04,.779,.435],[-4.06,-3.46,.78,.634,.374]]){
        part('wood',u,.104+h*.5,v,w,h,l,0x967b60,0,0,0,true);
        collide(u,v,w,l,.105,h);
      }
    }else if(isEastYard){
      // East loading dock: central ramp is walkable; boxes and posts stay
      // outside its line. Nothing here changes shops, destinations or saves.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townTin',0,3.98,-.055,13.12,1.06,9.53,0x687681);
      part('townCanvas',-4.55,2.96,5.05,3.88,.65,1.03,0xa68957);
      part('townCargoRamp',0,0,0,3.50,1,1,0x9a7b55);
      part('concrete',0,.110,-.06,12.87,.430,9.49,0x90847a);
      const deck=(v,w,l,top)=>{
        const [a,d]=map(0,v);
        box(a,d,l,w,y+top-.10,.10,{structure:id,deck:true});
      };
      deck(-.06,12.87,9.43,.325);
      for(let i=0;i<8;i++){
        const t=(i+.49)/8;
        deck(6.50-1.84*t,3.39+.17*t,.248,.017+.308*t);
      }
      for(const [u,h,w] of [[-2.685,5.26,4.23],[1.95,5.37,4.84]]){
        part('wood',u,4.68,0,w,.49,1.63,0x7e634d);
        part('townTin',u,h-.14,0,w+.30,.28,1.96,0x697682);
      }
      for(const u of [-2.16,2.16]){
        part('concrete',u,.369,5.22,.58,.74,.60,0x918282);
        part('wood',u,2.28,5.22,.335,3.43,.344,0x947151);
        collide(u,5.22,.59,.61,-.03,4.01);
        part('wood',u*.876,3.48,5.22,.166,.84,.19,0x9b7754,0,0,Math.sign(u)*.67);
      }
      part('wood',-.23,3.93,5.22,5.20,.26,.32,0x947151);
      part('townTank',-2.465,3.46,5.409,.28,.15,.28,0x61544a,0,Math.PI/2);
      part('wood',-.037,3.25,4.39,12.65,.22,.25,0x725840);
      for(const [u,v,w,l,h,c] of [[4.18,-.05,4.29,8.85,3.11,0x69818d],[-6.27,-.75,.254,7.5,3.08,0x927a5e],[-2.02,-4.44,8.51,.305,3.14,0x8e775e]]){
        part('wood',u,h*.50+.325,v,w,h,l,c);
        collide(u,v,w,l,.325,h);
      }
      part('wood',3.83,1.65,4.55,3.08,2.65,.18,0x4b626e);
      collide(3.83,4.56,3.14,.23,.325,2.72);
      // A simple ochre cargo mark remains recognizable without loading the GLB.
      const code=[[-.36,.06,0,.29],[0,.29,.36,.06],[.36,.06,.36,-.32],[.36,-.32,0,-.54],
                  [0,-.54,-.36,-.32],[-.36,-.32,-.36,.06],[-.36,.06,0,-.15],[0,-.15,.36,.06],[0,-.15,0,-.54]];
      for(const [a,b,c,d] of code)
        part('wood',4.6+(a+c)*.5,1.97+(b+d)*.5,4.66,.038,Math.hypot(c-a,d-b)+.016,.034,0xcfa355,0,0,-Math.atan2(c-a,d-b),true);
      for(const z2 of [-4.29,-1.47,1.38,4.39])for(const u of [-6.20,-2.59,1.99,6.20]){
        if(z2===4.39&&u===-2.59)continue;
        collide(u,z2,.262,.28,.325,3.05);
        part('wood',u,1.83,z2,.238,3.02,.258,0x8c6a4c,0,0,0,z2!==4.39);
      }
      for(const [u,v,w,l,h,b] of [[-5.42,3.75,1.34,1.18,.97,.324],[-3.87,3.48,1.08,1.02,.82,.324],
        [-5.57,2.56,1.16,.87,1.65,.324],[-4.38,2.02,1.27,1.02,1.48,.324],
        [-3.28,-2.53,.97,.86,.78,.324],[-4.82,-3.35,1.3,1.08,.79,.324],
        [1.48,1.79,.76,1.03,1.26,.324],[1.44,-.32,.69,.84,.57,.324],[-3.78,.82,1.04,.91,.56,.324]]){
        part('wood',u,b+h*.5,v,w,h,l,h>1.0?0xa48d66:0x8c6c49,0,0,0,u>-3||v<2);
        collide(u,v,w,l,b,h);
      }
      for(const [u,v] of [[-5.67,.57],[-5.52,-.41]]){
        part('townTank',u,.82,v,.72,.99,.72,0x8c765b,0,0,0,true);
        collide(u,v,.74,.74,.325,1.0);
      }
    }else if(isEastInn){
      // The tall inn is a landmark, not a new innkeeper/shop or sleep feature.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townEastInnRoof',0,0,0,1,1,1,0x59645a);
      part('townEastInnGable',0,0,0,1,1,1,0xc7b79b);
      part('townLean',4.56,3.053,4.80,4.80,.489,1.28,0x535d55);
      part('townLean',-4.345,2.64,4.75,3.43,.37,.79,0x535d55);
      part('townTin',2.71,5.28,1.94,1.71,.81,2.02,0x637061,Q);
      part('brick',4.88,4.58,-1.86,1.05,2.42,.98,0x8c8271);
      part('metal',4.88,6.07,-1.86,.50,.52,.48,0x985e44);
      part('concrete',0,.005,-.18,13.04,.225,9.35,0x827a6c);
      part('concrete',.06,.044,4.78,13.21,.138,1.13,0x9a917e);
      for(const [u,v,w,l,h] of [[.045,-1.37,13.17,6.67,3.10],[-4.015,3.10,5.03,2.82,3.23],[4.49,2.095,4.33,.295,2.80],[6.53,3.51,.198,2.80,2.72]]){
        part('concrete',u,h*.5+.105,v,w,h,l,0xbbab91,0,0,0,u===6.53);
        collide(u,v,w,l,.107,h);
      }
      for(const [v,w,l,h] of [[-.18,13.04,9.35,.1175],[4.78,13.21,1.13,.113],[5.28,2.16,.35,.1205]]){
        const [a,d]=map(0,v);
        box(a,d,l,w,y+h-.16,.16,{structure:id,deck:true});
      }
      part('wood',-2.15,3.46,4.46,8.77,.27,.27,0x70533f);
      for(const [u,v,h] of [[-1.315,4.60,3.44],[1.704,4.60,3.44],[2.325,5.01,2.795],[6.644,5.01,2.795]]){
        part('wood',u,(h+.085)*.5,v,.265,h-.085,.270,0x816044);
        part('concrete',u,.351,v,.442,.49,.440,0x9a8d7b,0,0,0,true);
        collide(u,v,.455,.455,.102,h-.102);
      }
      part('wood',.194,2.96,4.66,3.03,.37,.19,0x785a40);
      part('wood',.194,1.38,2.24,1.46,2.45,.22,0x75543a);
      collide(.194,2.21,1.48,.385,.11,2.51);
      part('wood',.194,3.258,4.960,2.00,1.13,.165,0x537050);
      part('townInnBedSign',.194,3.258,5.050,1,1,1,0xceba83);
      part('metal',.194,4.090,4.666,2.47,.13,.76,0x5d5144,0,0,0,true);
      part('glass',1.706,2.656,5.12,.24,.34,.22,0xdd9b50);
      for(const [u,v,b,w,h] of [[-4.48,4.52,4.55,1.67,1.83],[-.64,4.23,4.55,1.45,1.37],
                                [-4.32,1.64,4.81,2.28,1.42],[2.73,4.80,2.9,1.10,.93]])
        part('glass',u,v,b,w,h,.15,0xe4b779);
      part('wood',-4.32,.938,4.99,2.62,.30,.44,0x8e6544,0,0,0,true);
      collide(-4.32,4.89,2.88,.52,.109,2.55);
      part('wood',4.404,.565,3.376,2.02,.13,.56,0x95704b,0,0,0,true);
      part('wood',4.404,.979,3.13,1.96,.20,.12,0x735137,0,0,0,true);
      collide(4.404,3.376,2.02,.66,.108,1.07);
      part('wood',5.697,.36,3.116,.72,.48,.54,0x8e674a,0,0,0,true);
      collide(5.697,3.116,.75,.55,.108,.53);
    }else if(isEastPantry){
      // Local +Z looks west toward the lane. Porch and aisle are real traversable decks.
      const deck=(u,v,width,len,top)=>{
        const [a,d]=map(u,v);
        box(a,d,len,width,y+top-.16,.16,{structure:id,deck:true});
      };
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townPantryRoof',0,0,0,1,1,1,0xa47645);
      part('townPantryTeeth',0,0,0,1,1,1,0xc2a88a);
      for(const [u,v,w,l,h] of [[-4.73,-.59,4.05,6.97,3.28],[4.74,-.50,4.0,7.08,3.28],[0,-3.57,5.43,2.33,3.41]]){
        part('concrete',u,.11+h*.50,v,w,h,l,0x9e8f7d);
        collide(u,v,w,l,.11,h);
      }
      for(const [v,w,l,h] of [[.01,13.73,10.77,.110],[5.23,7.25,.29,.164],[3.79,13.27,2.65,.268],[2.07,4.10,3.23,.273]]){
        const thickness=v===.01?.11:.128;
        part('concrete',0,h-thickness/2,v,w,thickness,l,0xa79682);
        deck(0,v,w,l,h);
      }
      part('wood',0,3.25,4.57,13.22,.24,.30,0x685143);
      part('wood',0,3.24,-.14,13.27,.48,8.2,0x51423a);
      for(const u of [-6.46,-2.411,2.48,6.47]){
        part('wood',u,1.75,4.574,.265,3.04,.274,0x6d5545);
        part('concrete',u,.576,4.574,.461,.652,.493,0x90826f,0,0,0,true);
        collide(u,4.574,.466,.495,.258,3.11);
      }
      for(const u of [-2.33,2.28])collide(u,1.41,.23,.40,.263,2.62);
      part('wood',-.14,1.52,-2.231,1.74,2.73,.21,0x715440);
      collide(-.14,-2.251,1.75,.337,.253,2.73);
      part('wood',-3.11,4.074,5.028,3.12,1.46,.123,0x496052);
      part('townPantryJar',-3.11,4.07,5.19,1,1,1,0xe3c589);
      part('townLean',4.531,2.87,3.67,3.64,.65,1.16,0x737455);
      part('wood',4.537,.72,4.05,3.54,.94,1.35,0x566752);
      collide(4.537,4.05,3.55,1.37,.259,.96);
      for(const [u,v,w,h] of [[4.455,3.16,3.18,1.81],[-4.57,3.05,2.69,1.61]])
        part('glass',u,1.96,v,w,h,.154,0x66726a);
      for(const u of [-5.60,-4.02]){
        part('wood',u,1.69,3.76,1.16,1.38,.90,0x89684c);
        collide(u-.02,4.05,1.26,1.21,.261,2.42);
        collide(u-.28,4.447,.75,.72,.263,.58);
        part('wood',u-.28,.49,4.447,.73,.46,.53,0xbb9a6f,0,0,0,true);
      }
      for(const [u,v] of [[2.506,-.23],[2.506,.59],[-2.506,-.23],[-2.506,.59],[6.32,4.93]])
        collide(u,v,.61,.61,.252,.51);
      for(let j=0;j<3;j++){
        part('wood',3.36+1.12*j,1.42,4.239,.95,.34,.78,j===2?0xb07141:0xc2a057,0,0,0,true);
        part('glass',-1.58+j*1.34,2.67,1.65,.25,.30,.25,0xffc78e,0,0,0,true);
      }
      part('brick',-5.39,4.48,-2.76,.653,2.38,.645,0x968776);
      part('metal',-5.39,5.8,-2.76,.80,.5,.80,0x644a37);
    }else if(isNorthHome){
      // A compact family home with closed private rooms, not a new interaction.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townNorthRoof',0,0,0,1,1,1,0x80584c);
      part('townNorthWalls',0,0,0,1,1,1,0xc5ad92);
      for(const [u,v,w,d,h] of [[-3.06,-.371,6.07,7.82,3.47],[2.48,-.831,5.18,6.86,3.30],
        [3.58,3.065,3.07,.37,2.70],[5.652,-.246,1.31,4.90,2.16],[6.278,2.046,.22,2.88,2.24]]){
        part('concrete',u,h*.5+.04,v,w,h,d,u>5?0x5f5144:0xb7a58d);
        collide(u,v,w,d,.04,h);
      }
      part('wood',.93,1.39,2.76,1.56,2.45,.31,0x6d5140);
      collide(.93,2.73,1.60,.35,.245,2.49);
      const deck=(u,v,w,d,h)=>{
        const [a,b]=map(u,v);
        box(a,b,w,d,y+h-.13,.13,{structure:id,deck:true});
      };
      for(const [u,v,w,d,h] of [[0,-.04,12.88,9.12,.06],[1.006,4.64,2.65,.465,.138],[1.006,3.685,2.42,1.69,.246],[1.006,4.40,2.52,.21,.280]]){
        part('concrete',u,h*.5,v,w,h,d,h<.075?0x8d8171:0xa5947f);
        deck(u,v,w,d,h);
      }
      for(const [u,v,h] of [[.018,4.121,3.23],[2.09,4.121,3.23],[2.104,3.177,3.48],[5.09,3.177,2.58],[6.31,3.177,2.10]]){
        part('wood',u,h*.5+.13,v,.23,h-.21,.25,0x655043);
        collide(u,v,.26,.27,.25,h-.25);
      }
      part('wood',1.052,3.27,4.131,2.386,.202,.213,0x6a5042);
      part('wood',-3.065,3.126,3.577,6.12,.197,.25,0x6c5342);
      for(const [b,v,w,h] of [[1.84,3.69,1.26,1.26],[4.79,3.65,1.12,1.13]]){
        part('glass',-3.148,b,v,w,h,.103,0x8a8171);
        for(const u of [-3.148-w*.5-.29,-3.148+w*.5+.29])
          part('wood',u,b,v+.073,.51,h+.03,.133,0x536d7c);
      }
      part('wood',-3.148,4.034,3.935,1.53,.25,.386,0x795345);
      part('townTank',2.79,.55,3.687,.91,.94,.91,0x745944);
      collide(2.79,3.687,.97,.97,.08,.93);
      part('wood',5.68,.66,3.27,1.24,.98,.85,0x634e3d);
      collide(5.68,3.27,1.24,.96,.18,1.65);
      for(const [u,v] of [[3.471,3.481],[5.082,3.481]])collide(u,v,.17,.17,.28,2.0);
      part('glass',.378,2.423,2.994,.18,.29,.194,0xe8ad67,0,0,0,true);
      part('wood',3.99,1.55,3.752,.72,.85,.06,0xb1ac8c,0,0,0,true);
      part('wood',4.75,1.80,3.752,.42,.67,.06,0x889b9f,0,0,0,true);
    }else if(isEastCabin){
      // Preserve the closed family interior. Only the stone stoop is walkable.
      put('town-building:'+id,x,y,z,1,1,1,0xffffff,angle);
      part('townCabinRoof',0,0,0,1,1,1,0x5a564d);
      part('townCabinCanopy',0,0,0,1,1,1,0x685c4f);
      part('concrete',0,1.756,-.56,11.59,3.22,7.51,0x8e8170);
      collide(0,-.56,11.59,7.51,0,3.39);
      const deck=(u,v,w,d,h)=>{
        const [a,b]=map(u,v);
        box(a,b,w,d,y+h-.15,.15,{structure:id,deck:true});
        part('concrete',u,h*.5,v,w,h,d,0xa0927c);
      };
      deck(0,-.56,12.01,7.82,.28);
      deck(1.27,4.78,3.16,.51,.181);
      deck(1.27,4.01,3.06,1.65,.328);
      for(const u of [-.122,2.651]){
        part('concrete',u,.454,4.187,.437,.263,.46,0x898679);
        part('wood',u,1.838,4.187,.224,2.523,.242,0x75634d);
        collide(u,4.187,.43,.46,.326,2.79);
      }
      part('wood',1.28,1.606,3.40,1.86,2.57,.20,0x627056);
      collide(1.28,3.40,1.92,.30,.310,2.65);
      for(const [u,b,ww,hh] of [[-2.995,1.97,1.40,1.42],[4.337,1.913,1.15,1.22]]){
        part('glass',u,b,3.312,ww,hh,.15,0x8e7956);
        part('wood',u,b-hh*.56,3.415,ww+.44,.145,.366,0x8f795b);
      }
      for(const u of [-4.085,-1.905])part('wood',u,1.97,3.407,.582,1.44,.13,0x687255);
      part('concrete',4.467,.49,3.77,2.47,.97,.43,0x8b8070);
      collide(4.467,3.77,2.48,.44,0,.99);
      for(const [u,v,r,h,c] of [[4.409,4.188,.347,.800,0xa97a4e],[5.261,4.205,.325,.608,0x9a5940],[4.866,4.51,.254,.457,0x838477]]){
        part('townTank',u,h*.5,v,2*r,h,2*r,c);
        collide(u,v,1.8*r,1.8*r,0,h);
      }
      part('brick',-4.39,4.79,-2.13,.87,2.04,.88,0x877c6e);
      part('concrete',-4.39,5.91,-2.13,1.02,.25,1.03,0x797366);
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
    if(isGarage||(kind==='store'&&!isOutfit&&!isWestStore&&!isEastPantry)){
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

  // The monument replaces only the central decorative kiosk and lattice mast.
  // Its southern face is visible from the unchanged z + 4 spawn/recall.
  {
    const {id,x,z,yaw}=pioneerMonument,h=W(x,z)+.11;
    const mark=(k,u,y,v,w,d,l,c)=>put('town-fallback:'+id+':'+k,x+u,h+y,z+v,w,d,l,c);
    put('town-building:'+id,x,h,z,1,1,1,0xffffff,yaw);
    mark('pioneerHornBase',0,0,0,1,1,1,0x9a8b77);
    mark('pioneerHornArch',0,0,0,1,1,1,0xa06d48);
    mark('pioneerHornSculpture',0,0,0,1,1,1,0x48362d);
    mark('metal',0,.415,3.542,1.06,.29,.104,0x967045);
    for(const s of [-1,1]){
      mark('concrete',s*2.89,.76,-.61,.79,.23,.78,0x999184);
      mark('metal',s*2.72,1.81,-.61,.45,2.00,.54,0x7e644b);
      mark('glow',s*1.17,.377,3.56,.412,.174,.09,0xffb44d);
    }
    const collider=(u,v,w,l,bottom,top,deck=false)=>
      box(x+u,z+v,w,l,h+bottom,top-bottom,{structure:id,...(deck?{deck:true}:{})});
    // Strips approximate the octagonal stonework without hidden solid corners.
    for(const [u,w,l] of [[0,3.18,7.40],[2.18,1.18,6.30],[-2.18,1.18,6.30],[3.23,.91,4.50],[-3.23,.91,4.50]])
      collider(u,0,w,l,-.10,.126,true);
    for(const [u,v,w,l] of [[0,0,3.62,6.54],[2.25,0,.88,5.16],[-2.25,0,.88,5.16],
      [2.96,0,.54,3.81],[-2.96,0,.54,3.81]])collider(u,v,w,l,.12,.643);
    // Central upright and the two supporting feet remain solid above the dais.
    collider(-.46,.12,2.74,1.95,.62,2.43);
    for(const s of [-1,1])collider(s*2.87,-.61,.65,.65,.62,1.78);
  }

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
