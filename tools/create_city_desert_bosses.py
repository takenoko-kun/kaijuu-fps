#!/usr/bin/env python3
"""Metre-scale colossal city beast and imperial scorpion, with exact cross-LOD rigs."""
import json
import math
import random
import sys
from pathlib import Path

from create_early_colossi import ColossusGlb
from create_grassland_boss import TAU, add, sub, mul, mix, unit, inv, qmul, rotate, axisq, soften, surface, loft, plate, png
from create_forest_creatures import leg_angles


def textures(city):
    n=320; randomizer=random.Random(24065 if city else 25120)
    heights=[]; colors=[]
    for j in range(n):
        hs=[]; cs=[]
        for i in range(n):
            x,y=i/n*TAU,j/n*TAU
            f=.72*math.sin(3*x+2*y)+.5*math.cos(4*x-3*y)
            bed=math.sin((15 if city else 10)*y+2*x+f)
            veins=max(0,1-abs(bed)*14)**2
            cracks=max(0,1-abs(math.cos(11*x-13*y+.94*f))*9)**2
            zone=.75*math.sin(3*x+5*y)*math.cos(6*y-x)+.25*math.sin(7*x+2*y)
            grit=(randomizer.random()-.5)*.12+.034*math.sin(53*x-61*y)
            h=.66+.119*zone+.092*math.cos(bed*4+f)+grit-.28*veins-.17*cracks
            v=145+112*h-37*veins-20*cracks
            deposit=max(0,zone+.11)*(1-cracks)*(1-veins)
            hs.append(h);cs.append((v+(14 if city else 25)*deposit,v-(8 if city else 17)*deposit,v-(21 if city else 39)*deposit))
        heights.append(hs); colors.append(cs)
    def c(v):return int(max(0,min(255,v)))
    def base(x,y):return tuple(c(v) for v in colors[y][x])
    def normal(x,y):
        sx=heights[y][(x-1)%n]-heights[y][(x+1)%n]
        sy=heights[(y-1)%n][x]-heights[(y+1)%n][x]
        return tuple(c(127.5*(1+v)) for v in unit((1.2*sx,1.2*sy,1)))
    def orm(x,y):
        h=heights[y][x];return 255,c(242-56*h),c(176+53*h)
    return [png(n,im) for im in (base,normal,orm)]


