#!/usr/bin/env python3
"""Dedicated bone-ivory burrower and overlapping-limestone guardian for the hive."""
import json, math, random, sys
from pathlib import Path
from create_grassland_boss import Glb, TAU, add, sub, mul, inv, rotate, axisq, qmul, soften, loft, plate, surface, png, unit
from create_ruins_creatures import shard
from create_forest_creatures import leg_angles

IVORY=(.53,.425,.318); PEARL=(.66,.552,.425); OCHRE=(.34,.238,.161)
SEAM=(.175,.104,.096); CHITIN=(.20,.148,.123)
LIME=(.236,.208,.174); DUST=(.30,.266,.218); ROCK=(.185,.147,.127)
AUB=(.107,.058,.070); FOLD=(.059,.031,.041); AMBER=(.42,.137,.026)

def textures(spider):
    n=256; rng=random.Random(1615+spider)
    height=[]; tint=[]
    for j in range(n):
        h=[]; c=[]
        for i in range(n):
            x=i/n*TAU; y=j/n*TAU; gr=rng.random()-.5
            ridge=math.sin(7*x+13*y+.81*math.cos(4*x+3*y)+.41*math.sin(6*x-3*y))
            fine=math.sin(19*x-8*y)*math.cos(13*y+4*x)
            v=math.sin(3*x+4*y+.67*math.cos(5*y-x))
            p=soften((.35-abs(ridge))*3.6)
            q=.56+.13*v+.075*fine+(.10 if spider else .048)*gr-(.19 if spider else .070)*p
            h.append(q); c.append(170+100*q+12*v-(10 if spider else 6)*p)
        height.append(h);tint.append(c)
    def b(v):return min(255,max(0,round(v)))
    def color(i,j):
        a=tint[j][i]
        return (b(a+2),b(a),b(a-5 if spider else a-8))
    def norm(i,j):
        h=height
        return tuple(b(127.5+v*127.5) for v in unit((
          .98*(h[j][(i-1)%n]-h[j][(i+1)%n]),.98*(h[(j-1)%n][i]-h[(j+1)%n][i]),1)))
    def mr(i,j):return 255,b((237 if spider else 221)-41*height[j][i]),210
    return [png(n,fn) for fn in (color,norm,mr)]

def egg(z0,z1,n,k,c,m,plate_index=None):
    """Use a single egg envelope; each offset layer wraps only its own segment."""
    def op(u,v):
        a=u*TAU
        start=z0+(z1-z0)*v
        wave=(.023*math.sin(3*a+start*10)+.028*math.sin(2*a+start*4-.4))*math.sin(math.pi*min(1,max(0,(start+.79)/.805))) if plate_index is not None else 0
        z=start+wave
        t=min(.9998,max(.0002,(z+.775)/.79)); d=math.sin(math.pi*t)**.65
        shape=(1+.20*(1-2*t))*(1+.025*math.sin(5*a+4*t))
        rim=math.exp(-((v-.23)/.14)**2) if plate_index is not None else 0
        inset=(.029*(2*abs(v-.5))**9-.011)*d if plate_index is not None else .028*d
        x=(.300*d*shape+.015*rim-inset)*math.cos(a)
        y=(.240*d*shape+.010*rim-inset)*math.sin(a)-.025*(1-t)
        sh=.80+.21*max(0,math.sin(a))+.12*rim+.037*math.sin(a*9+t*19)
        return (x,y,z),sh
    return surface(n,k,op,c,m,False)

def guard(vec,x0,x1,w,h,n,k,c,m,side):
    """Asymmetric curved plate following its leg segment, widening near the knee."""
    v=vec
    return loft([add(mul(v,x),(side*dx,dy,dz)) for x,dx,dy,dz in (
        (x0,0,.014,.007),((x0+x1)*.52,.019,.047,-.019),(x1,.016,.017,-.028),(x1+.035,.020,-.003,-.032)
    )],[(w*.31,h*.51),(w,h),(w*.83,h*.66),(.002,.002)],n,k,c,m,.16)

