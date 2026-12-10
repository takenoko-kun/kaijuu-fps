#!/usr/bin/env python3
"""Snowfield beast and frostwing wyvern: shared animation tracks across all LODs."""
import json,math,random,struct,sys
from pathlib import Path
from create_grassland_boss import Glb,TAU,add,sub,mul,inv,rotate,axisq,qmul,soften,loft,plate,png,unit
from create_ruins_creatures import shard
from create_forest_creatures import leg_angles

FUR=(.555,.557,.531);WHITE=(.672,.710,.696);UNDER=(.302,.324,.318)
ICE=(.245,.405,.483);GLACIER=(.117,.243,.357);BONE=(.335,.488,.523)
DARK=(.072,.091,.108); IRIS=(.396,.225,.088)

def textures(fly):
    n=256;rng=random.Random(12004 if fly else 11105)
    relief=[];colors=[]
    for y in range(n):
        g=[];s=[]
        for x in range(n):
            a=x/n*TAU;b=y/n*TAU;r=rng.random()-.5
            if fly:
                ridge=abs(math.sin(8*a+5*b+1.1*math.sin(2*a+7*b)))
                layer=math.cos(3*a-4*b+.31*math.sin(13*a))
                h=.46+.104*layer-.21*max(0,1-13*ridge)+.087*r
                c=180+77*h+8.5*layer+13*r
            else:
                bristle=math.sin(26*a+1.5*math.sin(3*b)+.48*math.sin(7*b+5*a))
                broad=math.sin(8*a+6*b+1.7*math.sin(2*a-5*b))
                h=.52+.094*bristle*.50+.058*broad+.07*r
                c=154+102*h+13*broad+12*r
            g.append(h);s.append(c)
        relief.append(g);colors.append(s)
    def clamp(v):return round(max(0,min(255,v)))
    def rgb(x,y):
        c=colors[y][x]
        return (clamp(c-16),clamp(c+3),clamp(c+14)) if fly else (clamp(c+4),clamp(c+2),clamp(c-4))
    def normal(x,y):
        u=unit(((relief[y][(x-1)%n]-relief[y][(x+1)%n]),(relief[(y-1)%n][x]-relief[(y+1)%n][x]),1))
        return tuple(clamp(127.5+v*127.5) for v in u)
    def mr(x,y):return (255,clamp((180 if fly else 235) + 28*(1-relief[y][x])),184)
    return [png(n,f) for f in (rgb,normal,mr)]

def limb(v,r,w,n,k,c,m):
    return loft([mul(v,f) for f in (-.07,.18,.48,.79,1.09)],
        [(r*.72,r*.78),(r,r*.92),((r+w)*.56,(r+w)*.50),(w*.99,w*.89),(w*.76,w*.69)],n,k,c,m,.102)

def weight_attr(g,rows,n=4,joint=False):
    flat=[v for row in rows for v in row]
    i=g.view(struct.pack('<'+str(len(flat))+('H' if joint else 'f'),*flat),34962)
    g.data['accessors'].append(dict(bufferView=i,componentType=5123 if joint else 5126,count=len(rows),type='VEC'+str(n)))
    return len(g.data['accessors'])-1

