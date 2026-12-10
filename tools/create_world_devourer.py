#!/usr/bin/env python3
"""The mythic World Devourer: carved basalt scales over a six-limbed dragon."""
import json
import math
from pathlib import Path
import random
import sys
from create_city_desert_bosses import Bench
from create_forest_creatures import leg_angles
from create_glacial_volcanic_dragons import bind_skin
from create_grassland_boss import TAU, add, sub, mul, mix, unit, rotate, inv, axisq, qmul, soften, png, surface, cross, path_pos

def maps():
    n=352
    rng=random.Random(301000)
    hs=[];rgb=[];em=[]
    for y in range(n):
        hr=[];cr=[];er=[]
        for x in range(n):
            a,b=x/n*TAU,y/n*TAU
            curl=1.40*math.sin(a+3*b)+.52*math.sin(7*a-6*b)
            primary=math.sin(17*b+5*a+curl)
            thin=math.exp(-abs(primary)*23)
            fork=max(0,1-abs(math.sin(12*a-9*b+1.45*curl))*16)**2
            broad=math.cos(3*a+b+math.sin(2*b))*math.sin(7*b-2*a)
            lamina=.083*math.tanh(primary*3)+.041*math.sin(27*a-7*b+curl)
            grit=(rng.random()-.5)*.075
            h=.65+.142*broad+lamina+grit-.27*thin-.16*fork
            v=121+142*h-26*thin
            ash=max(0,broad+.12)
            hr.append(h);cr.append((v+22*ash-4*fork,v+14*ash-3*thin,v+8+11*fork))
            f=min(1,thin**1.7*max(0,.55*broad+.19)*.48)
            er.append((int(164*f),int(73*f),int(236*f)))
        hs.append(hr);rgb.append(cr);em.append(er)
    def c(v):return round(max(0,min(255,v)))
    def normal(x,y):
        v=unit(((hs[y][(x-1)%n]-hs[y][(x+1)%n])*1.15,(hs[(y-1)%n][x]-hs[(y+1)%n][x])*1.15,1))
        return tuple(c((t+1)*127.5) for t in v)
    return [png(n,f) for f in (lambda x,y:tuple(c(v) for v in rgb[y][x]),normal,
        lambda x,y:(255,c(248-75*hs[y][x]),c(142+72*hs[y][x])),lambda x,y:em[y][x])]

def skin_panel(g,b,root,side,records,rays,subdiv,material):
    points=[];uv=[];indices=[];colors=[];joints=[];weights=[]
    for n,((a0,a1),(b0,b1)) in enumerate(zip(rays,rays[1:])):
        base=len(points)
        for j in range(subdiv+1):
            v=j/subdiv
            for i in range(subdiv+1):
                u=i/subdiv
                # Pin strip boundaries along the animated fingers. Between the bones,
                # the trailing edge pulls in and the stressed cloth sags.
                mid=math.sin(u*math.pi)
                pulled=v*(1-(.10+.069*n)*mid**1.55*v**3.2)
                if pulled<.5:
                    js=(0,a0,0,b0);w=pulled*2
                else:
                    js=(a0,a1,b0,b1);w=pulled*2-1
                ws=((1-u)*(1-w),(1-u)*w,u*(1-w),u*w)
                p=(0,0,0)
                for jid,bias in zip(js,ws): p=add(p,mul(records[jid][1],bias))
                sag=mid*math.sin(math.pi*v)
                p=add(p,(0,-(.071+.009*n)*sag,sag*.024))
                points.append(p);joints.append(js);weights.append(ws);uv.append(((u+n)/(len(rays)-1),v))
                fibers=max(0,1-abs(math.sin(35*v+4*u+1.52*math.sin(2*math.pi*u+n)))*10)
                vein=max(0,1-abs(math.sin(13*v+6.5*u+n*.44))*18)
                fac=.74+.21*v+.21*(abs(2*u-1)**4)-.23*fibers-.25*vein
                colors.append((fac*(.291+.102*v*v),fac*(.248+.086*v*v),fac*(.363+.157*v*v)))
        for j in range(subdiv):
            for i in range(subdiv):
                a=base+j*(subdiv+1)+i;x=a+1;y=a+subdiv+1;z=y+1
                if j: indices.extend((a,x,y) if side=='L' else (a,y,x))
                indices.extend((x,z,y) if side=='L' else (x,y,z))
    nd=g.node(side+'_Wing_Web',(0,0,0),root,'wingL' if side=='L' else 'wingR')
    g.geo(nd,[(points,uv,indices,colors,material)])
    bind_skin(g,nd,records,joints,weights,side+'_Scalloped_Dermis')

