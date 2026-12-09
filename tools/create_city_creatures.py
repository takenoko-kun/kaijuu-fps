#!/usr/bin/env python3
"""Dedicated articulated urban creatures, based on their saved concept sheets."""
import json, math, sys
from pathlib import Path
from create_grassland_boss import (
    Glb, TAU, add, sub, mul, inv, rotate, axisq, qmul, soften, loft, plate, surface,
)
from create_ruins_creatures import texture_set, shard
from create_forest_creatures import leg_angles

SLATE=(.091,.101,.106);STEEL=(.163,.161,.139);BLACK=(.035,.042,.043)
OCHRE=(.317,.192,.048);SCALE=(.112,.081,.066);RUST=(.237,.097,.056);IVORY=(.455,.376,.262)

def tapered(vec, sizes, n,k,col,mat,texture=.06):
    # Slight overlap beyond the joint keeps the seams closed while bending.
    points=[mul(vec,f) for f in (-.055,.19,.60,1.075)]
    return loft(points,sizes,n,k,col,mat,texture)

def build(path,tier,spider,tex):
    high=tier=='highpoly'; extra=high or tier=='4000'; far=tier=='400'
    n,k,t,j={'highpoly':(39,26,25,17),'4000':(15,9,9 if spider else 8,5),'1500':(10,5,6 if spider else 7,4 if spider else 3),'400':(6,3,3,2)}[tier]
    g=Glb(tex);g.data['asset']['generator']='COLOSSUS HUNTER city creature workshop'
    armor=g.material('Abraded slate chitin' if spider else 'Dry back scales',.14 if spider else .02,.91)
    flex=g.material('Joint folds' if spider else 'Leathery hide',.035,.92)
    light=g.material('Natural ochre joints' if spider else 'Ivory horn and claw',.02,.83)
    eye=g.material('Predator eye',.03,.48,(.12,.051,.002))
    origin=(0,.39 if spider else .451,0)
    root=g.node('City_Spider_Root' if spider else 'Twinhorn_Root')
    body=g.node('Carapace_Spine' if spider else 'Pelvis',origin,root)
    tails=[];jaws=[];forearms=[];legs=[]
    if spider:
        ceph=g.node('Cephalothorax',(0,.003,.095),body,'head')
        cs=[shard((0,.018,.007),.191,.104,.227,n,k,SLATE,armor,7)]
        for a,z in enumerate([.15,.061,-.038] if not far else [.093]):
            cs.append(shard((.012*math.sin(a*3),.089,z),.140+.013*(a%2),.026,.072,max(3,t-1),max(1,j-2),STEEL if a%2==0 else SLATE,armor,a+3))
        for s in [-1,1]:
            for a in range(2 if not far else 1):
                cs.append(plate((s*(.068+.038*a),.032-.019*a,.197-.041*a),(.026-.009*a,.016,.022),max(3,t-3),max(1,j-2),(.278,.113,.021),eye))
        g.geo(ceph,cs)
        ped=g.node('Pedicel',(0,.023,-.079),body)
        g.geo(ped,[plate((0,0,-.057),(.084,.077,.139),max(3,t-1),max(1,j-1),BLACK,flex,2)])
        abdomen=g.node('Tapered_Abdomen',(0,.008,-.150),ped,'shell')
        # Flat long back, split into rib-like hard panels. Unlike the mossy
        # forest spider, it has no spherical abdomen, large fangs or plush legs.
        mid=[loft([(0,0,.097),(0,.013,.026),(0,.040,-.160),(0,.021,-.330),(0,.002,-.444)],
             [(.052,.054),(.112,.083),(.156,.105),(.099,.077),(.009,.009)],
             n,k,SLATE,armor,.07)]
        for a in range(1 if far else 3 if not extra else 6):
            zz=-.053-a*.057
            mid.append(shard((0,.106-.018*abs(a-2),zz),.098+.014*min(a,5-a),.029,.062,max(3,t-1),max(1,j-2),STEEL if a%2 else SLATE,armor,17+a*.7))
        g.geo(abdomen,mid)
        for s,ss in [(-1,'L'),(1,'R')]:
            f=g.node(ss+'_Chelicera',(s*.06,-.027,.176),ceph);jaws.append((s,f))
            g.geo(f,[loft([(0,0,-.014),(s*.042,-.021,.053),(s*.027,-.048,.112),(-s*.01,-.080,.154)],
             [(.035,.031),(.028,.027),(.016,.012),(.001,.001)],
             max(3,t-1),max(2,j-1),STEEL,armor,.09)])
        for s,ss in [(-1,'L'),(1,'R')]:
            for i,(name,hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate([
                ('Front',.105,.376,.254,.325,.745,.411,.535,.016,.698),
                ('ForeMid',.147,.383,.161,.441,.838,.240,.735,.015,.361),
                ('HindMid',.142,.387,.067,.451,.813,-.040,.749,.015,-.177),
                ('Rear',.114,.390,-.043,.288,.701,-.289,.578,.015,-.668)]):
                hip=(s*hx,hy,hz); knee=(s*kx,ky,kz); foot=(s*fx,fy,fz)
                A=sub(knee,hip); B=sub(foot,knee)
                h=g.node(ss+'_'+name+'_Femur',sub(hip,origin),body,'left' if s<0 else 'right')
                ko=g.node(ss+'_'+name+'_Tibia',A,h)
                f=g.node(ss+'_'+name+'_Tarsus',B,ko)
                legs.append((s,i,hip,foot,A,B,h,ko,f))
                a=[tapered(A,[(.019,.020),(.043,.031),(.031,.024),(.019,.022)],t,j,SLATE,armor,.24)]
                b=[tapered(B,[(.022,.023),(.030,.024),(.016,.014),(.007,.008)],t,j,STEEL,armor,.12)]
                if not far:
                    b.append(shard((0,-.011,0),.036,.034,.037,max(3,t-2),max(2,j-1),OCHRE,light,i))
                fgeo=[loft([(0,0,-.022),(s*.014,-.006,.020),(s*.027,-.014,.075)],
                  [(.013,.014),(.012,.007),(.001,.001)],max(3,t-4),max(1,j-3),BLACK,flex)]
                if extra:
                    a.append(shard(mul(A,.36),.041,.031,.062,max(3,t-2),max(2,j-2),STEEL,armor,i))
                    p=mul(B,.44)
                    b.append(loft([p,add(p,(s*.030,.014,-.006)),add(p,(s*.063,.008,.003))],
                          [(.017,.012),(.012,.009),(.001,.001)],max(3,t-4),max(1,j-3),SLATE,armor))
                g.geo(h,a);g.geo(ko,b);g.geo(f,fgeo)
    else:
        # Digitigrade biped: narrow waist, robust legs, shoulder and pelvis
        # rotate in opposition. The long muscular tail is rigged in six pieces.
        pelvis=[plate((0,-.021,-.056),(.193,.149,.160),n,k,SCALE,flex,2)]
        g.geo(body,pelvis)
        chest=g.node('Chest_Spine',(0,.108,.008),body,'shell')
        cr=[loft([(0,-.095,-.031),(0,.01,-.013),(0,.116,.045),(0,.208,.115),(0,.254,.152)],
                 [(.139,.115),(.178,.126),(.218,.160),(.198,.152),(.095,.099)],
                 n,k,SCALE,flex,.083)]
        for i,q in enumerate([.030,.109,.172] if not far else [.117]):
            cr.append(shard((0,q,-.113+q*.40),.137,.065,.104,max(3,t-1),max(1,j-1),SLATE if i%2 else RUST,armor,i))
            if extra:
                for d in [-1,1]:
                    cr.append(shard((d*.109,q,-.078+q*.45),.063,.052,.071,max(3,t-2),max(1,j-2),SLATE,armor,d+i))
        g.geo(chest,cr)
        neck=g.node('Neck',(0,.206,.119),chest)
        g.geo(neck,[loft([(0,-.051,-.038),(0,.037,.023),(0,.123,.085)],
                [(.155,.154),(.135,.111),(.117,.092)],max(4,t),j,SCALE,flex,.10)])
        ceph=g.node('Brow',(0,.079,.095),neck,'head')
        head=[loft([(0,-.009,-.084),(0,.017,.030),(0,.000,.133),(0,-.035,.232),(0,-.041,.245)],
              [(.088,.085),(.132,.111),(.117,.073),(.068,.046),(.046,.028)],n,k,SCALE,flex,.083),
              shard((0,.056,.095),.123,.049,.143,max(3,t-1),max(1,j-1),SLATE,armor,11)]
        for s in [-1,1]:
            head.append(plate((s*.111,.037,.10),(.022,.018,.027),max(4,t-2),max(1,j-2),(.338,.177,.021),eye))
            head.append(loft([(s*.095,.038,.042),(s*.112,.121,.067),(s*.133,.200,.151),(s*.115,.243,.233)],
                         [(.046,.040),(.043,.038),(.024,.023),(.001,.002)],
                         max(4,t),max(2,j),IVORY,light,.09))
            if not far:
                head.append(shard((s*.081,.071,.111),.060,.032,.082,max(3,t-1),max(1,j-1),SLATE,armor,s+5))
        g.geo(ceph,head)
        jaw=g.node('Lower_Jaw',(0,-.046,.018),ceph);jaws.append((1,jaw))
        chin=[loft([(0,.004,-.066),(0,-.037,.027),(0,-.039,.123),(0,-.024,.213),(0,-.012,.233)],
               [(.069,.041),(.103,.042),(.091,.039),(.057,.025),(.019,.015)],max(4,t),j,SCALE,flex,.047)]
        if extra:
            for s in [-1,1]:
                for i in range(3):
                    a=(s*(.089-.011*i),-.017,.077+.042*i)
                    chin.append(loft([a,add(a,(0,.020,.004)),add(a,(-s*.011,.035,-.001))],
                          [(.011,.010),(.007,.007),(.001,.002)],max(3,t-4),max(1,j-2),IVORY,light))
        g.geo(jaw,chin)
        prev=body
        lengths=[.253,.219,.189,.164,.132,.106];rs=[.133,.119,.095,.071,.049,.026,.001]
        for i,L in enumerate(lengths):
            pivot=(0,-.025,-.131) if i==0 else (0,-.021 if i in [1,2] else .004,-lengths[i-1])
            nd=g.node('Tail_'+str(i+1),pivot,prev,'tail' if i==0 else None)
            a,b=rs[i:i+2];prev=nd;tails.append(nd)
            q=[loft([(0,.007,.030),(0,-.008,-.102 if i<3 else -L*.43),(0,-.021,-L)],
              [(a,a*.88),((a+b)*.53,(a+b)*.48),(b,b*.87)],max(3,t),max(1,j),SCALE,flex,.091)]
            if (not far or i<2) and i<5:
                q.append(shard((0,a*.67,-L*.36),a*.78,a*.45,L*.39,max(3,t-2),max(1,j-2),SLATE,armor,i))
            g.geo(nd,q)
        for s,ss in [(-1,'L'),(1,'R')]:
            hip=(s*.122,.437,-.044);knee=(s*.198,.255,.090);foot=(s*.228,.087,-.059)
            A=sub(knee,hip);B=sub(foot,knee)
            h=g.node(ss+'_Femur',sub(hip,origin),body,'left' if s<0 else 'right')
            ko=g.node(ss+'_Hock',A,h)
            f=g.node(ss+'_Foot',B,ko)
            legs.append((s,0,hip,foot,A,B,h,ko,f))
            thigh=[tapered(A,[(.123,.129),(.134,.118),(.110,.093),(.065,.068)],t+int(extra),j,SCALE,flex,.11)]
            shank=[tapered(B,[(.061,.060),(.076,.067),(.053,.053),(.045,.044)],t,j,SCALE,flex,.11)]
            if not far:
                thigh.append(shard(mul(A,.23),.108,.067,.112,max(3,t-1),max(1,j-1),RUST,armor,s))
                shank.append(shard(mul(B,.33),.065,.051,.082,max(3,t-1),max(1,j-1),SLATE,armor,s+4))
            g.geo(h,thigh);g.geo(ko,shank)
            toes=[loft([(0,.022,-.036),(0,-.025,.019),(0,-.047,.117),(0,-.049,.194)],
                [(.044,.052),(.061,.042),(.079,.033),(.047,.024)],max(4,t),max(2,j),SCALE,flex,.091)]
            for i in range(1 if far else 3):
                x=(i-(0 if far else 1))*.043
                toes.append(loft([(x,-.036,.146),(x*1.2,-.056,.210),(x*1.43,-.084,.264-abs(x)*.62)],
                          [(.019,.026),(.016,.014),(.001,.001)],max(3,t-4),max(1,j-2),IVORY,light))
            g.geo(f,toes)
            # The short arms are not legs. Their elbow bends and fingers
            # rake inward without taking over the default game's hitboxes.
            start=(s*.164,.147,.103);E=(s*.085,-.163,.023);H=(s*.022,-.101,.111)
            a=g.node(ss+'_Shoulder',start,chest);b=g.node(ss+'_Elbow',E,a);c=g.node(ss+'_Claws',H,b)
            forearms.append((s,a,b,c))
            g.geo(a,[tapered(E,[(.075,.071),(.072,.067),(.054,.052),(.038,.031)],t,j,RUST,flex,.07)])
            g.geo(b,[tapered(H,[(.041,.044),(.045,.039),(.031,.034),(.023,.027)],max(3,t-1),max(1,j-1),SCALE,flex,.10)])
            hand=[plate((0,-.018,.011),(.034,.044,.047),max(3,t-2),max(1,j-2),SCALE,flex)]
            for i in range(1 if far else 2):
                x=s*(i-.5)*.029
                hand.append(loft([(x,-.028,.030),(x,-.058,.051),(x-s*.009,-.077,.055)],
                             [(.013,.012),(.010,.007),(.002,.001)],max(3,t-3),max(1,j-2),IVORY,light))
            g.geo(c,hand)
    for name,duration in [('Idle',2.05),('Walk',1.06),('Run',.68),('Attack',.97),('Hit',.22),('Death',1.13)]:
        sz=max(16,round(duration*48));ts=[i*duration/sz for i in range(sz+1)];tr={}
        for i in range(sz+1):
            u=i/sz;phi=TAU*u; walk=name in ('Walk','Run');fast=name=='Run'
            prep=soften(u/.35)*(1-soften((u-.37)/.22)) if name=='Attack' else 0
            snap=soften((u-.45)/.14)*(1-soften((u-.60)/.36)) if name=='Attack' else 0
            flinch=math.sin(math.pi*u)*(1-u) if name=='Hit' else 0
            fall=soften(u/.85) if name=='Death' else 0
            gy=(.023 if fast else .012 if walk else .006)*math.cos(phi*(2 if walk else 1))*(1-fall)
            gy+=.057*prep-.039*snap-.107*flinch-(.286 if spider else .318)*fall
            side=(.055 if spider else .089)*math.sin(phi)*(1-fall)+.19*flinch+(.29 if spider else .48)*fall
            turn=(.034 if spider else .111)*math.sin(phi)*(1-fall)-.14*flinch+.19*fall
            pitch=(-.140*prep+.102*snap) if spider else (-.074*prep+.24*snap)
            pitch+=.25*flinch+(0.05 if spider else .71)*fall
            def set_(nd,key,val):tr.setdefault((nd,key),[]).append(val)
            def rotation(x=0,y=0,z=0):return qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x))
            def rot(nd,x=0,y=0,z=0):set_(nd,'rotation',rotation(x,y,z))
            base=rotation(pitch,turn,side)
            set_(body,'translation',add(origin,(0,gy,0)));set_(body,'rotation',base)
            if spider:
                rot(ceph,-.194*prep+.231*snap-.17*flinch+.18*fall,.051*math.sin(phi+.2)*(1-fall),.13*fall)
                rot(ped,.094*math.sin(phi)*(1-fall)-.08*snap,.087*math.cos(phi)*(1-fall),-.19*fall)
                rot(abdomen,-.075*math.cos(phi)*(1-fall)+.08*flinch,.06*math.sin(phi-.4)*(1-fall),.24*fall)
            else:
                rot(chest,-.117*prep+.21*snap-.215*fall,-.68*turn,.16*flinch-.24*fall)
                rot(neck,-.25*prep+.19*snap+.32*flinch+.21*fall,.10*math.sin(phi+.24)*(1-fall),-.14*fall)
                rot(ceph,-.17*prep+.22*snap-.04*flinch+.18*fall,-.06*math.sin(phi)*(1-fall),.18*fall)
                for a,nd in enumerate(tails):
                    rot(nd,.065*math.sin(phi-a*.68)*(1-fall)+.07*prep-.11*snap-.07*fall,
                      (.16 if walk else .065)*math.cos(phi-a*.63)*(1-fall)+.092*snap+.15*fall,.22*fall if a==0 else 0)
                for s,a,b,c in forearms:
                    wiggle=(.36 if fast else .19 if walk else .07)*s*math.cos(phi)
                    rot(a,wiggle*(1-fall)-.79*prep-.31*snap+.43*fall,s*(.28*prep-.20*snap),s*(.07+.17*flinch+.22*fall))
                    rot(b,-.13+.31*prep-.71*snap+.32*flinch-.32*fall,s*.15*prep)
                    rot(c,.064*math.sin(phi)*(1-fall)+.20*prep-.45*snap-.33*fall)
            for s,nd in jaws:
                if spider:rot(nd,.075*math.sin(phi)*(1-fall),s*(.058+.51*prep-.07*snap+.24*fall),.26*s*fall)
                else:rot(nd,.049*math.sin(phi)*(1-fall)+.68*prep-.07*snap+.21*flinch+.32*fall)
            for s,l,hip,foot,A,B,h,ko,f in legs:
                step=(u+(.5 if (s>0)==(l%2==0) else 0))%1
                stance=.57 if fast else .61
                sweep=step/stance if step<stance else 1-soften((step-stance)/(1-stance))
                lift=0 if step<stance else math.sin(math.pi*(step-stance)/(1-stance))**1.22
                stride=(.36 if fast else .18) if walk else 0
                up=(.142 if fast else .077)*lift if walk else 0
                thrust=(.152*snap-.08*prep) if l==0 else -.033*snap
                x=foot[0]*(1+(.18 if spider else .43)*fall)
                z=foot[2]+stride*(.5-sweep)+thrust+(.114 if l%2==0 else -.1)*fall
                dst=(x,foot[1]+up+max(0,thrust)*.43, z)
                local=add(origin,rotate(sub(sub(dst,(0,gy,0)),origin),inv(base)))
                r1,r2,r3=leg_angles(hip,local,A,B)
                set_(h,'rotation',r1);set_(ko,'rotation',r2);set_(f,'rotation',qmul(r3,axisq((1,0,0),up*1.8)))
        g.anim(name,ts,[(nd,ch,v) for (nd,ch),v in tr.items()])
    g.write(path)
    print(json.dumps(dict(stem=path.stem,triangles=g.tris,joints=len(g.data['nodes']),tracks=len(g.data['animations'][0]['channels']))))

if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
    for model,spider in [('city_spider',True),('twinhorn_beast',False)]:
        texture=texture_set(not spider)
        for level in ['highpoly','4000','1500','400']:
            build(dest/(model+'_'+level+'.glb'),level,spider,texture)