class Bench:
    def __init__(self,tex,metres,tier,city):
        self.g=ColossusGlb(tex,metres);self.city=city
        self.high=tier=='highpoly';self.near=tier=='15000';self.far=tier=='1000'
        self.detail=self.high or self.near
        self.n,self.k,self.t,self.j=({
             'highpoly':(42,28,23,18),'15000':(18,10,9,5),
             '5000':(12,7,6,3),'1000':(6,3,4,2)
        } if city else {
             'highpoly':(41,26,20,16),'15000':(17,9,8,5),
             '5000':(11,6,6,3),'1000':(6,3,4,2)
        })[tier]
        g=self.g
        self.shell=g.material('Slate with eroded laminae' if city else 'Sand-worn amber chitin',.135 if city else .235,.85 if city else .68)
        self.edge=g.material('Cleaved slate edge' if city else 'Sienna edge enamel',.15,.78)
        self.hide=g.material('Basalt hide' if city else 'Flexible sand-dark sinus',.018,.95)
        self.bone=g.material('Old ivory' if city else 'Obsidian brown tip',.059,.81)
        self.eye=g.material('Ochre eyes' if city else 'Garnet eyes',.13,.65,(.24,.052,.005) if city else (.19,.014,.005))
        self.core=g.material('Soft mantle under chipped armour',.037,.63,(.33,.052,.006))
        tint=([(.19,.20,.22),(.27,.255,.225),(.29,.237,.174),(.34,.30,.237),(.51,.29,.068),(.32,.142,.068)] if city else
              [(.44,.213,.070),(.46,.207,.060),(.21,.096,.054),(.26,.081,.049),(.38,.074,.038),(.45,.146,.05)])
        for m,t in zip((self.shell,self.edge,self.hide,self.bone,self.eye,self.core),tint):
            g.data['materials'][m]['pbrMetallicRoughness']['baseColorFactor'][:3]=t
        g.data['materials'][self.shell]['normalTexture']['scale']=1.34
        self.legs=[]
    def tube(self,p,rad,col,mat,amount=0):
        a,b=(self.n,self.k) if amount==1 else (max(3,self.t-3),max(1,self.j-2)) if amount==-1 else (self.t,self.j)
        return loft(p,rad,a,b,col,mat,.15 if mat in (self.shell,self.edge) else .06)
    def oval(self,p,rad,col,mat,amount=0):
        a,b=(self.n,self.k) if amount==1 else (max(3,self.t-3),max(1,self.j-2)) if amount==-1 else (self.t,self.j)
        return plate(p,rad,a,b,col,mat,2 if mat==self.shell else 1 if mat==self.hide else 0)
    def slab(self,p,rad,col,mat,seed,amount=0,slant=0):
        # Offset, asymmetric chipped lamina with tension bands instead of a sphere.
        a,b=(self.n,self.k) if amount==1 else (max(3,self.t-3),max(1,self.j-2)) if amount==-1 else (self.t,self.j)
        def shape(u,v):
            t=u*TAU;w=(v-.5)*math.pi;h=math.sin(w);r=max(.0001,math.cos(w))**.69
            x=math.cos(t);z=math.sin(t);edge=max(0,1-abs(h-.08)*5)
            dent=max(0,1-abs(math.sin(3*t+8*w+seed*.622))*13)**2
            chip=(1+.07*math.sin(5*t+seed)+.03*math.sin(11*t+w)-.14*edge*dent)
            split=.16*math.sin(3*t+seed)*max(0,h)**2+.073*math.sin(7*t-w)*edge
            power=lambda x,k:math.copysign(abs(x)**k,x)
            # Sheet-like armour strata rise as jagged overlapping crests. They are
            # wedge-shaped in section, not a collection of rounded beads.
            ledge=soften((h+.12)/.79)
            shatter=(.08 if self.city else .047)*math.sin(t*13+seed)*r
            a0=power(x,.47 if self.city else .57)*r**.64*chip*(1-.48*max(h,0))+slant*h
            a1=power(h,.73)+split+.12*z*r-.20*edge*dent+shatter-.22*max(0,-z)*ledge
            a2=power(z,.63)*r*chip-(.49 if self.city else .29)*ledge-.09*(1-h)
            shade=.69+.19*math.sin(3*w+1.3*t+seed)-.25*dent+.23*max(0,h)+.16*edge
            return add(p,(a0*rad[0],a1*rad[1],a2*rad[2])),shade
        return surface(a,b,shape,col,mat,True)
    def link(self,d,r0,r1,col,mat,amount=0):
        return self.tube([mul(d,f) for f in (-.12,.08,.39,.72,1.03,1.13)],
             [(r0*.66,r0*.60),(r0,r0*.94),(.77*r0+.23*r1,.64*r0+.32*r1),
              (.42*r0+.59*r1,.33*r0+.63*r1),(r1,r1*.92),(r1*.65,r1*.64)],col,mat,amount)
    def leg(self,base,origin,side,i,hip,knee,ankle,radii,tones,city):
        dark,armor,edge,ivory=tones;g=self.g;s=side
        a0,b0=sub(knee,hip),sub(ankle,knee);k='L' if side<0 else 'R'
        f=g.node(f'{k}_Leg_{i+1}_Femur',sub(hip,origin),base,'left' if s<0 else 'right')
        j=g.node(f'{k}_Leg_{i+1}_Shin',a0,f)
        p=g.node(f'{k}_Leg_{i+1}_Foot',b0,j)
        r0,r1,r2=radii
        upper=[self.link(a0,r0,r1,dark,self.hide)];lower=[self.link(b0,r1,r2,edge if not city else dark,self.edge if not city else self.hide)]
        for k0 in range(6 if self.high else 4 if self.near else 2 if not self.far else 1):
            q=add(mul(a0,.15+k0*.105),(s*r0*.53,.015,-.010))
            upper.append(self.slab(q,(r0*.69,r0*.51,r0*.82),armor,self.shell,k0+i,.0,s*.1))
        for k0 in range(5 if self.high else 3 if self.near else 2 if not self.far else 0):
            q=add(mul(b0,.20+k0*.147),(s*r1*.31,.007,r1*.26))
            lower.append(self.slab(q,(r1*.84,r1*.57,r1*.83),edge if k0%3==1 else armor,self.edge,k0+i,0))
        y=ankle[1]
        if city:
            foot=[self.tube([(0,.025,-.071),(0,.016,-.019),(0,-.001,.053),(0,-.005,.107),(0,-.008,.139)],
                         [(.046,.023),(.078,.039),(.092,.030),(.094,.023),(.084,.017)],dark,self.hide)]
            digits=(-1,1) if self.far else (-1,0,1) if not self.detail else (-1.5,-.5,.5,1.5)
            for ii in digits:
                x=ii*(.042 if len(digits)<4 else .046)
                foot.append(self.tube([(x,.004,.064),(x*1.13,-.009,.111),
                    (x*1.22,-y+.006,.184-.012*abs(ii))],[(.027,.020),(.024,.017),(.002,.001)],ivory,self.bone,-1 if not self.high else 0))
        else:
            foot=[self.tube([(0,.027,-.025),(s*.011,.012,-.008),(s*.022,-.009,.018),(s*.035,-y+.002,.052)],
                    [(.017,.016),(.022,.014),(.015,.010),(.002,.002)],ivory,self.bone)]
            if not self.far:
                foot.append(self.tube([(0,.009,.006),(s*.018,-.005,.020),(s*.009,-y+.003,.064)],
                    [(.010,.010),(.009,.009),(.002,.002)],edge,self.edge,-1))
        g.geo(f,upper);g.geo(j,lower);g.geo(p,foot)
        self.legs.append((s,i,hip,ankle,a0,b0,f,j,p))


