#!/usr/bin/env python3
"""Calamity beast and abyss drake: dedicated GLBs with authored four-tier motion."""
import json, math, random, struct, sys
from pathlib import Path
from create_grassland_boss import Glb, TAU, add, sub, mul, inv, rotate, axisq, qmul, soften, loft, plate, surface, png, unit
from create_ruins_creatures import shard
from create_forest_creatures import leg_angles
from create_snow_creatures import weight_attr

HIDE=(.131,.105,.102); PALE=(.290,.270,.250); STONE=(.122,.110,.116); EDGE=(.194,.161,.168)
BASALT=(.079,.065,.080); WEB=(.143,.075,.105); MAUVE=(.192,.111,.150)
THROAT=(.128,.082,.112); HORN=(.205,.158,.186); IRIS=(.237,.112,.266)

def material_maps(fly):
    n=256; randomizer=random.Random(8524 if fly else 17429)
    h=[];c=[]
    for j in range(n):
        r=[];p=[]
        for i in range(n):
            u=i/n*TAU;v=j/n*TAU;a=randomizer.random()-.5
            sweep=math.sin(3*u-5*v+.55*math.sin(4*u+2*v))
            vein=math.sin((13 if fly else 18)*u+9*v+1.5*math.sin(4*u-7*v))
            bands=math.cos(8*v-3*u+.21*math.sin(6*u+5*v))
            pore=max(0,1-abs(vein)*(8 if fly else 14))**1.9
            z=.56+.078*sweep+.070*bands+.096*a-.29*pore
            r.append(z);p.append(154+124*z+13*sweep-(9 if fly else 13)*pore)
        h.append(r);c.append(p)
    def cv(a):return max(0,min(255,round(a)))
    def col(i,j):
        v=c[j][i]
        return (cv(v+3),cv(v-8),cv(v+2)) if fly else (cv(v),cv(v-2),cv(v-1))
    def norm(i,j):
        return tuple(cv(127.5+127.5*v) for v in unit((
            (h[j][(i-1)%n]-h[j][(i+1)%n])*1.07,
            (h[(j-1)%n][i]-h[(j+1)%n][i])*1.07,1)))
    def rough(i,j):return (255,cv((224 if fly else 237)-46*h[j][i]),218)
    return [png(n,f) for f in (col,norm,rough)]

def wing_skin(g,root,key,bind,wrist,edge,grid,mat):
    """Root-space bind pose, force continuity at every spoke across all quality tiers."""
    node=g.node(key+'_Wing_Web',(0,0,0),root,key)
    positions=[];uv=[];faces=[];tints=[];joints=[];weights=[]
    for sector,((a,ia),(b,ib)) in enumerate(zip(edge,edge[1:])):
        indices={}
        for i in range(grid+1):
            for j in range(grid+1-i):
                p=i/grid;q=j/grid;r=1-p-q
                # Retreat between endpoints, never at an actual finger or limb join.
                line=4*p*q;curve=(.064 if sector in (0,len(edge)-2) else .22)*line
                k=p*(1-curve);l=q*(1-curve);m=1-k-l
                loc=add(mul(wrist,m),add(mul(a,k),mul(b,l)))
                fold=math.sin(math.pi*(p+q))*line
                loc=add(loc,(0,-.102*fold,-.028*fold))
                indices[i,j]=len(positions)
                positions.append(loc);uv.append(((sector+q)/(len(edge)-1),p+q))
                scar=max(0,1-abs(math.sin(11*p+7*q+2*sector))*8)*line
                factor=.72+.61*r+.24*line-.19*scar
                tints.append(tuple(v*factor for v in WEB))
                joints.append((0,ia,ib,0));weights.append((m,k,l,0.0))
        for i in range(grid):
            for j in range(grid-i):
                w,x,y=indices[i,j],indices[i+1,j],indices[i,j+1]
                faces.extend((w,x,y) if key=='L' else (w,y,x))
                if i+j+1<grid:
                    t=indices[i+1,j+1]
                    faces.extend((x,t,y) if key=='L' else (x,y,t))
    g.geo(node,[(positions,uv,faces,tints,mat)])
    p=g.data['meshes'][g.data['nodes'][node]['mesh']]['primitives'][0]
    p['attributes']['JOINTS_0']=weight_attr(g,joints,joint=True)
    p['attributes']['WEIGHTS_0']=weight_attr(g,weights)
    matrices=[]
    for _,(x,y,z) in bind:matrices.extend((1,0,0,0,0,1,0,0,0,0,1,0,-x,-y,-z,1))
    i=g.view(struct.pack('<'+'f'*len(matrices),*matrices))
    g.data['accessors'].append(dict(bufferView=i,componentType=5126,count=len(bind),type='MAT4'))
    skins=g.data.setdefault('skins',[])
    g.data['nodes'][node]['skin']=len(skins)
    skins.append(dict(joints=[i for i,p in bind],inverseBindMatrices=len(g.data['accessors'])-1,name=key+'_Abyss_Leather'))

