#!/usr/bin/env python3
"""The 420m queen and 700m sky devourer: physical metre-space rigged GLBs."""
import json, math, random, sys
from pathlib import Path
from create_city_desert_bosses import Bench
from create_grassland_boss import TAU, add, sub, mul, mix, unit, axisq, qmul, inv, rotate, soften, surface, png
from create_forest_creatures import leg_angles
from create_otherworld_creatures import crystal


def material_maps(queen):
    dim=320; rng=random.Random(28420 if queen else 29700); h=[]; rgb=[]; fissures=[]
    for y in range(dim):
        hs=[]; cs=[]; fs=[]
        for x in range(dim):
            p=x/dim*TAU;v=y/dim*TAU
            twist=1.2*math.sin(p+v)+.7*math.sin(4*p-3*v)+.19*math.cos(8*v-3*p)
            bed=math.sin((15 if queen else 11)*p+(7 if queen else 17)*v+twist)
            rib=max(0,1-abs(bed)*(12 if queen else 16))**2
            pocket=math.cos(3*p+4*v)*math.sin(6*p-3*v)
            split=math.exp(-abs(math.sin(8*p-12*v+.6*twist))*19)*max(0,.57+pocket)
            toolmask=.13*math.cos(19*v+1.5*twist)*math.cos(11*p-4*v)
            grit=.12*(rng.random()-.5)
            val=.62+toolmask+.12*pocket+grit-.296*rib-.185*split
            l=131+126*val-30*rib
            hs.append(val)
            if queen:
                cs.append((l+15*pocket,l-6-15*split,l-18-24*split))
                fs.append((min(255,int(196*split)),min(255,int(77*split)),min(255,int(22*split))))
            else:
                cs.append((l-8,l-9+9*pocket,l+13+17*pocket))
                f=min(1,split**1.6)
                fs.append((int(70*f),int(39*f),int(157*f)))
        h.append(hs);rgb.append(cs);fissures.append(fs)
    def c(v):return int(max(0,min(255,v)))
    def col(x,y):return tuple(c(i) for i in rgb[y][x])
    def normal(x,y):
        slope=((h[y][(x-1)%dim]-h[y][(x+1)%dim])*1.15,(h[(y-1)%dim][x]-h[(y+1)%dim][x])*1.15,1)
        return tuple(c(127.5*(1+t)) for t in unit(slope))
    def mr(x,y): return 255,c(240-h[y][x]*72),c(143+h[y][x]*96)
    return [png(dim,f) for f in (col,normal,mr,lambda x,y:fissures[y][x])]


def palette(b,queen):
    g=b.g
    g.data['textures'].append(dict(source=3))
    sh=g.data['materials'][b.shell]
    sh.update(emissiveTexture=dict(index=3),emissiveFactor=(.36,.31,.20) if queen else (.41,.32,.64))
    colors=[(.215,.093,.098),(.46,.243,.128),(.25,.127,.115),(.50,.379,.211),(.75,.41,.041),(.64,.283,.063)] if queen else [
        (.18,.163,.223),(.29,.254,.362),(.18,.164,.20),(.41,.36,.42),(.46,.24,.78),(.43,.19,.70)]
    for mat,val in zip((b.shell,b.edge,b.hide,b.bone,b.eye,b.core),colors):
        g.data['materials'][mat]['pbrMetallicRoughness']['baseColorFactor'][:3]=val
    g.data['materials'][b.eye]['emissiveFactor']=(.26,.080,.007) if queen else (.16,.053,.31)
    g.data['materials'][b.core]['emissiveFactor']=(.37,.13,.019) if queen else (.19,.06,.38)
    b.ext=g.material('Deep honey wet silk' if queen else 'Dull amethyst growth',.094,.72,(.135,.055,.012) if queen else (.08,.027,.14))
    t=(.74,.435,.18) if queen else (.37,.25,.57)
    g.data['materials'][b.ext]['pbrMetallicRoughness']['baseColorFactor'][:3]=t