def city_asset(b):
    g=b.g; root=g.node('Skyscraper_Colossus_Root')
    o=(0,.394,-.094); mass=g.node('Pelvis_Weight',o,root)
    chest=g.node('Hunched_Thorax',(0,.121,.050),mass)
    shell=g.node('Carapace',(0,0,0),chest,'shell')
    neck=g.node('Forward_Nape',(0,.103,.100),chest); head=g.node('Block_Skull',(0,.069,.109),neck)
    hood=g.node('Head_Armor',(0,0,0),head,'head'); jaw=g.node('Lower_Jaw',(0,-.039,.025),head)
    amber=(.49,.19,.026); dark=(.146,.133,.122); hide=(.236,.217,.182)
    slate=(.212,.226,.241); edge=(.310,.301,.274); ivory=(.348,.318,.257); ox=(.245,.175,.118)
    g.geo(mass,[b.tube([(0,-.15,-.047),(0,-.102,-.065),(0,-.015,-.050),(0,.071,-.003),(0,.15,.071)],
            [(.10,.078),(.182,.102),(.208,.121),(.187,.121),(.116,.099)],dark,b.hide,1)])
    body=[b.tube([(0,-.206,.017),(0,-.116,.016),(0,-.022,.018),(0,.089,.028),(0,.148,.046)],
            [(.091,.074),(.157,.096),(.215,.132),(.241,.160),(.120,.093)],hide,b.hide,1)]
    shellg=[b.slab((0,.122,-.101),(.235,.196,.203),slate,b.shell,2,1)]
    for s in (-1,1):
        body.append(b.tube([(s*.055,-.191,.071),(s*.075,-.091,.092),(s*.128,.018,.126),(s*.209,.082,.106)],
                    [(.015,.011),(.035,.012),(.058,.028),(.054,.022)],hide,b.hide))
        for i in range(9 if b.high else 6 if b.near else 3 if not b.far else 1):
            y=-.161+.029*i
            body.append(b.tube([(s*.039,y,.115),(s*(.071+.010*i),y+.010,.126),
                           (s*(.127+.008*i),y+.025,.098)],[(.004,.004),(.017,.007),(.010,.003)],
                           hide,b.hide,-1))
        for i,(x,y,z,rx,ry,rz) in enumerate([
          (.178,.164,.030,.119,.081,.153),(.210,.120,-.048,.105,.102,.148),
          (.195,.078,-.164,.116,.108,.141),(.168,.034,-.228,.095,.073,.123),
          (.123,-.033,-.252,.082,.066,.097),(.120,.188,-.141,.094,.112,.111)][::2 if b.far else 1]):
            p=(s*x,y,z)
            shellg.append(b.slab(p,(rx,ry,rz),slate if i<3 else edge,b.shell,i+s,1 if b.high and i<2 else 0,-s*.29))
            if not b.far:
                shellg.append(b.slab(add(p,(s*.024,-.026,-.012)),(rx*.83,ry*.56,rz*.85),edge,b.edge,i-4,-1,s*.21))
            if b.detail:
                for j in range(3 if b.high else 2):
                    q=add(p,(s*rx*(.33+.18*j),ry*.64,-rz*(.11+.14*j)))
                    shellg.append(b.tube([add(q,(-s*rx*.58,.011,.032)),q,add(q,(s*rx*.44,-.030,-.041))],
                        [(.003,.002),(.008,.006),(.001,.001)],ox,b.edge,-1))
    for i,(y,z) in enumerate(((.250,-.130),(.213,-.218),(.158,-.260),(.102,-.296),(.033,-.318))):
        if i%2 and b.far:continue
        shellg.append(b.slab((0,y,z),(.080-i*.008,.089-i*.009,.118-i*.009),edge,b.edge,i*3,0,.16*(-1)**i))
    g.geo(chest,body);g.geo(shell,shellg)
    weak=g.node('Exposed_Core',sub((0,.52,-.10),o),mass,'core')
    g.geo(weak,[b.oval((0,.015,0),(.152,.125,.18),(.42,.111,.036),b.core,1),
                b.oval((0,.055,-.102),(.102,.092,.071),(.62,.189,.043),b.core)])
    g.geo(neck,[b.tube([(0,-.056,-.074),(0,-.003,-.016),(0,.021,.056),(0,.005,.118)],
                    [(.108,.077),(.142,.115),(.100,.089),(.083,.062)],dark,b.hide)])
    skull=b.tube([(0,.009,-.085),(0,.016,-.021),(0,-.004,.070),(0,-.017,.134),(0,-.020,.161)],
          [(.103,.069),(.131,.085),(.113,.058),(.089,.039),(.062,.026)],hide,b.hide,1)
    skullg=[skull];hoodg=[
        b.slab((0,.049,.021),(.141,.062,.116),slate,b.shell,4,1,.08),
        b.slab((0,.047,.130),(.086,.037,.072),edge,b.edge,8)]
    jawg=[b.tube([(0,-.008,-.064),(0,-.015,.014),(0,-.015,.073),(0,-.003,.123)],
          [(.113,.041),(.108,.042),(.096,.029),(.067,.021)],hide,b.hide,1)]
    for s in [-1,1]:
        skullg.append(b.oval((s*.133,.018,.093),(.016,.012,.019),amber,b.eye))
        skullg.append(b.oval((s*.061,-.015,.152),(.022,.016,.015),dark,b.hide,-1))
        hoodg.append(b.slab((s*.101,.041,.085),(.057,.034,.074),slate,b.shell,s,0,-s*.23))
        for i in range(8 if b.high else 5 if b.near else 3 if not b.far else 1):
            q=(s*(.105-i*.006),.012,.031+i*.011)
            jawg.append(b.tube([q,add(q,(-s*.004,.018,.002)),add(q,(-s*.010,.038,.009))],
                [(.010,.008),(.007,.006),(.001,.001)],ivory,b.bone,-1))
    g.geo(head,skullg);g.geo(hood,hoodg);g.geo(jaw,jawg)
    arms=[]; digits=[]
    for s in [-1,1]:
        k='L' if s<0 else 'R'
        shapes=[(s*.205,.089,.028),(s*.323,-.030,.093),
                (s*.341,-.195,.184),(s*.341,-.262,.223)]
        a,el,wr,kn=shapes
        va,vb,vc=sub(el,a),sub(wr,el),sub(kn,wr)
        aa=g.node(k+'_Arm_Shoulder',a,chest);bb=g.node(k+'_Arm_Elbow',va,aa)
        cc=g.node(k+'_Hand',vb,bb)
        upper=[b.link(va,.095,.064,dark,b.hide,1)]
        lower=[b.link(vb,.064,.047,dark,b.hide,1)]
        g.geo(cc,[b.link(vc,.052,.054,hide,b.hide),
                 b.slab((0,-.037,.027),(.061,.048,.069),edge,b.edge,30)])
        for i in range(8 if b.high else 4 if b.near else 2 if not b.far else 1):
            for arr,axis,r,shift in ((upper,va,.087,.037),(lower,vb,.063,.029)):
                q=add(mul(axis,.06+i/max(4,9 if b.high else 5)*.71),(s*shift,.001,.007))
                arr.append(b.slab(q,(r*.65,r*.59,r*.80),slate if i<2 else edge,b.shell,2*i+s))
        g.geo(aa,upper);g.geo(bb,lower)
        for i,n in enumerate((-1,0,1)):
            q=add(vc,(n*.039,-.004,.017-abs(n)*.009))
            f=g.node(f'{k}_Finger_{i+1}',q,cc)
            g.geo(f,[b.tube([(0,.012,-.017),(n*.007,-.006,.021),(n*.011,-.045,.043),(n*.004,-.069,.052),
                 (-n*.011,-.081,.039)],[(.025,.022),(.026,.020),(.020,.016),(.012,.009),(.002,.001)],
                 ivory if i==0 else hide,b.bone if i==0 else b.hide)])
            digits.append((s,i,f))
        arms.append((s,aa,bb,cc))
        b.leg(mass,o,s,0,(s*.120,.407,-.098),(s*.227,.200,.021),(s*.224,.034,-.122),
              (.142,.106,.068),(dark,slate,edge,ivory),True)
    tail=[]
    spine=[(0,-.040,-.194),(0,-.058,-.179),(.010,-.068,-.180),(.012,-.043,-.166),
           (.018,-.018,-.132),(.023,-.006,-.116),(.024,.006,-.094)]
    widths=[.152,.129,.103,.081,.057,.038,.017,.003]; prev=mass
    for i,d in enumerate(spine):
        nd=g.node(f'Tail_Armor_{i+1}',(0,-.074,-.174) if i==0 else spine[i-1],prev,'tail' if i==0 else None)
        r=widths[i]; t=widths[i+1]
        parts=[b.link(d,r,t,dark,b.hide,1 if b.high and i<3 else 0)]
        q=add(mul(d,.38),(0,r*.53,0))
        parts.append(b.slab(q,(r*.95,r*.68,abs(d[2])*.68),slate,b.shell,3*i,-1 if b.far else 0))
        if not b.far:
            for s in (-1,1):
                p=add(q,(s*r*.55,-r*.11,-.017))
                parts.append(b.slab(p,(r*.62,r*.49,abs(d[2])*.57),edge,b.edge,2*i+s,-1))
        g.geo(nd,parts);tail.append(nd);prev=nd
    return dict(mass=mass,o=o,chest=chest,neck=neck,head=head,jaw=jaw,arms=arms,digits=digits,tail=tail)


