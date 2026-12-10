// Local, transient crowd simulation. Positions and chat cursors are not saved.
export const residentProfiles = {
  mechanic:{name:'ダン',role:'整備士',height:1.77,speed:1.30,stops:[[-24,-6],[-28,-34],[-18,-46],[-6,-57],[-13,-15]],lines:[
    'おかえり。外で砂をかぶったなら、乗り物を出す前に吸気口を見とけよ。',
    '工房の前に部品を置いといたら、朝にはスズメの止まり木になってた。',
    '今日はエンジンの調子がいい。こういう日は、もう一台くらい見てやってもいいな。']},
  elder:{name:'エド',role:'古参の開拓者',height:1.69,speed:.94,stops:[[-12,16],[-8,34],[10,37],[-2,58],[-27,45]],lines:[
    'この広場も昔は、雨が降るたび長靴が抜けなくなったもんだ。',
    'あんた、外に出るなら気をつけな。帰ってきたら、どんな景色だったか聞かせてくれ。',
    '朝はここで日を浴びるのが好きなんだ。工房が動き出す前は静かでな。']},
  medic:{name:'ミラ',role:'診療所の医師',height:1.67,speed:1.14,stops:[[22,-10],[20,-36],[15,-54],[32,-56],[9,-18]],lines:[
    'おかえりなさい。まず水を飲んで。話はそれからで大丈夫。',
    '診療所の戸、少し重いでしょう？ 昨日、ようやく油を差してもらったの。',
    'ひざを擦りむいたくらいなら言ってね。小さな傷ほど、みんな放っておくから。']},
  farmer:{name:'ノラ',role:'農家',height:1.65,speed:1.20,stops:[[34,22],[25,11],[57,9],[61,23],[58,48],[22,50]],lines:[
    '今朝はいい風だったよ。干してた布が、昼前にもう乾いちゃった。',
    '物資店に豆を届けてきたところ。煮るなら、先に水につけとくといいよ。',
    '町の外でも、土のにおいが変わる場所があるよ。私はそういうところが好きだね。']},
  artisan:{name:'リナ',role:'工房職人',height:1.63,speed:1.24,stops:[[-32,28],[-26,19],[-51,13],[-65,27],[-64,-4],[-34,-13]],lines:[
    'ごめん、金槌の音うるさかった？ あと一本だけ打ったら休憩するよ。',
    '工房の前の椅子、座ってごらん。ぐらついてた脚、今朝直したんだ。',
    'よその町の道具って、よく見ると持ち手の形が違うんだよ。今度見せてよね。']},
  traveller:{name:'カイル',role:'旅人',height:1.79,speed:1.25,stops:[[7,-27],[-10,-25],[-22,-2],[6,11],[20,20],[17,-18]],lines:[
    '初めてこの町に来たけど、通りに人の声がするだけでほっとするな。',
    '草原の向こうから来たんだ。遠くから灯りが見えたときは、さすがに足が速くなったよ。',
    'あんたも旅の途中か？ だったら、またどこかで会うかもしれないな。']},
};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const TAU=Math.PI*2, near=(x,z,a,b)=>Math.hypot(a-x,b-z);
const CELL=2, X=46, Z=35, W=X*2+1, N=W*(Z*2+1);
const DIR=[[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,1],[1,-1],[-1,-1]];
const ADULT_RADIUS=.52;
export const RESIDENT_STRIDE=0.95;
const angle=(a,b,t)=>{
  const yaw=a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*t;
  return Math.atan2(Math.sin(yaw),Math.cos(yaw));
};