def palette(b):
    g=b.g; g.data['asset']['generator']='COLOSSUS HUNTER: World Devourer authoring'
    names=['Obsidian laminated carapace','Worn mineral ledges','Soot-black scale leather',
           'Weathered ivory and talons','Lilac eye','Mantle light beneath fractured armor']
    fac=[(.37,.343,.385),(.68,.612,.58),(.39,.355,.412),(.76,.708,.625),(.72,.44,.95),(.57,.30,.80)]
    for m,n,f in zip((b.shell,b.edge,b.hide,b.bone,b.eye,b.core),names,fac):
        m=g.data['materials'][m];m['name']=n;m['pbrMetallicRoughness']['baseColorFactor'][:3]=f
    g.data['textures'].append(dict(source=3))
    g.data['materials'][b.shell].update(emissiveTexture=dict(index=3),emissiveFactor=(.34,.23,.55))
    g.data['materials'][b.eye]['emissiveFactor']=(.22,.093,.34)
    g.data['materials'][b.core]['emissiveFactor']=(.37,.125,.64)
    wing=g.material('Fibrous lilac wing skin',.023,.83)
    g.data['materials'][wing]['pbrMetallicRoughness']['baseColorFactor'][:3]=(.52,.46,.60)
    g.data['materials'][wing]['normalTexture']['scale']=.46
    return wing

def horn(b,path,radii,shade,mat,detail=0):
    # A fixed lateral guide for this almost-sagittal curve. The loft frame
    # follows the horn smoothly, including across the upright part of the arc.
    n,k=(b.n,b.k) if detail>0 else (max(3,b.t-3),max(2,b.j-2)) if detail<0 else (b.t,b.j)
    def evaluate(t):
        v=max(0,min(.999999,t))*(len(path)-1);j=int(v);f=v-j
        return path_pos(path,j,f),mix(radii[j],radii[j+1],f)
    def f(u,v):
        center,r=evaluate(v)
        t=unit(sub(evaluate(v+.003)[0],evaluate(v-.003)[0]))
        w=unit(cross(t,(1,0,0))); z=cross(t,w)
        a=TAU*u; seam=1+.083*math.cos(5*a+v*11)+.049*math.cos(9*a-v*38)
        pos=add(center,mul(add(mul(w,r[0]*math.cos(a)),mul(z,r[1]*math.sin(a))),seam))
        edge=max(0,math.cos(a+.75))**6
        return pos,.78+.27*edge+.09*math.cos(v*TAU*7+a*2)
    return surface(n,k,f,shade,mat,True)