def dune_asset(b):
    g=b.g; root=g.node('Imperial_Scorpion_Root')
    o=(0,.281,-.025);mass=g.node('Sandborne_Thorax',o,root)
    rear=g.node('Abdomen_Flex',(0,-.018,-.192),mass)
    shell=g.node('Carapace',(0,.028,-.063),rear,'shell')
    head=g.node('Eyes_Chelicerae',(0,-.007,.225),mass)
    hood=g.node('Head_Armor',(0,0,0),head,'head')
    mantle=(.204,.094,.038); dark=(.106,.056,.037); chitin=(.337,.142,.044)
    edge=(.448,.241,.086); burnt=(.222,.084,.053); ivory=(.246,.109,.066); eyes=(.59,.046,.009)
    g.geo(mass,[b.tube([(0,-.009,-.255),(0,-.002,-.133),(0,.005,.001),(0,.012,.164),(0,-.006,.257)],
        [(.114,.071),(.170,.109),(.195,.104),(.159,.072),(.088,.054)],dark,b.hide,1)])
    g.geo(rear,[b.tube([(0,.002,-.323),(0,.008,-.257),(0,.021,-.149),(0,.012,.015),(0,.009,.151)],
        [(.058,.052),(.116,.083),(.175,.105),(.191,.112),(.161,.095)],dark,b.hide,1)])
    shellg=[b.tube([(0,.001,-.345),(0,.018,-.271),(0,.075,-.084),(0,.097,.193),(0,.075,.344)],
        [(.071,.056),(.142,.068),(.197,.092),(.214,.075),(.131,.036)],chitin,b.shell,1)]
    for i,(y,z,w,h,l) in enumerate(((.094,.278,.202,.049,.113),(.123,.172,.219,.059,.141),
          (.115,.046,.218,.056,.136),(.099,-.092,.193,.052,.132),(.066,-.214,.161,.044,.124),(.037,-.301,.116,.043,.102))):
        shellg.append(b.slab((0,y,z),(w,h,l),chitin if i%2 else edge,b.shell,i,1 if b.high or (b.near and i<2) else 0,0))
        if not b.far:
            for s in (-1,1):
                p=(s*w*.83,y-.035,z+.008)
                shellg.append(b.slab(p,(w*.29,h*.79,l*.78),mantle,b.edge,i+s,-1,s*.26))
        if b.detail:
            for s in (-1,1):
                for j in range(3 if b.high else 1):
                    p=(s*w*(.49+.15*j),y+h*.57,z+l*.28)
                    shellg.append(b.tube([add(p,(-s*.032,.010,.042)),p,add(p,(s*.030,-.006,-.043))],
                        [(.002,.002),(.008,.007),(.002,.002)],edge if j%3 else burnt,b.edge,-1))
    g.geo(shell,shellg)
    core=g.node('Exposed_Core',sub((0,.410,-.10),o),mass,'core')
    g.geo(core,[b.oval((0,0,0),(.123,.091,.149),(.47,.126,.025),b.core,1),
         b.oval((0,.039,-.016),(.079,.064,.118),(.53,.195,.033),b.core)])
    skull=[b.oval((0,-.006,.001),(.122,.071,.122),dark,b.hide,1)]
    brow=[b.slab((0,.052,.012),(.145,.056,.13),chitin,b.shell,2,1)]
    for s in [-1,1]:
        for i in range(5 if b.detail else 3 if not b.far else 2):
            p=(s*(.034+i*.016),.023+.007*math.sin(i),.103-i*.010)
            d=.016-.0015*i
            skull.append(b.oval(p,(d,.76*d,.84*d),eyes,b.eye,-1))
        brow.append(b.slab((s*.098,.025,.066),(.053,.034,.082),edge,b.edge,s,0,s*.14))
    g.geo(head,skull);g.geo(hood,brow)
    mouth=[]
    for s in (-1,1):
        ch=g.node(('L' if s<0 else 'R')+'_Chelicera',(s*.055,-.021,.055),head)
        g.geo(ch,[b.tube([(0,0,-.039),(s*.014,-.019,.006),(s*.009,-.029,.043),(-s*.010,-.041,.059)],
                  [(.034,.028),(.039,.035),(.024,.019),(.002,.002)],mantle,b.edge)])
        mouth.append((s,ch))
    dims=[(.137,.267,.166,.252,.345,.225,.385,.029,.367),
          (.166,.270,.078,.318,.345,.108,.450,.028,.178),
          (.158,.257,-.043,.317,.323,-.048,.437,.028,-.061),
          (.129,.248,-.173,.253,.289,-.254,.365,.027,-.389)]
    arms=[]; claws=[]
    for s in (-1,1):
        k='L' if s<0 else 'R'
        for i,(hx,hy,hz,kx,ky,kz,ax,ay,az) in enumerate(dims):
            b.leg(mass,o,s,i,(s*hx,hy,hz),(s*kx,ky,kz),(s*ax,ay,az),
              (.057-i*.005,.042-i*.003,.022-i*.002),(dark,chitin,edge,ivory),False)
        sh=(s*.098,-.001,.153); d0=(s*.172,-.015,.207);d1=(s*.093,-.055,.115)
        arm=g.node(k+'_Pincer_Shoulder',sh,mass); fore=g.node(k+'_Pincer_Elbow',d0,arm)
        palm=g.node(k+'_Pincer_Carapace',d1,fore)
        scale=1.09 if s<0 else .95
        g.geo(arm,[b.link(d0,.080,.055,dark,b.hide),
                    b.slab(mul(d0,.48),(.084,.062,.102),chitin,b.shell,s)])
        g.geo(fore,[b.link(d1,.064,.080,mantle,b.edge),
                    b.slab(mul(d1,.37),(.093,.068,.091),edge,b.shell,s)])
        a=[b.tube([(0,.001,-.092),(s*.010,-.006,-.035),(s*.018,.003,.093),(s*.021,-.006,.150)],
            [(scale*.068,.048),(scale*.104,.079),(scale*.131,.102),(scale*.105,.074)],chitin,b.shell,1),
            b.slab((s*.022,.050,.092),(scale*.138,.089,.157),edge,b.shell,s,1,s*.17)]
        if b.detail:
            for i in range(5 if b.high else 3):
                a.append(b.slab((s*(.031+.017*i),.085-.008*i,.086-.021*i),
                   (.073,.048,.095),chitin if i%2 else edge,b.edge,i+s,-1,s*.33))
        g.geo(palm,a);arms.append((s,arm,fore,palm,add(o,sh),d0,d1))
        for j in (-1,1):
            digit=g.node(k+('_Pincer_Outer' if j==1 else '_Pincer_Inner'),
                         (s*j*scale*.077,.022 if j==1 else -.028,.132),palm)
            dd=[(0,0,-.049),(s*j*scale*.034,.016*j,.037),(s*j*scale*.035,-.026*j,.167),
                (s*j*scale*.007,-.052*j,.238),(-s*j*scale*.060,-.024*j,.250)]
            dg=[b.tube(dd,[(.059,.055),(.079*scale,.072),(.050,.055),(.031,.030),(.001,.003)],
                       chitin if j==1 else burnt,b.shell if j==1 else b.edge,1)]
            for i in range(8 if b.high else 5 if b.near else 3 if not b.far else 1):
                p=(s*j*.003,-.018*j,.037+.026*i)
                dg.append(b.tube([p,add(p,(-s*j*.027,-j*.011,.009)),add(p,(-s*j*.048,-j*.016,.019))],
                    [(.016,.016),(.013,.010),(.002,.002)],ivory,b.bone,-1))
            g.geo(digit,dg);claws.append((s,j,digit))
    segs=[(0,.090,-.125),(0,.131,-.123),(0,.154,-.033),(0,.139,.082),
          (0,.076,.142),(0,.014,.175),(0,-.054,.146)]
    widths=[.095,.109,.115,.110,.100,.087,.072,.056]
    prev=rear;tail=[]
    for i,d in enumerate(segs):
        nd=g.node(f'Tail_Armor_{i+1}',(0,.036,-.272) if i==0 else segs[i-1],prev,'tail' if i==0 else None)
        r,t=widths[i:i+2];q=mul(d,.42)
        out=[b.link(d,r,t,dark,b.hide),
              b.slab(add(q,(0,.018,-.025)),(r*1.08,r*.83,r*1.11),edge if i%2==0 else chitin,b.shell,i,1 if b.high and i<4 else 0)]
        if not b.far:
            for s in [-1,1]:
                p=add(q,(r*.61*s,-.008,-.005))
                out.append(b.slab(p,(r*.70,r*.68,r*.95),chitin,b.edge,2*i+s,-1,.30*s))
        g.geo(nd,out);tail.append(nd);prev=nd
    tip=g.node('Curved_Stinger',segs[-1],prev)
    g.geo(tip,[b.tube([(0,.005,-.024),(0,-.015,.041),(0,-.054,.143),(0,-.123,.173),
                      (0,-.194,.162),(0,-.235,.098)],
                     [(.060,.063),(.081,.076),(.064,.068),(.045,.041),(.023,.022),(.001,.001)],burnt,b.bone,1),
          b.slab((0,.019,.021),(.069,.050,.060),edge,b.shell,5)])
    return dict(mass=mass,o=o,rear=rear,head=head,mouth=mouth,arms=arms,digits=claws,tail=tail,tip=tip)