def queen_asset(b):
    g=b.g; root=g.node('Hive_Matriarch_Root'); o=(0,.404,-.016)
    mass=g.node('High_Thorax',o,root)
    bone=(.40,.281,.140); bark=(.190,.077,.063); dark=(.115,.048,.045)
    burgundy=(.258,.084,.056); silk=(.411,.229,.103)
    eggs=(.350,.243,.122); eye=(.665,.325,.041)
    back=g.node('Hanging_Abdomen',(0,.018,-.218),mass)
    shell=g.node('Carapace',(0,.032,-.124),back,'shell')
    h=g.node('Crown_Skull',(0,.024,.208),mass)
    hood=g.node('Head_Armor',(0,0,0),h,'head')
    core=g.node('Exposed_Core',sub((0,.410,-.100),o),mass,'core')
    g.geo(core,[b.oval((0,.008,0),(.132,.114,.172),(.552,.223,.062),b.core,1),
        b.oval((0,.050,-.077),(.089,.086,.108),silk,b.ext)])
    g.geo(mass,[b.tube([(0,-.029,-.217),(0,-.021,-.128),(0,.011,.015),(0,.045,.159),(0,.020,.281)],
                      [(.112,.076),(.168,.103),(.205,.131),(.167,.132),(.081,.079)],dark,b.hide,1)])
    drop=g.node('Silken_Clutch',(0,-.112,-.192),back)
    backgeo=[b.tube([(0,.032,.166),(0,-.053,.034),(0,-.102,-.141),(0,-.143,-.343),(0,-.177,-.527),(0,-.150,-.625)],
                 [(.090,.068),(.164,.115),(.217,.163),(.206,.155),(.138,.114),(.019,.027)],dark,b.hide,1)]
    for s in (-1,1):
        for j in range(8 if b.high else 5 if b.near else 3 if not b.far else 2):
            w=j/(7 if b.high else 4 if b.near else 2 if not b.far else 1)
            p=(s*(.093+.061*math.sin(math.pi*w)),-.058-.094*w,.044-.379*w)
            f=(1.-.30*w)
            backgeo.append(b.tube([add(p,(-s*.052,.103,.053)),p,add(p,(s*.046,-.046,-.037))],
                 [(.013,.013),(.023*f,.019*f),(.005,.005)],burgundy,b.edge,-1 if b.far else 0))
    g.geo(back,backgeo)
    clutch=[]
    for s in (-1,1):
       for j in range(7 if b.high else 5 if b.near else 3 if not b.far else 2):
           p=(s*(.077+.018*(j%2)),-.062-.017*math.sin(j*1.2),.048-.068*j)
           clutch.append(b.oval(p,(.058+.001*j,.080-.004*j,.085),eggs if j%3 else silk,b.hide,-1 if not b.detail else 0))
           if not b.far:
              for a in range(2 if b.detail else 1):
                  c=add(p,(s*(.038-.025*a),-.058+.010*a,-.006))
                  clutch.append(b.tube([add(c,(-s*.038,.107,.045)),c,add(c,(s*.046,.083,-.052))],
                       [(.002,.002),(.014,.010),(.002,.002)],bone,b.edge,-1))
    g.geo(drop,clutch)
    covers=[b.tube([(0,.013,-.430),(0,.029,-.295),(0,.067,-.106),(0,.112,.101),(0,.090,.246)],
            [(.050,.036),(.150,.070),(.209,.101),(.220,.104),(.110,.065)],bark,b.shell,1)]
    for s in (-1,1):
        plate_centres=[(.118,.148,.227,.118,.071,.172),(.168,.127,.098,.152,.067,.169),
                       (.181,.082,-.059,.136,.078,.193),(.181,.033,-.205,.133,.067,.161),
                       (.142,-.026,-.323,.122,.061,.142),(.110,-.053,-.403,.094,.041,.107)]
        for j,(x,y,z,rx,ry,rz) in enumerate(plate_centres[::2] if b.far else plate_centres):
            p=(s*x,y,z)
            covers.append(b.slab(p,(rx,ry,rz),burgundy if j%2 else bark,b.shell,2*j+s,1 if b.high and j<3 else 0,-s*.35))
            if not b.far:
                covers.append(b.slab(add(p,(s*rx*.13,-ry*.35,-rz*.057)),(rx*.94,ry*.59,rz*.83),
                                     silk,b.edge,j+s,-1,-s*.21))
                for i in range(5 if b.high else 3 if b.near else 1):
                    c=add(p,(s*(.031+.018*i),ry*.54-i*.006,-.027-i*.016))
                    covers.append(b.tube([add(c,(-s*.067,.018,.090)),c,add(c,(s*.064,-.070,-.071))],
                         [(.004,.002),(.009,.006),(.002,.002)],bone,b.edge,-1))
            if j<3 or b.detail:
                q=add(p,(s*rx*.54,ry*.42,-.037))
                covers.append(b.tube([q,add(q,(s*.023,.038,-.077)),add(q,(s*.043,.004,-.144))],
                            [(.024,.017),(.017,.014),(.001,.001)],burgundy,b.shell,-1))
    g.geo(shell,covers)
    face=[b.tube([(0,.004,-.066),(0,.029,.006),(0,.006,.112),(0,-.027,.183),(0,-.028,.233)],
          [(.081,.070),(.134,.095),(.108,.079),(.072,.056),(.016,.016)],dark,b.hide,1)]
    crest=[b.slab((0,.057,.057),(.139,.076,.118),bark,b.shell,7,1)]
    mouth=[]
    for s,k in [(-1,'L'),(1,'R')]:
        for i in range(6 if b.detail else 4 if not b.far else 3):
            x=.022+.016*i; y=.027+.018*math.sin(i*.71);z=.173-.013*i*i/2
            ed=.014-.001*i
            face.append(b.oval((s*x,y,z),(ed,ed*.85,ed*.90),eye,b.eye,-1))
        for j in range(6 if b.high else 4 if b.near else 3 if not b.far else 2):
            p=(s*(.037+.024*j),.080-.013*j,.077-.033*j)
            d=(s*(.033+.010*j),.228-.014*j,-.057-.023*j)
            crest.append(b.tube([p,add(p,mul(d,.36)),add(p,mul(d,.70)),add(p,d),
                add(p,add(mul(d,1.07),(-s*.020,.001,.071)))],
                [(.033,.020),(.041,.019),(.024,.014),(.010,.008),(.001,.001)],bone if j%3 else burgundy,
                b.edge if j%3 else b.shell))
            if b.detail:
                a=add(p,(s*.034,.011,-.041))
                crest.append(b.slab(a,(.057,.073,.076),burgundy,b.shell,j+s,-1,-s*.38))
        for j in range(2):
            d=g.node(k+('_Chelicera' if j==0 else '_Pedipalp'),(s*(.054+.041*j),-.055+.020*j,.116-.035*j),h)
            mouth.append((s,j,d))
            g.geo(d,[b.tube([(0,0,-.028),(s*.017,-.014,.034),(s*.028,-.069,.085),
               (s*.008,-.122,.093),(-s*.016,-.132,.047)],
               [(.033,.027),(.047,.027),(.032,.021),(.017,.011),(.001,.001)] if j==0 else
               [(.020,.018),(.025,.021),(.019,.014),(.009,.006),(.001,.001)],
               silk if j==0 else burgundy,b.bone if j==0 else b.edge)])
        # Foreleg chisels are separate segments and finish at a narrow contact point.
        dimensions=[(.138,.427,.221,.278,.663,.376,.438,.035,.567),
                    (.177,.452,.111,.385,.722,.200,.594,.028,.260),
                    (.172,.421,-.034,.484,.706,-.166,.653,.024,-.211),
                    (.151,.401,-.177,.414,.627,-.443,.526,.022,-.620)]
        for i,(hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate(dimensions):
            H=(s*hx,hy,hz);K=(s*kx,ky,kz);F=(s*fx,fy,fz);A=sub(K,H);B=sub(F,K)
            fem=g.node(f'{k}_Leg_{i+1}_Femur',sub(H,o),mass,'left' if s<0 else 'right')
            shin=g.node(f'{k}_Leg_{i+1}_Shin',A,fem);foot=g.node(f'{k}_Leg_{i+1}_Foot',B,shin)
            b.legs.append((s,i,H,F,A,B,fem,shin,foot))
            a=.065 if i==0 else .045-i*.004;r=.067 if i==0 else .041-i*.003
            upper=[b.tube([mul(A,x) for x in (-.10,.07,.38,.76,.972,1.066)],
               [(.001,.001),(a,a*.96),(.82*a+.18*r,.72*a+.28*r),
                (r*.96,r*.89),(r*.77,r*.66),(.001,.001)],bark,b.shell)]
            lower=[b.tube([mul(B,u) for u in (-.045,.060,.198,.403,.645,.872,1.056)],
               [(.001,.001),(r*.88,r*.92),(r*1.49,r*1.17),(r*.85,r*.81),
                (r*.63,r*.58),(.020,.019),(.009,.009)],bark,b.hide,1 if b.high and i==0 else 0),
                b.oval((0,-.004,.010),(r*1.03,r*.91,r*1.08),dark,b.hide,-1 if not b.detail else 0)]
            if not b.far:
                k0=add(mul(B,.19),(s*r*.32,.012,.046))
                r0=(r*.86,r*(1.67 if i==0 else 1.20),r*1.49)
                lower.append(b.slab(k0,r0,bark,b.shell,7*i+s,-1 if not b.detail else 0,-s*.31))
            for j in range(7 if b.high else 4 if b.near else 3 if not b.far else 1):
                v=(j+.55)/(8 if b.high else 5 if b.near else 4 if not b.far else 2)
                U=add(mul(A,v),(s*a*.47,.024,-.022))
                V=add(mul(B,v),(s*r*(.59-.21*v),.004,.023))
                upper.append(b.slab(U,(a*.78,a*.55,a*1.23),burgundy if j%3==2 else bark,b.shell,j+s,-1 if not b.near else 0,-s*.32))
                d=add(mul(B,.135+.030*math.sin(j*2.0)),(s*(.054 if i<2 else .027)*(1-v),.027,-.042-.022*(j%2)))
                lower.append(b.tube([V,add(V,mul(d,.36)),add(V,mul(d,.68)),add(V,d)],
                     [(r*.66,r*.43),(r*.48,r*.32),(r*.27,r*.18),(.001,.001)],silk if j%3==0 else burgundy,b.edge,-1))
                if b.detail and j%2==0:
                    p=add(V,(-s*.018,.020,-.019))
                    lower.append(b.tube([p,add(p,mul(d,.41)),add(p,mul(d,.86))],
                        [(.004,.004),(.009,.007),(.001,.001)],bone,b.edge,-1))
            tip=(s*.014,-fy+.002,.074)
            g.geo(fem,upper);g.geo(shin,lower);g.geo(foot,[b.tube([(0,.018,-.030),(s*.002,-.004,.017),
                       (s*.018,-.014,.042),tip],[(.023,.019),(.023,.016),(.013,.012),(.001,.001)],bone,b.bone)])
    g.geo(h,face);g.geo(hood,crest)
    return dict(o=o,mass=mass,back=back,clutch=drop,head=h,mouth=mouth)


def sky_asset(b):
    g=b.g;root=g.node('Sky_Devourer_Root');o=(0,.449,-.096)
    mass=g.node('Load_Bearing_Pelvis',o,root)
    ca=(0,.144,.029);chest=g.node('Tall_Thorax',ca,mass)
    shell=g.node('Carapace',(0,.073,-.021),chest,'shell')
    n1=g.node('Lower_Neck',(0,.172,-.029),chest)
    n2=g.node('High_Neck',(0,.130,.046),n1)
    h=g.node('Wedge_Skull',(0,.058,.143),n2);hp=g.node('Head_Armor',(0,0,0),h,'head')
    jaw=g.node('Split_Lower_Jaw',(0,-.045,.006),h)
    bone=(.325,.267,.256);hide=(.134,.123,.149);dark=(.085,.077,.102)
    rock=(.181,.161,.216); edge=(.263,.213,.318); opt=(.390,.173,.744)
    nub=(.402,.230,.580); glow=(.28,.119,.377)
    core=g.node('Exposed_Core',sub((0,.52,-.100),o),mass,'core')
    g.geo(core,[b.oval((0,.017,0),(.126,.134,.166),glow,b.core,1),
                 b.oval((0,.036,-.081),(.071,.097,.092),opt,b.core)])
    g.geo(mass,[b.tube([(0,-.117,-.059),(0,-.052,-.071),(0,.020,-.040),(0,.106,.001),(0,.177,.020)],
                     [(.104,.083),(.161,.110),(.130,.118),(.104,.088),(.105,.105)],hide,b.hide,1)])
    ribs=[b.tube([(0,-.209,.005),(0,-.110,.006),(0,-.016,.024),(0,.104,.025),(0,.174,.011),(0,.232,.013)],
          [(.094,.084),(.132,.103),(.169,.143),(.207,.147),(.166,.129),(.072,.079)],hide,b.hide,1)]
    for s in (-1,1):
        for j in range(7 if b.high else 4 if b.near else 3 if not b.far else 2):
            n=7 if b.high else 4 if b.near else 3 if not b.far else 2
            v=j/(n-1); p=(s*(.038+.066*v),-.146+.189*v,.114+.035*v)
            ribs.append(b.tube([add(p,(-s*.029,-.065,-.017)),p,add(p,(s*.069,.072,-.042)),add(p,(s*.076,.092,-.122))],
                [(.003,.003),(.017,.012),(.012,.009),(.002,.003)],edge if j%3==1 else hide,b.hide,-1))
            if b.detail or j<=1:
                pos=add(p,(-s*.028,.020,.014))
                ribs.append(b.slab(pos,(.040+.014*v,.058,.019),edge if j%2 else rock,b.shell,j,-1,s*.55))
    plates=[b.tube([(0,-.095,-.124),(0,-.034,-.146),(0,.060,-.145),(0,.155,-.068),(0,.166,.001)],
               [(.084,.059),(.126,.113),(.163,.137),(.188,.103),(.106,.064)],rock,b.shell,1)]
    for s in (-1,1):
        larger=1.18 if s<0 else .88
        for i,(y,z,x,rr) in enumerate(((.139,-.045,.139,.126),(.090,-.135,.154,.136),(.019,-.173,.130,.131),
                                       (.021,.092,.067,.082),(-.056,.092,.056,.073),(-.120,.072,.052,.066))):
            if b.far and i in (2,4):continue
            q=(s*x,y*larger,z)
            plates.append(b.slab(q,(rr*larger,rr*.65*larger,rr*1.12),rock if i<4 else edge,b.shell,i+s,1 if b.high and i<2 else 0,s*.27))
            if not b.far:
                p=add(q,(s*rr*.28,rr*.21,-rr*.24))
                plates.append(b.slab(p,(rr*.85,rr*.70,rr*.83),edge,b.edge,i,-1,s*.36))
        for j in range(12 if b.high else 7 if b.near else 5 if not b.far else 3):
            v=j/(11 if b.high else 6 if b.near else 4 if not b.far else 2)
            root0=(s*(.087+.064*math.sin(v*math.pi)),.041+.084*math.sin(v*math.pi)*larger,-.157+.205*v)
            lift=(.087+.142*math.sin(v*math.pi))*larger
            d=(s*(.050+.034*math.sin(j*1.03)),lift,-.074-.028*(j%3))
            plates.append(crystal(root0,d,(.034+.021*math.sin(v*math.pi))*larger,nub if j%3 else glow,b.ext if j%4==1 else b.shell,j+s,True,5 if not b.far else 4))
            if b.detail:
                p=add(root0,(s*.052,-.019,.017))
                plates.append(crystal(p,add(mul(d,.67),(s*.043,.006,-.028)),.026*larger,edge,b.edge,j+s+4,False,5))
    g.geo(chest,ribs);g.geo(shell,plates)
    g.geo(n1,[b.tube([(0,-.070,-.081),(0,.028,-.041),(0,.071,.021),(0,.121,.041)],
           [(.096,.082),(.106,.102),(.078,.082),(.063,.069)],dark,b.hide,1),
         b.slab((0,.069,-.045),(.084,.078,.087),rock,b.shell,5)])
    g.geo(n2,[b.tube([(0,-.044,-.087),(0,-.011,-.027),(0,.019,.052),(0,.055,.130)],
           [(.067,.068),(.074,.074),(.070,.059),(.053,.051)],hide,b.hide),
         b.slab((0,.023,-.061),(.076,.068,.091),edge,b.edge,6)])
    dome=[b.tube([(0,.001,-.065),(0,.028,.002),(0,.029,.084),(0,.009,.158),(0,-.002,.205)],
         [(.053,.054),(.083,.054),(.074,.041),(.041,.026),(.007,.009)],dark,b.hide,1)]
    blade=[b.slab((0,.047,.066),(.083,.043,.159),rock,b.shell,2,1)]
    jaw_geometry=[b.tube([(0,-.002,-.046),(0,-.016,.019),(0,-.017,.073),(0,-.002,.153)],
                            [(.069,.036),(.080,.044),(.057,.033),(.019,.012)],dark,b.hide,1)]
    for s in (-1,1):
        for i in range(4 if b.detail else 2 if not b.far else 1):
            t=i*.019
            dome.append(b.oval((s*(.072-t*.25),.028-.004*i,.068+t),(.011,.0076,.0092),opt,b.eye,-1))
        for j in range(5 if b.high else 3 if b.near else 2 if not b.far else 1):
            p=(s*(.061+.009*j),.045+.011*j,.037-.022*j)
            d=(s*(.029+.008*j),.064+.009*j,-.172-.022*j)
            blade.append(crystal(p,d,.035 if j==0 else .027,edge if j%2==0 else nub,b.edge if j%2==0 else b.ext,j+s,True,5))
        for j in range(8 if b.high else 5 if b.near else 3 if not b.far else 1):
            p=(s*(.070-.005*j),.008,.036+.014*j)
            jaw_geometry.append(b.tube([p,add(p,(0,.015,.008)),add(p,(-s*.008,.036,.016))],
                [(.010,.008),(.009,.007),(.001,.001)],bone,b.bone,-1))
    g.geo(h,dome);g.geo(hp,blade);g.geo(jaw,jaw_geometry)
    arms=[];digits=[]
    for s,k in [(-1,'L'),(1,'R')]:
        H=(s*(.182 if s<0 else .16),.102 if s<0 else .081,.022)
        K=(s*.291,-.153,.054)
        F=(s*.338,-.377,.150)
        A,B=sub(K,H),sub(F,K)
        arm=g.node(k+'_Arm_Shoulder',H,chest); el=g.node(k+'_Arm_Elbow',A,arm)
        palm=g.node(k+'_Claw_Palm',B,el)
        arms.append((s,H,F,A,B,arm,el,palm))
        upper=[b.link(A,.087 if s<0 else .079,.054,hide,b.hide,1 if b.high else 0)]
        lower=[b.link(B,.062,.039,hide,b.hide,1 if b.high else 0)]
        for j in range(8 if b.high else 5 if b.near else 3 if not b.far else 1):
            v=(j+.4)/(8 if b.high else 6 if b.near else 4 if not b.far else 2)
            for arr,D,L in [(upper,A,.082),(lower,B,.064)]:
                p=add(mul(D,v),(s*L*.49,.008,-.005))
                arr.append(b.slab(p,(L*.64,L*.73,L*.73),rock if j%2==0 else edge,b.shell,j+s,-1 if b.far else 0,s*.22))
                if b.detail:
                    q=add(p,(s*.034,-.037,.023))
                    arr.append(b.tube([add(q,(-s*.019,.065,-.043)),q,add(q,(-s*.005,-.059,.021))],
                             [(.006,.006),(.014,.011),(.001,.002)],edge,b.edge,-1))
        g.geo(arm,upper);g.geo(el,lower)
        g.geo(palm,[b.tube([(0,.031,-.009),(0,-.004,.012),(0,-.038,.029),(0,-.060,.048)],
                   [(.041,.030),(.056,.042),(.055,.026),(.046,.022)],hide,b.hide),
                    b.slab((s*.022,-.026,.037),(.045,.060,.065),rock,b.shell,s)])
        for j in range(4):
            q=(s*(j-1.52)*.031,-.054+.004*abs(j-1.6),.041)
            finger=g.node(f'{k}_Claw_{j+1}',q,palm)
            g.geo(finger,[b.tube([(0,.008,-.018),(s*.006,-.022,.015),(s*.010,-.073,.037),
               (0,-.103,.046),(-s*.009,-.123,.030)],[(.022,.019),(.028,.017),(.014,.014),(.008,.006),(.001,.001)],
                  bone,b.bone)])
            digits.append((s,j,finger))
        b.leg(mass,o,s,0,(s*.120,.445,-.104),(s*.205,.243,-.018),(s*.217,.039,-.126),
              (.100,.076,.066),(hide,rock,edge,bone),True)
    tail=[]
    spine=[(0,-.047,-.187),(0,-.055,-.180),(0,-.070,-.164),(.010,-.057,-.164),
           (.016,-.043,-.155),(.020,-.021,-.126),(.020,-.007,-.108),(.028,.016,-.093)]
    widths=[.123,.108,.088,.070,.058,.045,.030,.017,.003];prev=mass
    for i,d in enumerate(spine):
        nd=g.node('Tail_Armor_'+str(i+1),(0,-.067,-.154) if i==0 else spine[i-1],prev,'tail' if i==0 else None)
        ra,rb=widths[i:i+2];p=mul(d,.48)
        ag=[b.link(d,ra,rb,hide,b.hide,1 if b.high and i<3 else 0),
            b.slab(add(p,(0,ra*.49,-.012)),(ra*.92,ra*.52,abs(d[2])*.77),rock,b.shell,i,-1 if b.far else 0)]
        if i%2==0 or not b.far:
            ag.append(crystal(add(p,(0,ra*.86,-.022)),(.017*(-1)**i,.134-i*.011,-.102+i*.006),ra*.52,nub,b.ext if i%4==1 else b.edge,i,True,5 if not b.far else 4))
        if b.detail:
            for s in (-1,1):
                q=add(p,(s*ra*.61,ra*.32,-.014))
                ag.append(b.slab(q,(ra*.70,ra*.70,abs(d[2])*.75),edge,b.edge,i+s,-1))
        g.geo(nd,ag);tail.append(nd);prev=nd
    return dict(o=o,mass=mass,chest=chest,chest_pos=ca,neck=(n1,n2),head=h,jaw=jaw,arms=arms,digits=digits,tail=tail)


def animate(b,r,queen):
    g=b.g;o=r['o'];mass=r['mass']
    def qt(x=0,y=0,z=0):
        return qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x))
    def bell(u,a,top,z):
        return soften((u-a)/(top-a))*(1-soften((u-top)/(z-top)))
    clips=[('Idle',3.48 if queen else 4.15),('Walk',2.19 if queen else 2.47),('Run',1.46 if queen else 1.68),
           ('Attack',1.68),('Hit',.28),('Death',1.79),('Roar',1.53),('Poison',1.59),('Shockwave',1.73)]
    if not queen:clips.append(('Sweep',1.61))
    for name,duration in clips:
        frames=max(24,round(duration*42));t=[duration*i/frames for i in range(frames+1)];tracks={}
        for i in range(frames+1):
            u=i/frames;v=u*TAU
            walk=name in ('Walk','Run');run=name=='Run';stomp=name=='Attack'
            ray=name=='Poison';shock=name=='Shockwave';sweep=name=='Sweep';roar=name=='Roar'
            atk=stomp or ray or shock or sweep or roar
            charge=bell(u,.055,.393,.59) if atk else 0
            peak=bell(u,.415,.59,1) if atk else 0
            shift=bell(u,.57,.82,1) if atk else 0
            hit=math.sin(u*math.pi)**1.4 if name=='Hit' else 0
            fall=soften((u-.17)/.81) if name=='Death' else 0
            dy=(.019 if run else .010 if walk else .006)*math.cos(v*2)*(1-fall)
            dy+=.094*charge*stomp-.041*peak*stomp-.055*shock*peak-.063*hit-(.237 if queen else .214)*fall
            dz=-.043*charge+.063*stomp*peak-.049*hit+.026*fall
            pitch=.029*math.sin(v)*(1-fall)-.192*charge+.167*stomp*peak+.099*shock*peak+.106*hit+.191*fall
            yaw=.041*math.sin(v-.51)*(1-fall)+(.221*charge-.305*peak)*sweep+.144*hit+.16*fall
            roll=(.027 if queen else .066 if walk else .019)*math.sin(v)*(1-fall)
            roll+=.064*stomp*charge-.105*stomp*peak+.155*hit+(.422 if queen else .612)*fall
            Q=qt(pitch,yaw,roll);shiftV=(0,dy,dz)
            def push(n,key,val):tracks.setdefault((n,key),[]).append(val)
            def rot(n,x=0,y=0,z=0):push(n,'rotation',qt(x,y,z))
            push(mass,'rotation',Q);push(mass,'translation',add(o,shiftV))
            if queen:
                rot(r['back'],.103*math.sin(v-.91)*(1-fall)+.127*charge-.106*peak+.072*fall,
                    -.46*yaw+.044*math.sin(v-.72)*(1-fall),-.61*roll)
                rot(r['clutch'],.075*math.sin(v-1.4)*(1-fall)+.132*charge-.091*peak,.042*math.cos(v-.71),-.305*roll)
                rot(r['head'],-.19*charge+(.22 if ray else .132)*peak+.112*hit+.060*fall,-.64*yaw,.155*fall)
                for s,j,n in r['mouth']:
                    rot(n,(.10+.067*j)*charge+(.58 if ray else .25 if roar else .16)*peak-.07*shift+.134*fall,
                        s*(.046*math.sin(v-j*.41)+(.21 if j==0 else .31)*charge+(.307 if ray else .10)*peak),
                        -.063*s*hit)
            else:
                chestQ=qt(.073*math.sin(v-.57)*(1-fall)-.205*charge+.16*peak*stomp+.20*hit+.211*fall,
                          -.32*yaw+.122*charge*sweep,-.34*roll)
                push(r['chest'],'rotation',chestQ)
                rot(r['neck'][0],-.146*charge+.225*peak*ray+.112*hit+.158*fall,-.39*yaw,.113*fall)
                rot(r['neck'][1],-.128*charge+.132*peak*ray+.171*hit+.160*fall,-.238*yaw,-.223*roll)
                rot(r['head'],.036*math.sin(v)*(1-fall)-.24*charge+.231*peak*ray+.219*fall,-.31*yaw)
                rot(r['jaw'],.123*charge+(.780 if ray or roar else .19)*peak+.093*shift+.191*fall)
                QC=qmul(Q,chestQ);chestWorld=add(add(o,shiftV),rotate(r['chest_pos'],Q))
                for s,H,F,A,B,a,f,p in r['arms']:
                    drift=math.sin(v+s*math.pi*.5)
                    P=add(add(o,r['chest_pos']),F)
                    reachY=P[1]+.024*drift+.210*charge*stomp+.091*charge*shock-.055*fall
                    want=(P[0]+s*(.043*drift+.097*peak*shock+.043*fall),max(.246,reachY),
                          P[2]+(.089 if walk else .023)*drift+.097*peak*stomp+.147*fall)
                    local=rotate(sub(want,chestWorld),inv(QC))
                    ra,rf,rp=leg_angles(H,local,A,B)
                    push(a,'rotation',ra);push(f,'rotation',rf)
                    push(p,'rotation',qmul(qmul(rp,inv(QC)),qt(-.14*peak+.157*fall,s*.157*charge,s*.07*drift)))
                for s,j,n in r['digits']:
                    rot(n,.074*math.cos(v-j*.44)+.248*charge+.584*peak*stomp+.18*fall,s*.044*charge)
                for j,n in enumerate(r['tail']):
                    sw=math.sin(v-j*.56)*(1-fall)
                    rot(n,(.052 if walk else .029)*sw+.083*charge-.089*stomp*peak+.030*fall,
                        (.139 if walk else .069)*sw+((.281-.020*j)*charge-(.427-.022*j)*peak if sweep else 0)+.065*fall,
                        .022*sw-.068*fall)
            for s,k,H,F,A,B,a,f,p in b.legs:
                if queen:
                    off=(k*(.231 if run else .225)+(s>0)*.503)%1
                    support=.67 if run else .75; range_=.156 if run else .105; height=.098 if run else .065
                else:
                    off=.5 if s>0 else 0
                    support=.65 if run else .76; range_=.185 if run else .135; height=.103 if run else .063
                y=(u+off)%1
                slide=y/support if y<support else 1-soften((y-support)/(1-support))
                zstep=range_*(.50-slide) if walk else 0
                lift=height*(math.sin(math.pi*(y-support)/(1-support))**1.31) if walk and y>support else 0
                if stomp and ((k==0) if queen else s>0):
                    delay=.027 if queen and s>0 else 0
                    lift+=(.154 if queen else .190)*bell(u,.085+delay,.386+delay,.59)
                    zstep+=.091*peak-.045*charge
                if shock:
                    lift+=(.065 if k<=1 else .022)*charge
                    zstep+=(.066 if k<1 else -.024)*peak
                want=(F[0]*(1+.106*peak*shock+(.28 if queen else .22)*fall),
                    F[1]+lift,F[2]+zstep+(k-1.5 if queen else s)*.038*fall)
                local=add(o,rotate(sub(sub(want,shiftV),o),inv(Q)))
                qa,qb,qc=leg_angles(H,local,A,B)
                push(a,'rotation',qa);push(f,'rotation',qb)
                push(p,'rotation',qmul(qc,qt(lift*1.12,0,s*.112*fall)))
        g.anim(name,t,[(n,k,l) for (n,k),l in tracks.items()])


if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for queen,stem,metres in [(True,'deep_hive_matriarch',420),(False,'sky_devourer',700)]:
        tex=material_maps(queen)
        for tier in ('highpoly','15000','5000','1000'):
            b=Bench(tex,metres,tier,not queen)
            if queen and tier=='5000': b.t,b.j=7,4
            palette(b,queen)
            r=queen_asset(b) if queen else sky_asset(b)
            animate(b,r,queen)
            b.g.write(out/(stem+'_'+tier+'.glb'))
            print(json.dumps(dict(stem=stem+'_'+tier,tris=b.g.tris,joints=len(b.g.data['nodes']),
                   tracks=len(b.g.data['animations'][0]['channels']))),flush=True)