def membrane(g,root,key,records,wrist,edge,grid,mat):
    """One skinned wing web. Interpolate corner joints, retaining bonded seams at any LOD."""
    node=g.node(key+'_Wing_Web',(0,0,0),root,key)
    pos=[];uv=[];cols=[];faces=[];joints=[];weights=[]
    W,jw=wrist
    for k,((A,ja),(B,jb)) in enumerate(zip(edge,edge[1:])):
        ix={}
        for x in range(grid+1):
            for y in range(grid+1-x):
                a=x/grid;b=y/grid;ww=1-a-b
                scallop=.32*4*a*b*(1-ww) if k>0 else .025*a*b
                aa=a*(1-scallop);bb=b*(1-scallop)
                p=add(mul(W,1-aa-bb),add(mul(A,aa),mul(B,bb)))
                p=add(p,(0,-.084*math.sin(math.pi*a)*math.sin(math.pi*b),0))
                ix[x,y]=len(pos)
                pos.append(p);uv.append(((k+a)/(len(edge)-1),.12+.85*b))
                c=.68+.19*math.cos((a-b)*4)+.23*(ww**2)+.16*(a+b)**6
                cols.append(tuple(min(1,v*c) for v in ICE))
                joints.append((jw,ja,jb,0));weights.append((1-aa-bb,aa,bb,0))
        for x in range(grid):
            for y in range(grid-x):
                p=ix[x,y]; q=ix[x+1,y]; r=ix[x,y+1]
                faces.extend([p,q,r] if key=='L' else [p,r,q])
                if x+y+1<grid:
                    z=ix[x+1,y+1]
                    faces.extend([q,z,r] if key=='L' else [q,r,z])
    g.geo(node,[(pos,uv,faces,cols,mat)])
    p=g.data['meshes'][g.data['nodes'][node]['mesh']]['primitives'][0]
    p['attributes']['JOINTS_0']=weight_attr(g,joints,joint=True)
    p['attributes']['WEIGHTS_0']=weight_attr(g,weights)
    # The wing mesh is expressed in root-space; inverse bind is the inverse of each bind translation.
    xyz=[]
    for nd,t in records:
        x,y,z=t
        xyz.extend((1,0,0,0,0,1,0,0,0,0,1,0,-x,-y,-z,1))
    mat4=g.view(struct.pack('<'+'f'*len(xyz),*xyz))
    g.data['accessors'].append(dict(bufferView=mat4,componentType=5126,count=len(records),type='MAT4'))
    sk=g.data.setdefault('skins',[])
    g.data['nodes'][node]['skin']=len(sk)
    sk.append(dict(joints=[nd for nd,_ in records],inverseBindMatrices=len(g.data['accessors'])-1,name=key+'_Frostwing'))