def sculpt(b):
    g=b.g; film=palette(b)
    dark=(.146,.123,.153);rock=(.250,.224,.243); edge=(.385,.341,.328)
    ivory=(.47,.414,.369);joint=(.204,.160,.241);amethyst=(.44,.245,.64)
    root=g.node('World_Devourer_Root')
    o=(0,.421,-.102);mass=g.node('Pelvis_Weight',o,root)
    c0=(0,.097,.277);ch=g.node('Ribcage_Girdle',c0,mass);ch0=add(o,c0)
    rump=g.node('Sacral_Pivot',(0,-.017,-.193),mass)
    shell=g.node('Carapace',(0,.062,-.081),ch,'shell')
    core=g.node('Exposed_Core',sub((0,.52,-.10),o),mass,'core')
    g.geo(core,[b.oval((0,.031,-.006),(.179,.139,.147),amethyst,b.core,1),
        b.oval((0,.083,-.050),(.074,.088,.110),(.31,.15,.44),b.core,0)]+[
        b.tube([(s*.098,.075,-.108),(s*.163,.048,-.066),(s*.190,.020,.024),
            (s*.173,-.021,.108)],[(.008,.008),(.023,.017),(.021,.014),(.003,.003)],
                 (.43,.25,.62),b.core,0 if not b.far else -1) for s in (-1,1)])
    g.geo(mass,[b.tube([(0,-.013,-.376),(0,-.011,-.277),(0,-.019,-.137),(0,-.038,.044),(0,.019,.238),(0,.031,.330)],
       [(.083,.082),(.149,.121),(.187,.152),(.189,.162),(.204,.161),(.127,.108)],dark,b.hide,1)])
    g.geo(rump,[b.tube([(0,.005,.090),(0,-.008,-.037),(0,-.024,-.168),(0,-.032,-.258)],
       [(.153,.097),(.176,.124),(.127,.097),(.081,.070)],dark,b.hide,1)])
    breast=[b.tube([(0,-.083,-.197),(0,-.045,-.076),(0,-.021,.043),(0,-.032,.173),(0,-.036,.282)],
        [(.174,.107),(.241,.175),(.243,.176),(.182,.142),(.119,.099)],joint,b.hide,1)]
    cover=[b.tube([(0,-.087,-.585),(0,-.009,-.397),(0,.035,-.243),(0,.045,-.045),(0,.024,.075),(0,-.018,.211)],
        [(.059,.054),(.141,.075),(.203,.101),(.235,.102),(.185,.085),(.106,.062)],rock,b.shell,1)]
    for s in (-1,1):
        count=13 if b.high else 8 if b.near else 5 if not b.far else 3
        for i in range(count):
            v=i/(count-1)
            x=.103+.059*math.sin(math.pi*v*.89); y=-.004+.028*math.sin(v*math.pi);z=.143-.622*v
            res=1.08-.40*v
            p=(s*x,y,z)
            cover.append(b.slab(p,(.097*res,.089*res,.142*res),rock if i%3 else edge,b.shell,3*i+s,
                                1 if b.high and i<6 else -1 if b.far else 0,-s*.36))
            if not b.far:
                cover.append(b.slab(add(p,(s*.043,-.025,-.051)),(.082*res,.064*res,.132*res),
                                    rock,b.edge,i+s,-1,s*.22))
            if b.detail or not b.far and i%2==0:
                q=add(p,(s*.035,.058,-.053))
                cover.append(b.tube([add(q,(-s*.042,.009,.092)),q,add(q,(s*.040,-.031,-.059))],
                        [(.003,.003),(.009,.004),(.001,.001)],ivory,b.edge,-1))
        for j in range(7 if b.high else 5 if b.near else 3 if not b.far else 1):
            t=j/(6 if b.high else 4 if b.near else 2 if not b.far else 1)
            p=(s*(.166+.062*math.sin(t*math.pi)),.018-.072*t,.098-.234*t)
            breast.append(b.tube([add(p,(-s*.048,.103,-.082)),p,add(p,(-s*.022,-.111,.024)),add(p,(-s*.114,-.156,.024))],
                 [(.014,.020),(.022,.014),(.014,.012),(.003,.003)],edge if j%3==0 else rock,b.edge,-1))
            if b.detail and j%2==0:
                breast.append(b.tube([add(p,(0,-.029,.016)),add(p,(-s*.018,-.090,.027)),add(p,(-s*.064,-.137,.037))],
                     [(.002,.002),(.004,.003),(.001,.001)],(.30,.187,.47),b.core,-1))
    # Broken halo: organic roots at the shoulders, a nested series of hollow,
    # rear-swept crescents rather than a manufactured circle.
    crown=g.node('Riven_Halo',(0,.073,-.014),ch)
    cres=[]
    for s in (-1,1):
        for j in range(5 if s<0 else 4):
            if b.far and j in (1,3):continue
            f=(1.-j*.130)*(1.02 if s<0 else .83)
            p=(s*(.160-j*.024),.027-j*.006,-.218+j*.079)
            d=[(0,0,0),(s*.044,.104,-.094),(s*.056,.275,-.175),
               (s*.026,.444,-.137),(-s*.037,.537,-.049),(-s*.096,.550,.076)]
            path=[add(p,mul(q,f)) for q in d]
            rad=[(f*x,f*y) for x,y in ((.058,.084),(.069,.080),(.052,.059),(.035,.041),(.017,.019),(.001,.001))]
            cres.append(horn(b,path,rad,rock,b.shell,1 if b.high else 0 if not b.far else -1))
            if not b.far:
                strake=[add(q,(s*(.007-i*.001)*f,.022*f,.014*f)) for i,q in enumerate(path[1:],1)]
                cres.append(horn(b,strake,[(.019*f,.029*f),(.017*f,.025*f),(.010*f,.015*f),
                    (.006*f,.010*f),(.001,.001)],ivory,b.edge,-1))
            if b.detail:
                for k in range(3 if b.high else 2):
                    a=mix(path[1],path[3],.22+.19*k)
                    e=add(a,(s*.042*f,.092*f,-.063*f))
                    cres.append(b.tube([a,mix(a,e,.57),e],[(.016*f,.019*f),(.010*f,.012*f),(.001,.001)],edge,b.edge,-1))
    g.geo(ch,breast);g.geo(shell,cover);g.geo(crown,cres)
    tail=[]
    seg=[(0,-.052,-.163),(0,-.045,-.155),(.009,-.051,-.146),(.018,-.030,-.146),(.032,-.021,-.125),
         (.041,-.005,-.109),(.046,.006,-.099),(.049,.017,-.093),(.052,.031,-.084),(.043,.037,-.079)]
    widths=[.096,.089,.080,.072,.060,.048,.038,.026,.018,.010,.002]
    par=rump
    for i,d in enumerate(seg):
        nd=g.node('Tail_Armor_'+str(i+1),(0,-.021,-.178) if i==0 else seg[i-1],par,'tail' if i==0 else None)
        r,w=widths[i:i+2]
        p=mul(d,.385)
        pg=[b.link(d,r,w,dark,b.hide,1 if b.high and i<5 else 0 if not b.far else -1)]
        if i<8 or not b.far:
            pg.append(b.slab(add(p,(0,r*.5,-.012)),(r*.88,r*.72,abs(d[2])*.68),rock,b.shell,i,0 if b.detail else -1,.15*(-1)**i))
        if i<6 and (not b.far or i%2==0):
            v=add(p,(0,.78*r,-.024))
            u=add(v,(.009*math.sin(i*2),r*.93+.032,-.076))
            pg.append(b.tube([v,mix(v,u,.57),u],[(r*.44,r*.39),(r*.31,r*.27),(.001,.001)],edge,b.edge,-1))
        g.geo(nd,pg);tail.append(nd);par=nd

    # Weighted continuous throat through four active neck joints. Outer overlapping
    # armor leaves the belly skin to deform with breathing, nodding, and recoil.
    neck=[];binds=[(ch,ch0)]
    segs=[(0,.041,.084),(0,.030,.086),(0,.004,.080),(0,-.010,.075)]
    p0=(0,.013,.179);p=add(ch0,p0);par=ch
    widths=[.138,.116,.101,.088,.076]
    for i,d in enumerate(segs):
        nd=g.node('Neck_Bend_'+str(i+1),p0 if i==0 else segs[i-1],par)
        binds.append((nd,p));p=add(p,d)
        pg=[]
        for s in (-1,1):
            for j in range(4 if b.high else 3 if b.near else 2 if not b.far else 1):
                w=widths[i]
                z=add(mul(d,.20+j*.19),(s*w*(.32+j*.15),.035-.006*j,-.021))
                pg.append(b.slab(z,(w*.54,w*.65,w*.72),edge if j==1 else rock,b.shell,
                    i*s+3*j,-1 if b.far or not b.detail else 0,-s*.31))
        g.geo(nd,pg);neck.append(nd);par=nd
    head=g.node('Long_Skull_Hinge',segs[-1],neck[-1]); binds.append((head,p))
    throat=b.tube([add(ch0,(0,-.027,.11))]+[p0 for _,p0 in binds[1:]],
         [(.161,.131),(.134,.126),(.113,.113),(.095,.093),(.087,.080),(.079,.064)],dark,b.hide,1)
    ids=[]; ws=[]
    for _,v in throat[1]:
        t=min(len(binds)-1-1e-7,v*(len(binds)-1));j=int(t);f=t-j
        ids.append((j,j+1,0,0));ws.append((1-f,f,0,0))
    nd=g.node('Continuous_Throat',(0,0,0),root);g.geo(nd,[throat]);bind_skin(g,nd,binds,ids,ws,'Neck_Dermis')
    hp=g.node('Head_Armor',(0,0,0),head,'head')
    jaw=g.node('Serrated_Lower_Jaw',(0,-.047,.007),head)
    skull=[b.tube([(0,-.011,-.066),(0,.016,-.004),(0,.008,.061),(0,-.008,.137),(0,-.020,.220),(0,-.025,.270)],
        [(.074,.052),(.099,.073),(.086,.052),(.062,.035),(.055,.025),(.032,.016)],dark,b.hide,1)]
    helm=[b.slab((0,.044,.047),(.107,.062,.137),rock,b.shell,6,1)]
    mouth=[b.tube([(0,-.012,-.061),(0,-.025,.020),(0,-.030,.088),(0,-.018,.162),(0,-.002,.235)],
        [(.067,.026),(.095,.037),(.078,.033),(.057,.024),(.032,.012)],dark,b.hide,1)]
    for s in (-1,1):
        skull.append(b.oval((s*.093,.023,.049),(.013,.009,.019),amethyst,b.eye,-1 if b.far else 0))
        for j in range(4 if b.high else 3 if b.near else 2 if not b.far else 1):
            p=(s*(.067-.012*j),.032-.014*j,.052+.048*j)
            helm.append(b.slab(p,(.045-.005*j,.036-.004*j,.071),edge,b.shell,j+s,-1 if b.far else 0,s*.35))
        p=(s*.077,.056,-.025)
        helm.append(b.tube([p,add(p,(s*.039,.061,-.036)),add(p,(s*.063,.086,-.091)),add(p,(s*.074,.074,-.152))],
                [(.036,.028),(.039,.025),(.021,.016),(.001,.001)],edge,b.edge))
        count=15 if b.high else 9 if b.near else 5 if not b.far else 2
        for j in range(count):
            t=j/(count-1)
            z=.053+.167*t;x=s*(.079-.042*t);size=(.020-.007*t)*(1.85 if j==0 else 1)
            q=(x,-.033+t*.008,z)
            skull.append(b.tube([q,add(q,(0,-size*.75,.003)),add(q,(-s*.005,-size*1.47,.008))],
                   [(size*.42,size*.36),(size*.27,size*.24),(.001,.001)],ivory,b.bone,-1))
            q=(x*.91,.005+.008*t,z+.010)
            mouth.append(b.tube([q,add(q,(0,size*.53,.003)),add(q,(-s*.006,size*.96,.009))],
                   [(size*.36,size*.28),(size*.21,size*.18),(.001,.001)],ivory,b.bone,-1))
    g.geo(head,skull);g.geo(hp,helm);g.geo(jaw,mouth)

    wings=[]
    for s,k in [(-1,'L'),(1,'R')]:
        for i,(hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate([
                (.189,.490,.275,.252,.235,.351,.245,.051,.413),
                (.147,.430,-.295,.238,.249,-.221,.239,.041,-.401)]):
            H=(s*hx,hy,hz);K=(s*kx,ky,kz);F=(s*fx,fy,fz)
            b.leg(mass,o,s,i,H,K,F,(.104,.077,.053) if i==0 else (.113,.073,.047),(dark,rock,edge,ivory),True)
        sh0=add(ch0,(s*.155,.092,-.059))
        A=(s*.293,.282,-.054);B=(s*.311,.221,.147)
        el0=add(sh0,A);wr0=add(el0,B)
        wing_key='wingL' if s<0 else 'wingR'
        sh=g.node(k+'_Wing_Shoulder',sub(sh0,ch0),ch,wing_key)
        el=g.node(k+'_Wing_Elbow',A,sh);wr=g.node(k+'_Wing_Wrist',B,el)
        g.geo(sh,[b.link(A,.080,.045,dark,b.hide),b.slab(mul(A,.46),(.111,.109,.140),rock,b.shell,s)])
        g.geo(el,[b.link(B,.048,.026,dark,b.hide),b.slab(mul(B,.47),(.064,.068,.101),edge,b.edge,s,-1)])
        g.geo(wr,[b.oval((0,0,0),(.056,.052,.052),dark,b.hide),
            b.tube([(0,0,0),(s*.037,.038,.060),(s*.034,.053,.103),(s*.003,.029,.155)],
                [(.025,.021),(.024,.020),(.014,.016),(.001,.001)],ivory,b.bone)])
        records=[(wr,wr0),(el,el0),(sh,sh0)];rays=[(1,2)];fingers=[]
        for j,(x,y,z) in enumerate(((.791,.098,-.072),(.748,-.109,-.510),(.529,-.273,-.768),(.269,-.326,-.899),(.008,-.324,-.909))):
            D=(s*x,y,z);mid=(s*x*.53,y*.16+.033,z*.43);tip=sub(D,mid)
            f=g.node(f'{k}_Wing_Finger_{j+1}',(0,0,0),wr)
            m=g.node(f'{k}_Wing_Knuckle_{j+1}',mid,f)
            t=g.node(f'{k}_Wing_Tip_{j+1}',tip,m);fingers.append((f,m))
            p0=[b.link(mid,.041-.004*j,.022-.002*j,rock,b.edge,0 if not b.far else -1)]
            p1=[b.tube([(0,0,0),mul(tip,.31),mul(tip,.67),tip],
                [(.022-j*.002,.023),(.017,.018),(.010,.011),(.001,.001)],edge,b.edge,0 if not b.far else -1)]
            if b.detail:
                for w in range(4 if b.high else 2):
                    a=add(mul(mid,(w+.4)*.22),(0,.023-.003*w,-.010))
                    p0.append(b.slab(a,(.029-.003*w,.024-.003*w,.043),rock if w%2==0 else edge,b.shell,w+j,-1))
            g.geo(f,p0);g.geo(m,p1)
            rays.append((len(records),len(records)+1));records.extend(((m,add(wr0,mid)),(t,add(wr0,D))))
        t=(s*.092,-.015,-.243);j=g.node(k+'_Wing_Rear_Anchor',t,ch)
        rays.append((len(records),len(records)));records.append((j,add(ch0,t)))
        skin_panel(g,b,root,k,records,rays,36 if b.high else 11 if b.near else 6 if not b.far else 2,film)
        wings.append((s,sh,el,wr,fingers))
    return dict(o=o,mass=mass,rump=rump,chest=ch,neck=neck,head=head,jaw=jaw,tail=tail,wings=wings)

PERIODS={'Idle':4.68,'Walk':2.38,'Run':1.67,'Attack':1.9,'Hit':.32,'Death':2.45,'Roar':2.35,
         'Flight':2.64,'Poison':2.18,'Shockwave':2.24,'Sweep':2.12}
def animate(b,r):
    g=b.g;o=r['o']; mass=r['mass']
    def quat(x=0,y=0,z=0):
        return qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x))
    def peak(u,a,b,c):
        return soften((u-a)/(b-a))* (1-soften((u-b)/(c-b)))
    for name,duration in PERIODS.items():
        N=max(24,round(duration*40)); ts=[duration*i/N for i in range(N+1)]; tracks={}
        for i in range(N+1):
            u=i/N; v=u*TAU; wave=math.sin(v)
            walking=name in ('Walk','Run');run=name=='Run';fly=name=='Flight'
            bite=name=='Attack';shot=name=='Poison';shock=name=='Shockwave';sweep=name=='Sweep';roar=name=='Roar'
            action=bite or shot or shock or sweep or roar
            prepare=peak(u,.019,.369,.596) if action else 0
            impact=peak(u,.410,.590,1.) if action else 0
            linger=peak(u,.587,.763,.985) if action else 0
            hurt=math.sin(u*math.pi)**1.4 if name=='Hit' else 0
            fall=soften((u-.095)/.905) if name=='Death' else 0
            settle=math.sin(8*math.pi*u)*peak(u,.68,.84,1) if name=='Death' else 0
            breath=math.cos(v)*(1-fall)
            p=(.040 if fly else .020 if run else .011)*wave*(1-fall)-.129*prepare+.114*impact*bite+.079*hurt+.061*fall
            yaw=.035*wave*(1-fall)+.284*prepare*sweep-.309*impact*sweep+.084*hurt+.145*fall
            roll=.031*wave*(1-fall)+.118*bite*prepare-.101*bite*impact+.142*hurt+.36*fall
            h=(.023 if fly else .018 if run else .009 if walking else .008)*math.cos(v*2 if walking else v-.68)*(1-fall)
            h+=.052*bite*prepare-.042*shock*impact-.034*hurt-.242*fall+.004*settle
            dz=-.026*prepare+.064*bite*impact-.033*hurt
            q=quat(p,yaw,roll)
            def put(n,k,val):tracks.setdefault((n,k),[]).append(val)
            def rot(n,x=0,y=0,z=0):put(n,'rotation',quat(x,y,z))
            put(mass,'translation',add(o,(0,h,dz)));put(mass,'rotation',q)
            rot(r['rump'],.024*breath+.039*prepare-.058*impact*sweep+.110*fall,-.40*yaw,-.29*roll)
            rot(r['chest'],.073*fly*breath-.153*prepare+.097*bite*impact+.111*hurt+.096*fall,-.26*yaw,-.34*roll)
            for j,n in enumerate(r['neck']):
                ripple=math.sin(v-j*.53)*(1-fall)
                x=(.067 if fly else .035)*ripple-.071*prepare+(.233-j*.029)*shot*impact+.064*bite*impact
                x+=-.123*roar*impact+(.065-.007*j)*hurt+.048*fall
                rot(n,x,.032*ripple-yaw*(.24-j*.025),-.074*roll)
            rot(r['head'],-.076*prepare+.163*shot*impact-.024*bite*impact-.192*roar*impact+.11*hurt+.19*fall,-.180*yaw,.126*fall)
            jaw=.022*wave*(1-fall)+(.48 if bite else .10)*prepare
            jaw+=(.695 if shot or roar else .208 if bite else .225)*impact+.12*linger+.123*fall
            rot(r['jaw'],jaw)
            for j,n in enumerate(r['tail']):
                ripple=math.sin(v-j*.56)*(1-fall)
                x=.034*ripple+(.062-.004*j)*prepare-.028*shock*impact+.084*fly+.018*fall
                torque=peak(u,.10+j*.012,.41+j*.017,.67+j*.016)*(.239-.009*j) if sweep else 0
                lash=peak(u,.42+j*.012,.59+j*.014,.92+j*.007)*(.340-.014*j) if sweep else 0
                rot(n,x,(.104 if walking or fly else .048)*ripple+torque-lash+.037*fall,.034*ripple+.047*roll)
            for s,sh,e,wr,fingers in r['wings']:
                a=math.sin(v+s*.042); b2=math.sin(v-.66+s*.043)
                angle=(.20+.49*a+.06*math.sin(2*v)) if fly else .024*wave*(1-fall)
                angle+=.164*prepare-.108*shock*impact-.086*hurt-.252*fall
                rot(sh,-.076*fly*b2-.092*prepare+.071*shock*impact-.055*fall,
                    s*(-.089*fly*b2+.113*prepare-.059*impact+.24*fall),s*angle)
                rot(e,.112*fly*b2-.053*prepare+.086*shot*impact-.123*fall,
                    s*(-.086*fly*b2+.153*prepare+.20*fall),s*(.197*b2*fly-.093*prepare+.113*shock*impact+.278*fall))
                lag=math.sin(v-1.02+s*.047)
                rot(wr,-.108*fly*lag+.074*prepare-.063*fall,
                    s*(.11*fly*math.cos(v-.77)+.10*fall),s*(.159*fly*lag-.083*prepare+.090*shock*impact+.092*fall))
                for j,(f,m) in enumerate(fingers):
                    rip=math.sin(v-.75-j*.241+s*.044)*(1-fall)
                    rot(f,-.057*fly*rip,s*(.081*fly*rip+.059*j*fall+.040*prepare),
                       s*(.154*rip*(1 if fly else .10)-.064*shock*impact+.035*fall))
                    rot(m,.053*fly*math.sin(v-1.3-j*.27),s*.035*fly*rip,
                       s*(.183*fly*math.sin(v-1.22-j*.47)+.041*linger+.044*fall))
            for s,i,H,F,A,B,f,k,foot in b.legs:
                beat=((i+(s>0))%2)*.5 if run else i*.25+(s>0)*.50
                w=(u+beat)%1; duty=.64 if run else .76
                prog=w/duty if w<duty else 1-soften((w-duty)/(1-duty))
                arc=math.sin(math.pi*(w-duty)/(1-duty))**1.31 if w>duty else 0
                stride=(.218 if run else .163)*(.50-prog) if walking else 0
                lift=(.105 if run else .049)*arc if walking else 0
                if fly:
                    lift+=(.127+.035*math.sin(v-.81+s*.14))*(1 if i==0 else .73)
                    stride+=-.075 if i==0 else .05
                lift+=(.108*peak(u,.09,.414,.590) if i==0 else .016*prepare)*bite
                lift+=(.065 if i==0 else .039)*shock*prepare
                stride+=.024*bite*impact-.067*bite*prepare+.035*shock*impact
                fX=F[0]*(1+.151*shock*impact+.37*fall)-s*.047*fly
                want=(fX,F[1]+lift,F[2]+stride-.080*fall*(i-.50))
                local=add(o,rotate(sub(sub(want,(0,h,dz)),o),inv(q)))
                aq,bq,cq=leg_angles(H,local,A,B)
                put(f,'rotation',aq);put(k,'rotation',bq)
                put(foot,'rotation',qmul(cq,quat((-.43 if i==0 else .37)*fly+lift*.72,.066*s*fly,.106*s*fall)))
        g.anim(name,ts,[(n,k,v) for (n,k),v in tracks.items()])

if __name__=='__main__':
    p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
    tex=maps()
    for level in ('highpoly','15000','5000','1000'):
        b=Bench(tex,1000,level,True)
        if level=='15000':b.n,b.k,b.t,b.j=16,9,8,4
        if level=='5000':b.n,b.k,b.t,b.j=10,5,5,3
        r=sculpt(b);animate(b,r)
        b.g.write(p/('world_devourer_'+level+'.glb'))
        print(json.dumps(dict(level=level,tris=b.g.tris,joints=len(b.g.data['nodes']),
                              tracks=len(b.g.data['animations'][0]['channels']))),flush=True)