def build(path,tier,spider,maps):
    high=tier=='highpoly'; detail=high or tier=='4000'; far=tier=='400'
    n,k,t,j={'highpoly':(39,25,21,16),'4000':(16,8,8,3) if spider else (16,8,7,4),'1500':(9,4,6,2) if spider else (9,5,5,3),'400':(6,3,3,1)}[tier]
    g=Glb(maps)
    g.data['asset']['generator']='COLOSSUS HUNTER hive creature workshop'
    armor=g.material('Limestone strata' if spider else 'Pearlescent eggshell',.04 if spider else .09,.92 if spider else .68)
    g.data['materials'][armor]['normalTexture']['scale']=1.08 if spider else .57
    bodymat=g.material('Aubergine sclerites' if spider else 'Mauve shell margins',.03,.86)
    claw=g.material('Cracked horn',.058,.80)
    eyes=g.material('Amber compound eyes',.04,.55,(.26,.058,.008))
    o=(0,.334 if spider else .276,0)
    root=g.node('Bastion_Spider_Root' if spider else 'Hive_Crawler_Root')
    body=g.node('Cephalothorax' if spider else 'Thorax',o,root)
    shell=g.node('Limestone_Brow' if spider else 'Ivory_Pronotum',(0,.064,.125),body,'shell')
    head=g.node('Recessed_Brow' if spider else 'Wedge_Head',(0,-.022,.226 if spider else .30),body,'head')
    abdomen=g.node('Layered_Abdomen' if spider else 'Petiole',(0,.014,-.215 if spider else -.22),body)
    jaws=[]; probes=[]; limbs=[]
    def bevel(p,w,h,l,c,seed=0,mode=0):
        u,v=(n,k) if mode else (t,max(1,j))
        return shard(p,w,h,l,u,v,c,armor,seed)
    def cone(ps,rs,c,m,mode=0):
        u,v=(n,k) if mode==1 else (max(3,t-2),max(1,j-1)) if mode<0 else (t,j)
        return loft(ps,rs,u,v,c,m,.094)
    if not spider:
        g.geo(body,[cone([(0,0,-.31),(0,.023,-.16),(0,.030,.052),(0,.016,.223),(0,-.017,.30)],
               [(.076,.056),(.152,.106),(.187,.138),(.140,.094),(.067,.060)],CHITIN,bodymat,1)])
        top=[bevel((0,.067,z),w,h,d,c,i*2,1 if i==1 else 0) for i,(z,w,h,d,c) in enumerate([
            (-.274,.145,.082,.142,OCHRE),(-.150,.186,.089,.138,IVORY),(-.033,.167,.064,.118,PEARL)])]
        if not far:
            for s in (-1,1):
                for i in range(3 if detail else 2):
                    top.append(bevel((s*(.132-.013*i),-.007,-.206+.068*i),.051,.057,.059,IVORY,i+s))
        g.geo(shell,top)
        g.geo(abdomen,[cone([(0,0,.058),(0,.003,-.026),(0,-.011,-.092),(0,-.012,-.174),(0,.011,-.236)],
            [(.060,.051),(.078,.059),(.061,.053),(.077,.054),(.119,.086)],SEAM,bodymat),
            bevel((0,.017,-.095),.072,.060,.048,OCHRE,31)])
        back=g.node('Pearl_Gaster',(0,.034,-.196),abdomen)
        backgeo=[egg(-.775,.014,n,k,SEAM,bodymat)]
        for i,(a,b) in enumerate([(-.773,-.495),(-.487,-.310),(-.302,-.171),(-.163,.011)]):
            # Tessellate along the ring even on far LOD so the seam remains visible.
            backgeo.append(egg(a,b,n if high else max(6,n-2),(1 if far and i in (2,3) else max(2,(k+1)//2)),PEARL if i in (0,2) else IVORY,armor,i))
        g.geo(back,backgeo)
        hs=[cone([(0,.021,-.085),(0,.043,-.006),(0,.062,.060),(0,.042,.141),(0,.002,.226),(0,-.016,.246)],
                 [(.085,.074),(.146,.104),(.156,.074),(.097,.050),(.038,.023),(.004,.006)],IVORY,armor,1)]
        for s,key in [(-1,'L'),(1,'R')]:
            p=g.node(key+'_Sickle_Jaw',(s*.088,-.028,.121),head)
            jaws.append((s,p))
            hook=[cone([(0,.003,-.035),(s*.036,-.016,.028),(s*.050,-.065,.101),(s*.033,-.123,.162),(-s*.018,-.164,.177)],
                 [(.044,.041),(.069,.040),(.061,.031),(.041,.021),(.002,.002)],IVORY,claw)]
            if detail:
                for u in range(3):
                    a=(s*(.037+.005*u),-.031-.030*u,.049+.036*u)
                    hook.append(cone([a,add(a,(-s*.031,-.016,.005)),add(a,(-s*.069,-.028,.014))],
                       [(.020,.013),(.014,.012),(.002,.001)],OCHRE,claw,-1))
            g.geo(p,hook)
            a=g.node(key+'_Feelers',(s*.069,.101,.087),head)
            av=(s*.044,.073,.065)
            b=g.node(key+'_Feeler_Tip',av,a)
            probes.append((s,a,b))
            g.geo(a,[cone([(0,0,0),mul(av,.51),av],[(.012,.012),(.008,.010),(.006,.007)],CHITIN,claw,-1)])
            g.geo(b,[cone([(0,0,0),(s*.049,.024,.078),(s*.068,.007,.143)],
                [(.008,.007),(.005,.006),(.001,.001)],OCHRE,claw,-1)])
            hs.append(plate((s*.137,.009,.064),(.026,.023,.036),max(3,t-1),max(1,j-1),(.15,.054,.021),eyes))
        g.geo(head,hs)
        leg_spec=[(.119,.254,.194,.287,.382,.343,.423,.035,.510),
              (.145,.263,.061,.325,.278,.122,.476,.027,.208),
              (.144,.253,-.080,.338,.259,-.213,.489,.027,-.337)]
    else:
        g.geo(body,[cone([(0,-.037,-.32),(0,-.009,-.184),(0,.017,.046),(0,.007,.206),(0,-.025,.323)],
                [(.079,.070),(.210,.125),(.240,.154),(.223,.128),(.105,.076)],AUB,bodymat,1)])
        g.geo(shell,[bevel((.000,.061,.065),.228,.074,.202,LIME,11,1),
                     bevel((0,.037,-.086),.206,.074,.156,ROCK,4)])
        low=[cone([(0,-.006,.062),(0,.007,-.114),(0,.003,-.29),(0,-.012,-.462),(0,-.037,-.552)],
             [(.124,.093),(.251,.154),(.306,.154),(.230,.138),(.086,.060)],AUB,bodymat,1)]
        cover=[bevel((0,.114+dy,z),w,h,l,c,i+34,1 if i==1 else 0)
                for i,(z,w,h,l,dy,c) in enumerate([(-.095,.235,.090,.161,-.038,DUST),(-.217,.300,.083,.172,0,LIME),(-.356,.273,.086,.174,-.026,LIME),(-.440,.211,.063,.137,-.063,ROCK)]) if not far or i in (1,2)]
        for s in (-1,1):
            if not far:
                for i,z in enumerate([-.130,-.275,-.404] if detail else [-.186,-.342]):
                    cover.append(bevel((s*(.189+.028*math.sin(i*1.8)),.060-.016*i,z),
                               .126,.076,.102,LIME if i%2 else ROCK,4+s+i))
        g.geo(abdomen,low+cover)
        hs=[cone([(0,.007,-.092),(0,.022,.034),(0,.012,.118),(0,-.015,.172)],
                 [(.071,.057),(.156,.103),(.137,.085),(.079,.053)],FOLD,bodymat,1)]
        for s,key in [(-1,'L'),(1,'R')]:
            p=g.node(key+'_Hanging_Fang',(s*.084,-.024,.123),head)
            jaws.append((s,p))
            molars=[cone([(0,0,0),(s*.038,-.024,.065),(s*.042,-.083,.099),(s*.012,-.140,.105),(-s*.036,-.161,.088)],
                         [(.041,.037),(.046,.036),(.032,.027),(.018,.016),(.001,.001)],ROCK,claw)]
            g.geo(p,molars)
            av=(s*.027,-.025,.069); a=g.node(key+'_Palp',(s*.128,-.031,.111),head)
            b=g.node(key+'_Palp_Tip',av,a)
            probes.append((s,a,b))
            g.geo(a,[cone([(0,0,0),mul(av,.57),av],[(.019,.021),(.025,.021),(.019,.017)],AUB,bodymat,-1)])
            g.geo(b,[cone([(0,0,0),(s*.011,-.027,.043),(-s*.006,-.057,.055)],[(.018,.016),(.013,.013),(.002,.002)],ROCK,claw,-1)])
            for i in range(3 if high else 2 if not far else 1):
                p=(s*(.045+.037*i),.022-.006*i,.176-.014*i)
                if far:
                    def spot(u,v):return add(p,((u-.5)*.030,(v-.5)*.023,.017)),1.0
                    hs.append(surface(1,1,spot,AMBER,eyes))
                else:
                    hs.append(plate(p,(.018-.002*i,.014-.002*i,.022),max(3,t-2),max(2,j-2),AMBER,eyes))
        g.geo(head,hs)
        leg_spec=[(.181,.324,.260,.416,.458,.439,.659,.028,.633),
                  (.208,.321,.197,.484,.381,.242,.701,.027,.344),
                  (.211,.307,.076,.497,.347,-.104,.746,.027,-.147),
                  (.191,.299,-.061,.451,.335,-.321,.668,.027,-.514)]
        back=abdomen
    for s,key in [(-1,'L'),(1,'R')]:
        for i,(hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate(leg_spec):
            H=(s*hx,hy,hz); K=(s*kx,ky,kz); F=(s*fx,fy,fz); A=sub(K,H);B=sub(F,K)
            f=g.node(f'{key}{i+1}_Femur',sub(H,o),body,'left' if s<0 else 'right')
            t0=g.node(f'{key}{i+1}_Tibia',A,f)
            e=g.node(f'{key}{i+1}_Tarsus',B,t0)
            limbs.append((s,i,H,F,A,B,f,t0,e))
            r=(.071 if spider else .043)*(1.31 if i==0 else 1)
            q=r*.70
            def segment(v,r0,r1,c,m):
                if far:
                    return loft([mul(v,-.11),mul(v,.46),mul(v,1.08)],[(r0*.82,r0*.90),(r0*1.15,r0*.99),(r1*.72,r1*.84)],3,2,c,m,.075)
                return cone([mul(v,-.12),mul(v,.18),add(mul(v,.57),(s*.011,.011,-.009)),mul(v,1.09)],
                      [(r0*.68,r0*.65),(r0,r0*.90),((r0+r1)*.58,(r0+r1)*.49),(r1*.74,r1*.71)],c,m)
            # A broad tibial guard forms the spider's heavy front arch. The insect's
            # first pair taper into a distinct digging hook, not another pair of jaws.
            left=[segment(A,r,q,LIME if far and spider else AUB if spider else CHITIN,armor if far and spider else bodymat)]
            right=[segment(B,q,.029 if spider or i==0 else .017,LIME if far and spider else ROCK if spider else OCHRE,claw)]
            if spider and (not far or i==0):
                if not far:
                    left.append(guard(A,.12,.99,r*(1.22 if i==0 else 1),r*.66,t,j,DUST,armor,s))
                right.append(guard(B,.02,.73,r*.92,r*.61,max(3,t-1),j,LIME,armor,s))
                if detail and i<2:
                    right.append(guard(B,.42,.98,r*.73,r*.44,max(3,t-2),max(1,j-1),ROCK,armor,s))
            if not spider:
                if not far:
                    left.append(guard(A,.21,.88,r*.88,r*.56,max(3,t-1),max(1,j-1),IVORY,armor,s))
                if i==0:
                    right.append(guard(B,.18,.91,r*.97,r*.69,t,j,IVORY,armor,s))
            g.geo(f,left);g.geo(t0,right)
            end=[cone([(0,.004,-.028),(s*.014,-.001,.021),(s*.027,-F[1]*.83,.071),(s*.050,-F[1]*.91,.101)],
               [(.024 if spider else .017,.021),(.032 if spider else .016,.016),(.019,.009),(.002,.001)],FOLD if spider else SEAM,claw,-1)]
            if far:
                def tip(u,v):
                    w=.022*(1-.80*v)
                    return (s*.038*v+(2*u-1)*w,-F[1]*v*.83 + (abs(u-.5)*.013)*(1-v),v*.098-.015),.86+.13*(1-v)
                end=[surface(1,1,tip,ROCK if spider else SEAM,claw)]
            if detail and (spider or i==0):
                end.append(cone([(s*.016,-.003,.009),(s*.036,-.017,.045),(s*.058,-F[1]*.81,.068)],
                               [(.016,.014),(.011,.010),(.002,.001)],ROCK if spider else OCHRE,claw,-1))
            g.geo(e,end)
    for name,length in [('Idle',2.9 if spider else 2.45),('Walk',1.50 if spider else 1.13),('Run',.96 if spider else .69),
                        ('Attack',1.32 if spider else .97),('Hit',.24),('Death',1.2)]:
        steps=max(16,round(length*44));times=[length*i/steps for i in range(steps+1)];tracks={}
        for i in range(steps+1):
            u=i/steps;w=TAU*u;walk=name in ('Walk','Run');run=name=='Run';attack=name=='Attack'
            ready=soften(u/.40)*(1-soften((u-.41)/.18)) if attack else 0
            strike=soften((u-.42)/.17)*(1-soften((u-.59)/.38)) if attack else 0
            hurt=math.sin(math.pi*u)*(1-u) if name=='Hit' else 0
            dead=soften(u/.89) if name=='Death' else 0
            y=(.012 if spider else .020)*math.cos(w*(2 if walk else 1))*(1-dead) if walk or name=='Idle' else 0
            y+= (.053 if spider else .027)*ready-.034*strike-.072*hurt-(.213 if spider else .177)*dead
            yaw=(.043 if spider else .073)*math.sin(w)*(1-dead)+.16*hurt+.10*dead
            roll=(.028 if spider else .059)*math.sin(w)*(1-dead)+.16*hurt+(.30 if spider else .48)*dead
            pitch=(-.25 if spider else -.18)*ready+.243*strike+.20*hurt+.12*dead
            def put(n,c,v):tracks.setdefault((n,c),[]).append(v)
            def quat(x=0,y=0,z=0):return qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x))
            def rot(n,a=0,b=0,c=0):put(n,'rotation',quat(a,b,c))
            Q=quat(pitch,yaw,roll)
            put(body,'translation',add(o,(0,y,0)));put(body,'rotation',Q)
            rot(shell,.019*math.cos(w)*(1-dead)-.047*ready+.035*strike,-.29*yaw,-.25*roll)
            rot(head,-.093*ready+.19*strike+.23*hurt+.23*dead,-.31*yaw,.10*dead)
            rot(abdomen,.031*math.cos(w)*(1-dead)+.076*ready-.10*strike-.095*dead,-.65*yaw,-.39*roll)
            if not spider:
                rot(back,-.047*math.sin(w-.66)*(1-dead)-.10*ready+.062*strike-.097*dead,-.27*yaw,-.42*roll)
            for s,p in jaws:
                rot(p,-.072*ready+.12*strike+.21*dead,s*(.05+.42*ready-.24*strike+.20*dead),-s*(.050*ready+.051*strike+.15*dead))
            for s,a,b in probes:
                rot(a,.080*math.sin(w+s*.8)*(1-dead)-.15*ready+.16*strike,s*(.050+.13*ready),s*.15*dead)
                rot(b,.10*math.sin(w+s*.8-.60)*(1-dead)+.17*strike,s*.11*ready,s*.11*dead)
            for s,k0,H,F,A,B,f,t0,e in limbs:
                if spider:
                    offset=((k0*.25)+(0 if s<0 else .5)) if not run else (.5 if ((s>0)==(k0%2==0)) else 0)
                else: offset=.50 if ((s>0)==(k0%2==0)) else 0
                p=(u+offset)%1; support=(.69 if run else .78) if spider else (.56 if run else .68)
                sweep=p/support if p<support else 1-soften((p-support)/(1-support))
                lift=math.sin(math.pi*(p-support)/(1-support))**1.6 if p>support else 0
                step=(.165 if run else .089) if spider else (.238 if run else .130)
                swing=(.073 if run else .048) if spider else (.097 if run else .060)
                arc=((.143*ready+.019*strike) if spider else (.050*ready+.024*strike)) if k0==0 else 0
                march=((.119 if spider else .067)*strike if k0==0 else -.035*strike)
                dz=step*(.5-sweep) if walk else 0
                dy=(swing*lift if walk else 0)+arc
                target=(F[0]*(1+.12*strike+.21*dead), F[1]+dy, F[2]+dz+march+(.078 if k0%2==0 else -.077)*dead)
                local=add(o,rotate(sub(sub(target,(0,y,0)),o),inv(Q)))
                q1,q2,q3=leg_angles(H,local,A,B)
                put(f,'rotation',q1);put(t0,'rotation',q2)
                put(e,'rotation',qmul(q3,axisq((1,0,0),dy*2.2+.14*dead)))
        g.anim(name,times,[(n,ch,v) for (n,ch),v in tracks.items()])
    g.write(path)
    print(json.dumps(dict(stem=path.stem,triangles=g.tris,joints=len(g.data['nodes']),tracks=len(g.data['animations'][0]['channels']))))

if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
    for stem,spider in [('hive_crawler',False),('bastion_spider',True)]:
        maps=textures(spider)
        for tier in ['highpoly','4000','1500','400']:
            build(dest/(stem+'_'+tier+'.glb'),tier,spider,maps)