def motion(b,rig,city):
    g=b.g;o=rig['o'];mass=rig['mass']
    def qt(x=0,y=0,z=0):
        return qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x))
    def rise(u,start,end):return soften((u-start)/(end-start))
    clips=[('Idle',3.6),('Walk',2.08 if city else 1.81),('Run',1.28 if city else .97),
           ('Attack',1.79),('Hit',.28),('Death',1.65),('Roar',1.46),('Poison',1.63),('Sweep',1.55),('Shockwave',1.66)]
    # Refinement at the established poison launch: curl the tip to nearly
    # (0,.50,0) in original size units, without moving the simulated projectile.
    poison_release = ((-.100,-.052),(-.150,-.020),(-.147,0),(-.119,-.026),
                      (-.236,-.052),(-.315,-.022),(-.348,-.013),(-.236,.009))
    for name,duration in clips:
        n=max(24,round(duration*47));times=[i*duration/n for i in range(n+1)];curves={}
        for i in range(n+1):
            u=i/n; v=u*TAU; locomotion=name in ('Walk','Run');run=name=='Run'
            stomp=name=='Attack'; sweep=name=='Sweep'; poison=name=='Poison'
            shock=name=='Shockwave'; roar=name=='Roar'; action=stomp or sweep or poison or shock or roar
            preload=rise(u,.035,.40)*(1-rise(u,.415,.59)) if action else 0
            peak=rise(u,.405,.59)*(1-rise(u,.59,.995)) if action else 0
            coil=rise(u,.09,.32)*(1-rise(u,.52,.77)) if action else 0
            cool=rise(u,.59,.88)*(1-rise(u,.88,1)) if action else 0
            hit=math.sin(math.pi*u)**1.64 if name=='Hit' else 0
            fall=rise(u,.16,.96) if name=='Death' else 0
            sway=math.sin(v)*(1-fall)
            dy=(.031 if run and city else .012 if locomotion else .005)*math.cos(v*2)*(1-fall)
            dy+=(.058 if city else .041)*preload-(.032 if stomp else .048 if shock else .008)*peak-.085*hit
            dy-=(.230 if city else .190)*fall
            yaw=(.057 if city else .037)*sway+(.215*preload-.312*peak if sweep else 0)+.16*hit+.217*fall
            roll=(.073 if city and locomotion else .025 if locomotion else .011)*sway
            roll+=(.112 if city else .052)*preload*stomp-.140*peak*stomp+.16*hit+(.75 if city else .48)*fall
            lean=.026*sway-(.199 if stomp else .11)*preload+.16*peak*stomp+.15*peak*shock+.14*hit+.23*fall
            dz=-.042*preload+.054*peak*stomp-.037*hit+.046*fall
            if name=='Death':
                # Bring the heavier shoulder down last; no root sinking beneath the floor.
                dy+=.042*math.sin(math.pi*fall)
            def put(nd,path,value):curves.setdefault((nd,path),[]).append(value)
            def q(nd,x=0,y=0,z=0):put(nd,'rotation',qt(x,y,z))
            M=qt(lean,yaw,roll)
            put(mass,'translation',add(o,(0,dy,dz)));put(mass,'rotation',M)
            if city:
                q(rig['chest'],(.095 if run else .035)*math.sin(v-.9)*(1-fall)-.201*preload+
                  (.192 if stomp or shock else .03)*peak+.16*hit+.22*fall,-yaw*.39+.074*preload, -roll*.37)
                q(rig['neck'],-.229*preload+(.30 if poison else .17)*peak+.109*hit+.18*fall,-yaw*.35,-roll*.22)
                q(rig['head'],.071*math.sin(v-.28)*(1-fall)+(.22 if poison else .07)*peak+.09*fall,
                   -.069*sway-yaw*.18, .074*fall)
                q(rig['jaw'],.19*preload+(.66 if poison or roar else .235)*peak+.11*cool+.13*fall)
            else:
                q(rig['rear'],.045*sway-.108*coil+.096*peak*poison+.10*fall,-yaw*.32,-roll*.24)
                q(rig['head'],-.10*preload+.086*peak+.114*hit+ .069*fall,-yaw*.46)
                for s,nd in rig['mouth']:
                    q(nd,.12*preload+.17*peak,.05*s*sway+s*(.24 if poison else .12)*peak)
                tip_base=qt(.23*coil-.64*peak*poison-.14*peak*stomp+.14*cool-.24*fall)
                tx,ty=poison_release[7]
                put(rig['tip'],'rotation',qmul(tip_base,qt(tx*peak*poison,ty*peak*poison)))
            for arm in rig['arms']:
                s,a,f,p=arm[:4]
                drift=math.sin(v+s*math.pi*.5)
                if city:
                    q(a,(.30 if run else .167 if locomotion else .039)*drift-.39*preload*stomp+.34*peak*stomp+
                        .19*peak*shock-.17*fall,s*.061*sway+s*.347*preload*shock,
                        s*(.040*sway+.106*preload-.076*peak-.12*fall))
                    q(f,-.09*drift-.35*preload-.066*peak+.18*fall,-s*.066*peak,s*.12*preload)
                    q(p,.12*drift-.31*peak+.18*fall,s*.11*preload)
                else:
                    # Keep both pincers above the sand at strike and collapse, even
                    # while the body support changes. The shoulders and elbows solve
                    # against separate moving goals; the jaws themselves stay hinged.
                    H,A,B=arm[4:]
                    F=add(H,add(A,B))
                    target=(F[0]+s*(.047*preload-.046*peak*stomp+.063*fall+.023*drift),
                            max(.180,F[1]+.031*drift+.160*preload-.044*peak*stomp-.050*fall),
                            F[2]+.034*peak*stomp-.077*preload+.030*fall)
                    local=add(o,rotate(sub(sub(target,(0,dy,dz)),o),inv(M)))
                    t0,t1,t2=leg_angles(H,local,A,B)
                    put(a,'rotation',t0);put(f,'rotation',t1)
                    tilt=qt(-.09*sway-.133*coil+.12*peak-.057*fall,
                            s*(.152*preload-.163*peak*stomp),s*.049*fall)
                    put(p,'rotation',qmul(qmul(t2,inv(M)),tilt))
            for s,j,nd in rig['digits']:
                if city:q(nd,.070*math.sin(v-.4*j)+.31*preload+.45*peak*stomp+.27*fall,-s*.04*preload)
                else:
                    gap=.075+.047*math.sin(v-.4*s)*(1-fall)+.49*preload-.038*peak+.20*cool+.11*fall
                    q(nd,-j*.12*gap,s*j*gap,s*j*.052*gap)
            for j,nd in enumerate(rig['tail']):
                bend=math.sin(v-.55*j)*(1-fall)
                if city:
                    q(nd,.046*bend+.082*coil-.074*peak*stomp-.05*fall,
                       (.138 if locomotion else .044)*bend+
                       ((.30-.021*j)*preload-(.49-.025*j)*peak if sweep else 0)+.086*fall,
                       .028*bend-.066*fall)
                else:
                    tail_base=qt(.062*bend+(.071-.008*j)*coil+
                         ((.12+.018*j)*peak-.062*preload if poison else 0)+(.68-.029*j)*fall,
                       (.085 if locomotion else .052)*bend+
                         ((.29-.020*j)*preload-(.48-.03*j)*peak if sweep else 0)+.118*fall,
                       .033*bend-.12*fall)
                    tx,ty=poison_release[j]
                    put(nd,'rotation',qmul(tail_base,qt(tx*peak*poison,ty*peak*poison)))
            for s,k,H,F,A,B,f,j,p in b.legs:
                # City: alternating weight-bearing contacts. Scorpion: staggered eight-foot contacts.
                offset=(.50 if s>0 else 0) if city else ((.261 if run else .215)*k+(.506 if s>0 else 0))%1
                stance=.66 if city and run else .74 if city else .63 if run else .72
                t=(u+offset)%1
                reach=t/stance if t<stance else 1-soften((t-stance)/(1-stance))
                lifted=math.sin(math.pi*(t-stance)/(1-stance))**1.22 if t>stance else 0
                step=(.5-reach)*(.29 if run and city else .195 if city else .225 if run else .136) if locomotion else 0
                raise_=(.118 if run and city else .080 if city else .103 if run else .066)*lifted if locomotion else 0
                if stomp and ((s<0) if city else k==0):
                    lag=(.04 if s>0 else 0)
                    raise_+=(.172 if city else .081)*rise(u,.13+lag,.40+lag)*(1-rise(u,.436,.59))
                    step+=(.121 if city else .066)*peak-.049*preload
                if shock:
                    raise_+=(.054 if city or k<2 else .023)*preload
                    step+=(.059 if city or k<2 else -.019)*peak
                target=(F[0]*(1+.14*peak*shock+.26*fall),F[1]+raise_,F[2]+step-.080*fall*(s if city else k-1.5))
                local=add(o,rotate(sub(sub(target,(0,dy,dz)),o),inv(M)))
                r0,r1,r2=leg_angles(H,local,A,B)
                put(f,'rotation',r0);put(j,'rotation',r1)
                put(p,'rotation',qmul(r2,qt(raise_*(.94 if city else 1.42),0,s*.042*fall)))
        g.anim(name,times,[(nd,key,val) for (nd,key),val in curves.items()])


if __name__=='__main__':
    dst=Path(sys.argv[1]);dst.mkdir(parents=True,exist_ok=True)
    for city,stem,metres in [(True,'skyscraper_colossus',65),(False,'imperial_dune_scorpion',120)]:
        tex=textures(city)
        for tier in ('highpoly','15000','5000','1000'):
            b=Bench(tex,metres,tier,city)
            rig=city_asset(b) if city else dune_asset(b)
            motion(b,rig,city)
            stem0=stem+'_'+tier
            b.g.write(dst/(stem0+'.glb'))
            print(json.dumps(dict(stem=stem0,tris=b.g.tris,joints=len(b.g.data['nodes']),
                                  tracks=len(b.g.data['animations'][0]['channels']))),flush=True)