export function createResidentLife(home, placements, floor, blocked, random=Math.random) {
  const agents=placements.map(([x,z,id],i)=>({
    id, profile:residentProfiles[id], x:home.x+x,z:home.z+z,y:floor(home.x+x,home.z+z),
    yaw:Math.atan2(-x,-z),pace:0,stride:i*.13,wait:i%3*.55,route:[],stop:-1,visited:[],cursor:0
  }));
  const grid=new Int8Array(N);
  function valid(x,z){return Math.abs(x-home.x)<=X*CELL&&Math.abs(z-home.z)<=Z*CELL&&!blocked(x,z,floor(x,z),ADULT_RADIUS);}
  function point(i){return [home.x+(i%W-X)*CELL,home.z+(Math.floor(i/W)-Z)*CELL];}
  function cell(x,z){return (clamp(Math.round((z-home.z)/CELL),-Z,Z)+Z)*W+clamp(Math.round((x-home.x)/CELL),-X,X)+X;}
  function allowed(i){if(!grid[i])grid[i]=valid(...point(i))?1:-1;return grid[i]>0;}
  function segment(x,z,x2,z2){
    const n=Math.max(1,Math.ceil(near(x,z,x2,z2)/.40));
    let y=floor(x,z);
    for(let i=1;i<=n;i++){
      const u=x+(x2-x)*i/n,v=z+(z2-z)*i/n,k=floor(u,v);
      if(Math.abs(k-y)>.23||!valid(u,v))return false;
      y=k;
    }
    return true;
  }
  function snap(x,z){
    const c=cell(x,z),gx=c%W,gz=Math.floor(c/W);
    for(let r=0;r<=3;r++){
      for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++){
        if(Math.max(Math.abs(i),Math.abs(j))!==r||gx+i<0||gx+i>=W||gz+j<0||gz+j>Z*2)continue;
        const k=(gz+j)*W+gx+i;
        if(allowed(k)&&segment(x,z,...point(k)))return k;
      }
    }
    return -1;
  }
  function route(x,z,tx,tz){
    if(!valid(tx,tz))return [];
    if(segment(x,z,tx,tz))return [[tx,tz]];
    const start=snap(x,z),goal=snap(tx,tz);
    if(start<0||goal<0)return [];
    const came=new Int32Array(N).fill(-1),queue=[start];
    came[start]=start;
    for(let i=0;i<queue.length&&came[goal]<0;i++) {
      const a=queue[i],xx=a%W,zz=Math.floor(a/W),[ax,az]=point(a);
      for(const [dx,dz] of DIR){
        const bx=xx+dx,bz=zz+dz,b=bz*W+bx;
        if(bx<0||bx>=W||bz<0||bz>Z*2||came[b]>=0||!allowed(b))continue;
        if(dx&&dz&&(!allowed(a+dx)||!allowed(a+dz*W)))continue;
        if(!segment(ax,az,...point(b)))continue;
        came[b]=a;queue.push(b);
      }
    }
    if(came[goal]<0)return [];
    const raw=[[tx,tz]];
    for(let at=goal;at!==start;at=came[at])raw.push(point(at));
    raw.push(point(start));raw.reverse();
    const cut=[];
    while(raw.length){
      const origin=cut.at(-1)??[x,z];
      let i=raw.length-1;
      while(i>0&&!segment(...origin,...raw[i]))i--;
      cut.push(raw[i]);raw.splice(0,i+1);
    }
    return cut;
  }
  function pick(a){
    const stops=a.profile.stops, seed=Math.floor(random()*stops.length);
    for(let i=0;i<stops.length;i++){
      const j=(seed+i)%stops.length,[dx,dz]=stops[j],x=home.x+dx,z=home.z+dz;
      if(a.stop===j||a.visited.slice(-2).includes(j)||near(a.x,a.z,x,z)<8)continue;
      const path=route(a.x,a.z,x,z);
      if(path.length){a.stop=j;a.visited.push(j);if(a.visited.length>5)a.visited.shift();a.route=path;return;}
    }
    if(a.visited.length)a.visited.shift();
    a.wait=.45;
  }
  function update(dt,player,partner){
    if(near(player.x,player.z,home.x,home.z)>185)return;
    for(const a of agents){
      let goalX,goalZ,pace=0;
      if(a.id===partner){
        goalX=player.x;goalZ=player.z;
      }else{
        a.wait=Math.max(0,a.wait-dt);
        if(!a.wait&&!a.route.length)pick(a);
        const target=a.route[0];
        if(target){
          goalX=target[0];goalZ=target[1];
          const d=near(a.x,a.z,goalX,goalZ), heading=d>0?Math.atan2(goalX-a.x,goalZ-a.z):a.yaw;
          const brake=a.route.length===1?Math.min(1,d*.95+.15):1;
          const turn=clamp(1-Math.abs(Math.atan2(Math.sin(heading-a.yaw),Math.cos(heading-a.yaw)))/1.55,.15,1);
          const speed=a.profile.speed*brake*turn;
          let step=Math.min(d,speed*dt);
          const advance=(q)=>[a.x+Math.sin(heading)*q,a.z+Math.cos(heading)*q];
          if(step>0){
            const [nx,nz]=advance(step);
            const nearPerson=agents.some(b=>a!==b&&near(nx,nz,b.x,b.z)<.83&&near(nx,nz,b.x,b.z)<near(a.x,a.z,b.x,b.z)) ||
              (near(nx,nz,player.x,player.z)<.80&&near(nx,nz,player.x,player.z)<near(a.x,a.z,player.x,player.z));
            if(nearPerson||!valid(nx,nz)){
              step=0;a.wait=.3+random()*.6;
              a.route=[]; // Give the other person space; pick a new destination after yielding.
            }else{
              a.x=nx;a.z=nz;a.y=floor(nx,nz);pace=step/dt;
            }
          }
          if(a.route[0]===target&&d-step<.035){
            a.route.shift();
            if(!a.route.length)a.wait=1.2+random()*3.6;
          }
        }
      }
      if(goalX!==undefined&&near(a.x,a.z,goalX,goalZ)>.03){
        a.yaw=angle(a.yaw,Math.atan2(goalX-a.x,goalZ-a.z),Math.min(1,dt*6));
      }
      a.pace+= (pace-a.pace)*Math.min(1,dt*10);
      a.stride=(a.stride+pace*dt/RESIDENT_STRIDE)%1;
    }
  }
  function target(player,look,occluded,max=3.6) {
    let best, score=-Infinity;
    for(const a of agents){
      const x=a.x-player[0],y=a.y+a.profile.height*.79-player[1],z=a.z-player[2];
      const d=Math.hypot(x,y,z), dot=(x*look[0]+y*look[1]+z*look[2])/Math.max(.01,d);
      if(d>max||d<.20||dot<.85||occluded(player,[a.x,a.y+a.profile.height*.79,a.z]))continue;
      const s=dot-d*.045;
      if(s>score){best=a;score=s;}
    }
    return best;
  }
  function speak(a){return a.profile.lines[a.cursor++%a.profile.lines.length];}
  return {agents,update,target,speak,route,valid};
}