def author(path,tier,fly,tex):
    hi=tier=='highpoly'; near=hi or tier=='4000'; far=tier=='400'
    n,k,t,j=(
      {'highpoly':(37,24,23,16),'4000':(12,7,7,3),'1500':(8,4,5,2),'400':(5,2,3,1)}
      if fly else {'highpoly':(36,24,22,17),'4000':(15,8,8,4),'1500':(9,4,6,2),'400':(5,2,4,1)}
    )[tier]
    g=Glb(tex);g.data['asset']['generator']='COLOSSUS HUNTER calamity zone creature workshop'
    hide=g.material('Black scaled hide' if fly else 'Ash-black striated hide',.016,.87)
    rock=g.material('Back-swept keratin' if fly else 'Weathered obsidian blades',.10 if fly else .25,.78 if fly else .69)
    horn=g.material('Hardened brow, nails and teeth',.041,.82)
    purple=g.material('Wine-dark neck folds',.028,.90)
    eyes=g.material('Violet irises',.016,.50,(.040,.009,.053))
    webs=g.material('Ragged wine-black leather',.012,.86)
    g.data['materials'][hide]['normalTexture']['scale']=.93
    for m,b in ((hide,.58 if fly else .66),(rock,.54 if fly else .43),(horn,.78)):
        g.data['materials'][m]['pbrMetallicRoughness']['baseColorFactor']=[b,b,b,1]
    root=g.node('Abyss_Drake_Root' if fly else 'Calamity_Beast_Root')
    o=(0,.421 if fly else .424,0)
    body=g.node('Pelvis',o,root)
    def tube(ps,rs,c,m,q=0):
        a,b=(n,k) if q>0 else (max(3,t-2),max(1,j-1)) if q<0 else (t,j)
        return loft(ps,rs,a,b,c,m,.106)
    def broad(v,a,b,c,m):
        return tube([mul(v,x) for x in (-.13,.20,.53,.85,1.08)],
            [(a*.66,a*.74),(a,a*.91),((a+b)*.54,(a+b)*.56),(b*.94,b*.88),(b*.69,b*.72)],c,m)
    def blade(p,d,w,th,c,seed):
        # Polygonal cross-sections twist slightly as each obsidian blade rises.
        pts=[p,add(p,mul(d,.30)),add(p,add(mul(d,.70),(.013*math.sin(seed),0,-.024))),add(p,d)]
        a,b=(max(5,t-3),max(3,j-2)) if hi else (max(3,t-2),max(2,j-2))
        return loft(pts,[(w,th*.84),(w*.86,th*.69),(w*.44,th*.45),(.0011,.0011)],a,b,c,rock,.171)
    g.geo(body,[tube([(0,-.024,-.422),(0,.010,-.273),(0,-.010,-.032),(0,.020,.161),(0,-.013,.299)],
       [(.072,.073),(.175,.154),(.156,.154),(.191,.166),(.093,.089)] if fly else
       [(.073,.057),(.177,.148),(.197,.160),(.213,.185),(.149,.125)],HIDE,hide,1)])
    cp=(0,.018,.126);cw=add(o,cp);chest=g.node('Shoulder_Girdle',cp,body,'shell')
    cg=[tube([(0,-.020,-.309),(0,.012,-.118),(0,.031,.057),(0,.015,.223),(0,.040,.307)],
             [(.090,.070),(.181,.128),(.206,.169),(.167,.154),(.097,.095)] if fly else
             [(.125,.103),(.218,.151),(.267,.209),(.259,.201),(.143,.127)],STONE if fly else HIDE,hide,1)]
    if not fly:
        # Tall, serrated shoulder crown, with tips ending toward the rear.
        main=[(.176,.191,.194,.299),(.088,.225,.243,.269),(-.005,.202,.233,.254),(-.093,.160,.186,.210)]
        for ix,(z,y,h,l) in enumerate(main if not far else main[:3]):
            for s in ([1 if ix%2 else -1] if far else [-1,1]):
                p=(s*(.062+.030*(ix%2)),y,z)
                d=(s*(.041+.024*(ix%2)),h*(1 if s<0 else .86),-l*(1 if s<0 else .89))
                cg.append(blade(p,d,.073-ix*.008,.050-ix*.006,STONE if ix%2 else BASALT,ix+s))
                if hi or (near and ix<2):
                    rim=add(p,(s*.046,-.040,.030))
                    cg.append(blade(rim,(s*.119,h*.53,-l*.63),.046,.031,EDGE if ix%2 else STONE,ix))
        for ix,z in enumerate([-.166,-.238,-.317,-.389,-.456] if near else [-.175,-.279,-.395] if not far else [-.193,-.365]):
            h=.101-.009*ix;p=(.017*math.sin(ix),.158-.013*ix,z)
            cg.append(blade(p,(.016,h,-.167+.009*ix),.058-.004*ix,.027,STONE,ix))
        for s in [-1,1]:
            for ix,z in enumerate([.156,.077,-.009,-.106] if hi else [.122,.008,-.108] if near else [.125,-.035] if not far else []):
                p=(s*(.195-.022*ix),.092-.011*ix,z)
                cg.append(blade(p,(s*.104,-.071,-.151),.049,.031,MAUVE if ix%2 else STONE,ix+s))
    else:
        for i,z in enumerate([.195,.109,.034,-.049,-.143,-.242] if near else [.180,.050,-.113,-.235] if not far else [.150,-.09]):
            p=(.012*math.sin(i),.129+.020*math.sin(i*.62),z)
            cg.append(blade(p,(.007,.099-.006*i,-.127),.041,.030,HORN if i<2 else STONE,i))
        for i,z in enumerate([.237,.148,.060,-.013] if near else [.229,.070] if not far else []):
            p=(0,-.105-.009*math.sin(i),z)
            cg.append(shard(p,.096-.007*i,.042,.072,max(3,t-2),max(2,j-1),THROAT,purple,31+i))
    g.geo(chest,cg)
    np=(0,.033 if fly else .064,.235 if fly else .220)
    neck=g.node('Cervicals',np,chest)
    neckgeo=[tube([(0,-.013,-.087),(0,.017,.020),(0,.084 if fly else .022,.167),(0,.116 if fly else -.013,.293)],
             [(.084,.086),(.110,.112),(.079,.096),(.046,.054)] if fly else
             [(.157,.115),(.196,.156),(.159,.135),(.101,.105)],HIDE,hide,1)]
    if fly:
        for i in range(6 if near else 3 if not far else 1):
            p=(0,-.078+.022*i,.008+.042*i)
            neckgeo.append(shard(p,.091-.007*i,.037,.058,max(3,t-2),max(2,j-1),MAUVE,purple,i+14))
            if hi or (near and i%2==0):
                q=(0,.126+.008*i,.025+.039*i)
                neckgeo.append(blade(q,(0,.056,-.099),.029,.021,STONE,i))
    else:
        for s in [-1,1]:
            for i in range(4 if near else 2 if not far else 1):
                p=(s*(.143-.016*i),-.006-.025*i,.106+i*.033)
                neckgeo.append(blade(p,(s*.040,-.105,-.132),.047,.047,EDGE if i<2 else STONE,i))
    g.geo(neck,neckgeo)
    head=g.node('Angular_Brow',(0,.116 if fly else -.018,.248 if fly else .238),neck,'head')
    skull=[tube([(0,.010,-.100),(0,.026,-.004),(0,.013,.082),(0,-.013,.218 if fly else .187),(0,-.023,.315 if fly else .273)],
        [(.057,.057),(.093,.073),(.085,.058),(.053,.024),(.013,.009)] if fly else
        [(.100,.081),(.158,.115),(.145,.095),(.093,.058),(.044,.030)],HIDE,hide,1)]
    brow=[(0,.063 if fly else .071,-.050),(0,.073 if fly else .090,.038),(0,.045 if fly else .053,.156),(0,.010 if fly else .015,.292 if fly else .253)]
    skull.append(tube(brow,[(.065,.027),(.088,.029),(.056,.020),(.014,.007)] if fly else [(.085,.038),(.103,.038),(.071,.031),(.026,.008)],STONE if fly else PALE,rock))
    for s in [-1,1]:
        x=s*(.084 if fly else .140)
        skull.append(plate((x,.029,.090),(.017,.013,.021),max(3,t-1),max(2,j-1),IRIS,eyes))
        skull.append(tube([(x*.72,.065,.138),(x*.94,.065,.053),(x*1.06,.052,-.067)],
            [(.013,.018),(.036,.033),(.028,.017)],HORN if fly else PALE,rock,-1))
        if fly:
            p=(s*.078,.075,-.034)
            skull.append(blade(p,(s*.130,.111,-.298),.043,.039,HORN,7+s))
            if not far:
                p=(s*.095,.031,-.040)
                skull.append(blade(p,(s*.147,.085,-.238),.035,.021,MAUVE,9+s))
        elif not far:
            # A folded, unhorned ear and short bone-brow forehead.
            p=(s*.113,.085,-.044)
            skull.append(tube([p,add(p,(s*.028,.053,-.039)),add(p,(s*.022,.043,-.116))],
                [(.041,.039),(.039,.028),(.002,.003)],HIDE,hide,-1))
    g.geo(head,skull)
    jaw=g.node('Hinged_Jaw',(0,-.059,.023),head)
    teeth=[tube([(0,-.003,-.066),(0,-.021,.019),(0,-.030,.103),(0,-.004,.209)],
              [(.051,.036),(.079,.037),(.066,.028),(.021,.009)] if fly else
              [(.073,.047),(.125,.053),(.103,.049),(.059,.019)],THROAT,purple)]
    for s in [-1,1]:
        for i in range(4 if near and fly else 2 if near else 1):
            p=(s*(.075-.010*i if fly else .103-.021*i),-.008,.071+.042*i)
            h=(.067 if fly else .101)-.016*i
            teeth.append(tube([p,add(p,(s*.009,.032,.005)),add(p,(-s*.009,h,-.004))],
                              [(.021,.014),(.014,.010),(.001,.002)],PALE,horn,-1))
    g.geo(jaw,teeth)
    tv=[(0,-.034,-.218),(0,-.044,-.210),(0,-.054,-.196),(0,-.036,-.173),(0,-.011,-.157),(0,.011,-.136),(0,.026,-.119),(0,.019,-.101)] if fly else [
        (0,-.062,-.223),(0,-.077,-.191),(0,-.040,-.157),(0,-.018,-.134),(0,.008,-.102),(0,.025,-.083)]
    rad=[.135,.105,.085,.063,.046,.035,.023,.016,.010] if fly else [.126,.097,.071,.046,.031,.016,.002]
    tail=[];prev=body
    for i,v in enumerate(tv):
        pivot=(0,-.038,-.333) if i==0 else tv[i-1]
        nd=g.node('Tail_'+str(i+1),pivot,prev,'tail' if i==0 else None);prev=nd;tail.append(nd)
        p=[broad(v,rad[i],rad[i+1],HIDE,hide)]
        if hi or (near and i%2==0) or (not far and i in (0,2)):
            q=add(mul(v,.39),(0,rad[i]*.53,0))
            p.append(blade(q,(.009,rad[i]*.56,-abs(v[2])*.76),rad[i]*.43,rad[i]*.34,STONE,i))
        g.geo(nd,p)
    branches=[]
    if fly:
        for s,key in [(-1,'L'),(1,'R')]:
            nd=g.node(key+'_Fork',tv[-1],prev);branches.append((s,nd))
            g.geo(nd,[tube([(0,0,.014),(s*.049,.029,-.049),(s*.116,.070,-.118),(s*.168,.057,-.193)],
                          [(.014,.015),(.017,.016),(.009,.009),(.001,.001)],HORN,rock)])
    legs=[];wings=[]
    for s,key in [(-1,'L'),(1,'R')]:
        dims=[(.125,.378,-.168,.219,.205,-.262,.216,.075,-.094)] if fly else [
            (.155,.446,.239,.231,.226,.207,.249,.066,.358),(.153,.404,-.288,.236,.228,-.190,.259,.061,-.390)]
        for i,(hx,hy,hz,kx,ky,kz,px,py,pz) in enumerate(dims):
            H=(s*hx,hy,hz);K=(s*kx,ky,kz);P=(s*px,py,pz)
            A=sub(K,H);B=sub(P,K)
            upper=g.node(f'{key}{i+1}_Femur',sub(H,o),body,'left' if s<0 else 'right')
            lower=g.node(f'{key}{i+1}_Shin',A,upper)
            paw=g.node(f'{key}{i+1}_Paw',B,lower)
            legs.append((s,i,H,P,A,B,upper,lower,paw))
            a=(.105 if fly else .146 if i==0 else .127)
            b=(.058 if fly else .097 if i==0 else .081)
            up=[broad(A,a,b,HIDE,hide)]
            lo=[broad(B,b,.035 if fly else .064,HIDE,hide)]
            if not fly:
                for i0 in range(3 if near else 2 if not far else 0):
                    p=add(mul(B,.17+i0*.258),(s*.050,.025,.036))
                    lo.append(shard(p,.073-.010*i0,.052-.005*i0,.077,max(3,t-2),max(2,j-2),EDGE if i0==0 else STONE,rock,i0+4))
                if near and i==0:
                    p=add(mul(A,.40),(s*.080,-.018,.035))
                    up.append(blade(p,(s*.048,-.107,-.117),.082,.063,STONE,7))
            g.geo(upper,up);g.geo(lower,lo)
            pawR=.101 if not fly else .072
            footH=.044 if not fly else .034
            pg=[tube([(0,.019,-.056),(0,.005,.013),(0,-.020,.104),(0,-.025,.151)],
                  [(pawR*.55,footH*.73),(pawR*.87,footH),(pawR,footH*.67),(pawR*.64,footH*.37)],HIDE,hide)]
            for q in ([0] if far else [-1,0,1] if fly or not hi else [-1.5,-.5,.5,1.5]):
                x=q*(.038 if fly else .041)
                pg.append(tube([(x,-.019,.115),(x*1.12,-.028,.161),(x*1.25,-py+.006,.202-.021*abs(q))],
                      [(.024,.018),(.016,.014),(.001,.002)],HORN if fly else PALE,horn,-1))
            g.geo(paw,pg)
        if not fly:continue
        sh=add(cw,(s*.147,.080,-.026));el=add(sh,(s*.247,.123,-.139));wr=add(el,(s*.350,.113,.111))
        shoulder=g.node(key+'_Wing_Shoulder',sub(sh,cw),chest,key)
        elbow=g.node(key+'_Wing_Elbow',sub(el,sh),shoulder)
        wrist=g.node(key+'_Wing_Wrist',sub(wr,el),elbow)
        g.geo(shoulder,[broad(sub(el,sh),.096,.057,HIDE,hide)])
        g.geo(elbow,[broad(sub(wr,el),.061,.044,STONE,rock)])
        g.geo(wrist,[tube([(s*.022,.006,-.015),(s*.014,.024,.062),(s*.048,-.016,.111)],
                         [(.040,.039),(.025,.025),(.001,.001)],HORN,horn)])
        bind=[(wrist,wr),(elbow,el),(shoulder,sh),(chest,cw)]
        edge=[(el,1)];fingers=[]
        for i,(x,y,z) in enumerate([(.759,-.019,-.162),(.702,-.081,-.493),(.579,-.127,-.740),(.287,-.156,-.835),(.015,-.166,-.794)]):
            d=(s*x,y,z);base=mul(d,.548);b=sub(d,base)
            finger=g.node(f'{key}_Digit_{i+1}',(0,0,0),wrist)
            mid=g.node(f'{key}_Phalanx_{i+1}',base,finger)
            tip=g.node(f'{key}_Finger_Tip_{i+1}',b,mid)
            g.geo(finger,[broad(base,.036-i*.003,.024-i*.002,STONE,rock)])
            g.geo(mid,[tube([(0,0,.005),mul(b,.39),add(mul(b,.78),(0,-.012,0)),b],
                           [(.027-i*.002,.020),(.018-i*.001,.017),(.010,.010),(.001,.001)],HORN,rock)])
            fingers.append((finger,mid))
            endpoint=add(wr,d);edge.append((endpoint,len(bind)));bind.append((tip,endpoint))
        edge.extend([(add(cw,(s*.126,-.012,-.322)),3),(sh,2),(el,1)])
        wing_skin(g,root,key,bind,wr,edge,14 if hi else 4 if near else 2 if not far else 1,webs)
        wings.append((s,shoulder,elbow,wrist,fingers))

    clips=[('Idle',2.89 if fly else 2.54),('Walk',1.35 if fly else 1.19),('Run',.81 if fly else .68),
           ('Attack',1.16 if fly else .98),('Hit',.24),('Death',1.18)]
    if fly:clips+= [('Flight',1.13),('Poison',1.16)]
    for name,duration in clips:
        N=max(16,round(duration*46));times=[duration*i/N for i in range(N+1)];tracks={}
        for i in range(N+1):
            u=i/N;w=TAU*u;run=name=='Run';walk=name in ('Walk','Run');flying=name=='Flight';poison=name=='Poison'
            attack=name in ('Attack','Poison')
            coil=soften(u/.38)*(1-soften((u-.41)/.18)) if attack else 0
            hit=math.sin(math.pi*u)*(1-u) if name=='Hit' else 0
            lunge=soften((u-.44)/.15)*(1-soften((u-.59)/.39)) if attack else 0
            down=soften(u/.91) if name=='Death' else 0
            y=(.030 if run else .016 if walk else .007)*math.cos(w*(2 if walk else 1))*(1-down)
            y+=.043*coil-.042*lunge-.066*hit-(.235 if fly else .260)*down
            if flying:y+=.043*math.sin(w-.48)
            yaw=(.041 if fly else .069)*math.sin(w)*(1-down)+.10*hit+.16*down
            roll=(.058 if walk else .031)*math.sin(w)*(1-down)+.17*hit+(.68 if fly else .50)*down
            pitch=(-.16 if fly else -.241)*coil+.239*lunge+.13*hit+.14*down-.068*flying
            def put(n,k,v):tracks.setdefault((n,k),[]).append(v)
            def quat(a=0,b=0,c=0):return qmul(qmul(axisq((0,0,1),c),axisq((0,1,0),b)),axisq((1,0,0),a))
            def rot(n,a=0,b=0,c=0):put(n,'rotation',quat(a,b,c))
            Q=quat(pitch,yaw,roll)
            put(body,'translation',add(o,(0,y,0)));put(body,'rotation',Q)
            rot(chest,-.035*math.cos(w)*(1-down)+.078*coil+.082*lunge,-.59*yaw,-.49*roll)
            rot(neck,-(.37 if poison else .25)*coil+.29*lunge+.19*hit+.18*down,-.37*yaw,.16*down)
            rot(head,.055*math.sin(w)*(1-down)-.19*coil+.13*lunge+.22*hit,-.22*yaw,.092*down)
            rot(jaw,.033*math.cos(w)*(1-down)+(.64 if fly else .50)*coil+(.86 if poison else .20 if fly else .024)*lunge+.21*down)
            for j0,nd in enumerate(tail):
                rot(nd,(.045 if fly else .034)*math.sin(w-.49*j0)*(1-down)+.065*coil-.029*down,
                    (.149 if fly or walk else .087)*math.cos(w-.54*j0)*(1-down)+.17*down,.081*down)
            for s,nd in branches:
                rot(nd,.051*math.sin(w+s*.3)+.08*down,s*(.112*coil+.18*down+.06*math.sin(w+s*.6)))
            for s,k0,H,F,A,B,a,b,c in legs:
                off=(.50 if s>0 else 0)+(.25 if k0==1 and not run else (0 if k0==0 else .5))
                p=(u+off)%1;stance=(.62 if fly else .57) if run else (.71 if fly else .67)
                fin=p/stance if p<stance else 1-soften((p-stance)/(1-stance))
                swing=math.sin(math.pi*(p-stance)/(1-stance))**1.32 if p>stance else 0
                dz=((.285 if run else .17)*(.5-fin) if walk else 0)+(.074*lunge if k0==0 and not poison else -.030*lunge)
                dy=(.112 if run else .072)*swing if walk else 0
                if flying or poison:
                    dy+=.156+.022*math.sin(w+s*.40);dz-=.143
                elif attack and not fly and k0==0:dy+=.064*coil
                target=(F[0]*(1+.21*down),F[1]+dy,F[2]+dz+( .070 if k0 else -.081)*down)
                local=add(o,rotate(sub(sub(target,(0,y,0)),o),inv(Q)))
                q1,q2,q3=leg_angles(H,local,A,B)
                put(a,'rotation',q1);put(b,'rotation',q2)
                put(c,'rotation',qmul(q3,axisq((1,0,0),dy*2.25+.15*down)))
            for s,shoulder,elbow,wrist,fingers in wings:
                fold=.10 if flying else .24 if poison else .73
                power=.72*math.sin(w)+.081*math.sin(2*w-.9) if flying else .055*math.sin(w)-.12*coil-.42*lunge
                rot(shoulder,.078*coil-.036*lunge,s*(-fold-.31*down),s*(power-.24*down))
                rot(elbow,-.11*coil+.08*down,s*(.29*fold+.12*down),s*(.44*math.sin(w-.57) if flying else .31*fold+.26*down))
                rot(wrist,.077*math.cos(w)*(1-down),s*(-.55*fold),s*(.28*math.sin(w-.96) if flying else .27*fold))
                for j0,(a,b) in enumerate(fingers):
                    rot(a,(.10+.031*j0)*math.sin(w-.26*j0)*(1-down)+.089*coil,s*(.052*j0*fold-.088*j0*down),s*.065*math.cos(w-.42*j0))
                    rot(b,.092*math.sin(w-.74-.21*j0)*(1-down),s*(-.069*j0*fold),s*(.026*j0*lunge+.033*down))
        g.anim(name,times,[(node,key,vals) for (node,key),vals in tracks.items()])
    g.write(path)
    print(json.dumps(dict(stem=path.stem,triangles=g.tris,joints=len(g.data['nodes']),tracks=len(g.data['animations'][0]['channels']))))

if __name__=='__main__':
    d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True)
    for stem,fly in [('calamity_beast',False),('abyss_drake',True)]:
        tex=material_maps(fly)
        for t in ['highpoly','4000','1500','400']:author(d/(stem+'_'+t+'.glb'),t,fly,tex)