def author(path,tier,fly,tex):
    hi=tier=='highpoly'; near=hi or tier=='4000';far=tier=='400'
    n,k,t,j={'highpoly':(34,22,23,16),'4000':(14,8,9,4),'1500':(10,6,6,3),'400':(5,2,3,2)}[tier]
    if fly:
        n,k,t,j={'highpoly':(34,22,23,16),'4000':(11,7,8,4),'1500':(8,5,5,3),'400':(5,2,3,1)}[tier]
    g=Glb(tex);g.data['asset']['generator']='COLOSSUS HUNTER alpine creature workshop'
    hide=g.material('Frosted wyvern scales' if fly else 'Matted snow wool',.01,.91)
    armor=g.material('Layered cloudy glacier ice',.04,.59)
    nail=g.material('Paw pads and prongs',.04,.83)
    pupil=g.material('Iris',.01,.57,(.08,.132,.15) if fly else (.16,.043,.002))
    wing=g.material('Thin frost-scarred membrane',.01,.87)
    root=g.node('Frostwing_Root' if fly else 'Snowfield_Beast_Root')
    origin=(0,.377 if fly else .488,0)
    body=g.node('Pelvis',origin,root)
    torso=[loft([(0,0,-.339),(0,.008,-.211),(0,.018,-.034),(0,.025,.162),(0,.026,.280)],
       [(.038,.045),(.137,.122),(.169,.153),(.158,.155),(.092,.085)] if fly else
       [(.081,.072),(.218,.178),(.266,.209),(.242,.219),(.151,.141)],
       n,k,GLACIER if fly else FUR,hide,.08 if fly else .135)]
    g.geo(body,torso)
    chestp=(0,.057,.143);cx=add(origin,chestp)
    chest=g.node('Shoulder_Girdle',chestp,body,'shell')
    back=[loft([(0,-.022,-.219),(0,.018,-.085),(0,.029,.052),(0,.048,.155),(0,.024,.261)],
               [(.08,.071),(.176,.135),(.154,.173),(.112,.132),(.073,.082)] if fly else
               [(.147,.127),(.241,.208),(.278,.263),(.228,.237),(.151,.175)],
               n,k,GLACIER if fly else WHITE,hide,.107 if fly else .20)]
    for idx,z in enumerate([.169,.075,-.019,-.133,-.236] if near else [.127,-.012,-.159] if not far else [.083,-.119]):
        for s in ([0] if far and fly else [-1,1]):
            p=(s*(.083 if fly else .125),(.150 if fly else .212)-.16*abs(z-.085),z)
            w=(.038 if fly else .089)-idx*.002
            back.append(shard(p,w,.061 if fly else .083,.088,max(3,t-2),max(1,j-1),ICE if fly else BONE,armor,idx+s))
            if near:
                q=add(p,(s*.059,-.019,.039))
                back.append(loft([q,add(q,(s*.037,.044,-.050)),add(q,(s*.082,.067,-.134))],
                                 [(w*.63,w*.60),(w*.48,w*.30),(.003,.003)],max(3,t-2),max(1,j-2),BONE,armor,.073))
    if not fly:
        # Fur hangs in coherent swept locks, not disconnected balls.
        for s in [-1,1]:
            for i in range(9 if hi else 4 if near else 2 if not far else 1):
                z=.218-.053*i
                p=(s*(.181+.030*math.sin(i)),.123-.017*(i%3),z)
                for scale in ([1,.73] if hi else [1]):
                    back.append(loft([p,add(p,(s*.051,-.039,-.054)),add(p,(s*.076,-.135,-.113)),add(p,(s*.062,-.197,-.150))],
                                [(.038*scale,.054*scale),(.045*scale,.043*scale),(.024*scale,.030*scale),(.001,.002)],
                                max(3,t-2),max(1,j-2),WHITE if i%2==0 else FUR,hide,.12))
    g.geo(chest,back)
    neckp=(0,.064,.225);neck=g.node('Neck',neckp,chest)
    g.geo(neck,[loft([(0,-.036,-.078),(0,.025,0),(0,.057,.133),(0,.036 if fly else -.034,.221)],
           [(.076,.083),(.106,.105),(.094,.083),(.071,.063)] if fly else [(.137,.146),(.181,.170),(.154,.136),(.109,.119)],
           n,k,ICE if fly else FUR,hide,.10 if fly else .15)])
    headp=(0,.05,.164);head=g.node('Brow_and_Snout',headp,neck,'head')
    skull=[loft([(0,.008,-.080),(0,.030,-.008),(0,.013,.089),(0,-.024,.203),(0,-.014,.271 if fly else .230)],
      [(.069,.063),(.114,.087),(.096,.067),(.055,.036),(.020,.022)] if fly else
      [(.095,.079),(.165,.103),(.126,.082),(.075,.048),(.051,.038)],n,k,ICE if fly else FUR,hide,.108)]
    for s in [-1,1]:
        x=s*(.101 if fly else .133)
        skull.append(plate((x,.035,.053),(.021,.016,.024),max(4,t-2),max(2,j-1),ICE if fly else IRIS,pupil))
        skull.append(shard((x*.87,.062,.045),.041,.020,.054,max(3,t-1),max(1,j-1),BONE if fly else UNDER,hide,6+s))
        if fly:
            skull.append(loft([(s*.072,.035,-.039),(s*.097,.106,-.103),(s*.141,.142,-.206),(s*.168,.117,-.272)],
                         [(.041,.040),(.033,.034),(.019,.018),(.001,.001)],max(4,t),max(2,j),BONE,armor,.12))
        else:
            skull.append(plate((s*.119,.099,-.032),(.062,.067,.042),max(4,t),max(2,j),FUR,hide,1))
            if not far:skull.append(plate((s*.130,.108,-.007),(.039,.043,.022),max(3,t-2),max(1,j-1),UNDER,hide))
    skull.append(plate((0,-.016,.228 if fly else .209),(.037 if fly else .064,.026,.031),max(4,t-1),max(2,j-1),DARK,nail))
    g.geo(head,skull)
    jaw=g.node('Hinged_Jaw',(0,-.048,.009),head)
    jp=[loft([(0,.008,-.042),(0,-.018,.059),(0,-.027,.145),(0,-.013,.235 if fly else .195)],
       [(.069,.041),(.091,.044),(.064,.033),(.027,.012)] if fly else [(.102,.058),(.102,.049),(.085,.049),(.050,.032)],
       t,j,GLACIER if fly else UNDER,hide,.074)]
    for s in [-1,1]:
        for i in range(4 if near and fly else 2 if near else int(not far)):
            p=(s*(.078-.012*i),-.010,.083+i*.037)
            jp.append(loft([p,add(p,(s*.003,.033,.006)),add(p,(-s*.011,.059-i*.004,.006))],
                  [(.015,.009),(.012,.007),(.001,.001)],max(3,t-4),max(1,j-2),WHITE,nail))
    g.geo(jaw,jp)

    tails=[];prev=body
    tailvec=[(0,-.042,-.230),(0,-.044,-.205),(0,-.028,-.183),(0,.012,-.154),(0,.042,-.125),(0,.053,-.097)] if fly else [(0,-.070,-.158),(0,-.041,-.101)]
    rad=[.094,.077,.057,.040,.021,.010,.001] if fly else [.102,.060,.005]
    for i,v in enumerate(tailvec):
        nd=g.node('Tail_'+str(i+1),(0,-.030,-.257) if i==0 else tailvec[i-1],prev,'tail' if i==0 else None)
        tails.append(nd);prev=nd
        a,b=rad[i:i+2]
        geo=[loft([mul(v,z) for z in [-.14,.15,.59,1.09]],[(a*.89,a*.72),(a,a*.75),((a+b)*.55,(a+b)*.49),(b,b*.87)],
           max(3,t),max(1,j),ICE if fly else FUR,hide,.085)]
        if fly and (i in (2,4,5) if near else i==5):
            p=mul(v,.52)
            geo.append(loft([p,add(p,(0,.046,-.035)),add(p,(.009,.077,-.083))],[(a*.55,a*.68),(a*.40,a*.33),(.001,.001)],
                       max(3,t-3),max(1,j-2),BONE,armor,.089))
        g.geo(nd,geo)
    legs=[];wings=[]
    for s,key in [(-1,'L'),(1,'R')]:
        joints=[(.120,.360,-.108,.243,.190,-.119,.232,.084,.031)] if fly else [
            (.172,.485,.194,.297,.251,.226,.296,.094,.353),(.174,.459,-.191,.295,.239,-.186,.305,.094,-.084)]
        for i,(hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate(joints):
            H=(s*hx,hy,hz);K=(s*kx,ky,kz);F=(s*fx,fy,fz);A=sub(K,H);B=sub(F,K)
            a=g.node(key+str(i+1)+'_Femur',sub(H,origin),body,'left' if s<0 else 'right')
            b=g.node(key+str(i+1)+'_Shin',A,a);c=g.node(key+str(i+1)+'_Paw',B,b)
            legs.append((s,i,H,F,A,B,a,b,c))
            fur=ICE if fly else FUR
            g.geo(a,[limb(A,(.092 if fly else .145),(.052 if fly else .094),t,j,fur,hide)])
            g.geo(b,[limb(B,(.053 if fly else .089),(.032 if fly else .079),t,j,fur,hide)])
            q=[loft([(0,.021,-.034),(0,-.006,.026),(0,-.034,.113),(0,-.041,.166)],
                     [(.037,.035),(.048,.030),(.065,.027),(.032,.015)] if fly else
                     [(.067,.052),(.085,.050),(.094,.055),(.067,.037)],
                     max(4,t),max(2,j),fur,hide,.086)]
            for n1 in ([0] if far else [-1,0,1] if not hi else [-1.5,-.5,.5,1.5]):
                dx=n1*(.031 if fly else .048)
                q.append(loft([(dx,-.030,.133),(dx*1.10,-.048,.191),(dx*1.23,-.082,.227-abs(dx)*.23)],
                           [(.023,.021),(.016,.014),(.002,.001)],max(3,t-3),max(1,j-2),DARK,nail))
            g.geo(c,q)
        if not fly:continue
        shoulder=add(cx,(s*.117,.096,.016));elbow=add(shoulder,(s*.274,.178,-.118));wrist=add(elbow,(s*.266,.102,.088))
        sknode=g.node(key+'_Wing_Shoulder',sub(shoulder,cx),chest,key)
        enode=g.node(key+'_Wing_Elbow',sub(elbow,shoulder),sknode)
        wnode=g.node(key+'_Wing_Wrist',sub(wrist,elbow),enode)
        g.geo(sknode,[limb(sub(elbow,shoulder),.057,.038,t,j,GLACIER,hide)])
        g.geo(enode,[limb(sub(wrist,elbow),.041,.025,t,j,ICE,armor)])
        g.geo(wnode,[plate((0,0,0),(.044,.038,.045),max(3,t),max(2,j),BONE,armor)])
        frame=[(wnode,wrist),(enode,elbow),(chest,cx)]
        # The wing's trailing edge closes back to the torso; 4 independently
        # driven outer finger joints carry the membrane around the wrist.
        edge=[(elbow,1)]
        digits=[]
        specs=[(.565,-.018,.033),(.501,-.124,-.391),(.283,-.164,-.567),(.001,-.177,-.600)]
        for ii,(xx,yy,zz) in enumerate(specs):
            D=(s*xx,yy,zz);tippos=add(wrist,D);base=mul(D,.476)
            fn=g.node(key+'_Wing_Digit_'+str(ii+1),(0,0,0),wnode)
            seg=g.node(key+'_Wing_Phalanx_'+str(ii+1),base,fn)
            endpoint=g.node(key+'_Wing_tip_'+str(ii+1),sub(D,base),seg)
            digits.append((fn,seg))
            g.geo(fn,[limb(base,.026-ii*.002,.017,t,j,ICE,armor)])
            g.geo(seg,[loft([(0,0,0),mul(sub(D,base),.45),mul(sub(D,base),.80),sub(D,base)],
                            [(.018,.017),(.015,.015),(.011,.010),(.001,.001)],max(3,t),max(1,j),BONE,armor,.088)])
            edge.append((tippos,len(frame)));frame.append((endpoint,tippos))
        edge.append((add(cx,(s*.109,.007,-.193)),2))
        membrane(g,root,key,frame,(wrist,0),edge,13 if hi else 3 if near else 2 if not far else 1,wing)
        wings.append((s,sknode,enode,wnode,digits))

    clips=[('Idle',2.18),('Walk',1.22),('Run',.73),('Attack',1.08),('Hit',.23),('Death',1.10)]
    if fly:clips.extend([('Flight',.86),('Poison',1.10)])
    for name,duration in clips:
        steps=max(16,round(duration*46));times=[duration*i/steps for i in range(steps+1)];tracks={}
        for i in range(steps+1):
            u=i/steps;w=TAU*u;walk=name in ('Walk','Run');run=name=='Run'
            flight=name=='Flight';poison=name=='Poison';atk=name in ('Attack','Poison')
            pre=soften(u/.36)*(1-soften((u-.38)/.21)) if atk else 0
            strike=soften((u-.43)/.16)*(1-soften((u-.60)/.35)) if atk else 0
            hit=math.sin(math.pi*u)*(1-u) if name=='Hit' else 0
            die=soften(u/.86) if name=='Death' else 0
            y=(.021 if run else .014 if walk else .008)*math.cos(w*(2 if walk else 1))*(1-die)
            y+=.059*pre-.052*strike-.080*hit-(.267 if fly else .337)*die
            if flight:y+=.033*math.sin(w+.37)
            yaw=(.096 if walk else .039)*math.sin(w)*(1-die)+.06*hit+.16*die
            roll=(.074 if walk else .031)*math.sin(w)*(1-die)+.19*hit+(.81 if fly else .46)*die
            pitch=-.19*pre+.23*strike+.17*hit+.18*die-.09*int(flight)
            def put(nd,ch,v):tracks.setdefault((nd,ch),[]).append(v)
            def quat(a=0,b=0,c=0):return qmul(qmul(axisq((0,0,1),c),axisq((0,1,0),b)),axisq((1,0,0),a))
            def rot(nd,a=0,b=0,c=0):put(nd,'rotation',quat(a,b,c))
            q=quat(pitch,yaw,roll)
            put(body,'translation',add(origin,(0,y,0)));put(body,'rotation',q)
            rot(chest,-.061*math.cos(w)*(1-die)+.051*pre+.12*strike,-.84*yaw,-.45*roll)
            rot(neck,-(.39 if poison else .21)*pre+.33*strike+.22*hit+.14*die,-.25*yaw,.19*die)
            rot(head,.083*math.cos(w)*(1-die)-.19*pre+.24*strike,-.22*yaw,-.12*hit+.17*die)
            rot(jaw,.037*math.sin(w)*(1-die)+(.94 if fly else .64)*pre+.27*strike+.31*die)
            for a,nd in enumerate(tails):
                rot(nd,(.061 if fly else .035)*math.sin(w-a*.63)*(1-die)-.064*pre+.041*die,
                    (.148 if fly or walk else .060)*math.cos(w-a*.65)*(1-die)+.18*die,.071*die)
            for s,j0,H,F,A,B,nd1,nd2,nd3 in legs:
                step=(u+(.5 if s>0 else 0)+(.24 if walk and not run and j0==1 else .5 if j0==1 else 0))%1
                stance=.60 if run else .68
                front=step/stance if step<=stance else 1-soften((step-stance)/(1-stance))
                lift=0 if step<=stance else math.sin(math.pi*(step-stance)/(1-stance))**1.27
                z=F[2]+((.30 if run else .16)*(.5-front) if walk else 0)+.12*strike*int(j0==0 and not poison)
                dy=lift*(.114 if run else .062) if walk else 0
                if fly and (flight or poison):
                    dy+=.143+.021*math.sin(w);z-=.175
                dst=(F[0]*(1+.28*die),F[1]+dy,z-(.14 if fly else .09)*die)
                local=add(origin,rotate(sub(sub(dst,(0,y,0)),origin),inv(q)))
                r1,r2,r3=leg_angles(H,local,A,B)
                put(nd1,'rotation',r1);put(nd2,'rotation',r2);put(nd3,'rotation',qmul(r3,axisq((1,0,0),dy*2.2+.15*die)))
            for s,sh,el,wr,digits in wings:
                off=(.76*math.sin(w) if flight else .07*math.sin(w)+.28*pre-.49*strike)
                fold=0.10 if flight else .66 if not poison else .22
                rot(sh,.15*pre-.11*strike,s*(-fold-.30*die),s*(off-.27*die))
                rot(el,-.17*pre+.07*die,s*(.33*fold+.12*die),s*(.46*math.sin(w-.66) if flight else .39*fold+.19*die))
                rot(wr,.05*math.sin(w)*(1-die),s*(-.52*fold),s*(.31*math.sin(w-1.07) if flight else .23*fold))
                for ii,(a,b) in enumerate(digits):
                    rot(a,(.079+.038*ii)*math.sin(w-.24*ii)*(1-die)+.11*pre,s*(.065*ii*fold-.09*ii*die),s*.05*math.cos(w-.42*ii))
                    rot(b,.081*math.sin(w-.70-.19*ii)*(1-die),s*(-.063*ii*fold),s*(.032*ii*strike+.042*die))
        g.anim(name,times,[(n,ch,v) for (n,ch),v in tracks.items()])
    g.write(path)
    print(json.dumps(dict(stem=path.stem,triangles=g.tris,joints=len(g.data['nodes']),tracks=len(g.data['animations'][0]['channels']))))

if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
    for stem,fly in [('snowfield_beast',False),('frostwing_wyvern',True)]:
        tex=textures(fly)
        for tier in ['highpoly','4000','1500','400']:
            author(dest/(stem+'_'+tier+'.glb'),tier,fly,tex)
