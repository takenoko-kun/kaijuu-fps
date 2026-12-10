#!/usr/bin/env python3
"""Articulated Deepwood and Ruined Ward colossi; literal metre-space GLBs."""
import math
import json
import random
import sys
from pathlib import Path

from create_grassland_boss import Glb, TAU, add, sub, mul, qmul, axisq, inv, rotate, soften,     surface, loft, plate, png, unit, mix
from create_forest_creatures import leg_angles
from create_ruins_creatures import shard


class ColossusGlb(Glb):
    """Author with anatomical ratios; write mesh, rest rig and translation keys in metres."""
    def __init__(self,textures,length):
        super().__init__(textures)
        self.metres=length
    def node(self,name,t=(0,0,0),parent=None,tag=None):
        return super().node(name,mul(t,self.metres),parent,tag)
    def geo(self,node,pieces):
        return super().geo(node, [([mul(v,self.metres) for v in p],u,t,c,m) for p,u,t,c,m in pieces])
    def anim(self,name,times,tracks):
        return super().anim(name,times,[(nd,k,[mul(v,self.metres) for v in values] if k=='translation' else values)
                                       for nd,k,values in tracks])


def material_maps(spider):
    n=320
    rng=random.Random(221520 if spider else 233021)
    a=[];rgb=[]
    for j in range(n):
        hs=[];cs=[]
        for i in range(n):
            x,y=i/n*TAU,j/n*TAU
            curl=.63*math.sin(3*x+4*y)+.18*math.sin(8*x-6*y)
            ridge=math.sin((17 if spider else 11)*x+(7 if spider else 19)*y+curl)
            groove=max(0,1-abs(ridge)*(10 if spider else 8))**2
            grain=.05*math.sin(45*x-52*y)+.13*(rng.random()-.5)
            patch=math.cos(4*x-2*y+.7*math.sin(3*y))*math.sin(3*y+2*x)
            layer=math.sin((8 if spider else 17)*x+6*y+2.1*math.cos(2*x-4*y))
            chip=max(0,1-abs(math.cos(layer*4.7+3*y))*21)
            h=.58+.098*math.sin(6*x+7*y)+.10*patch+grain-.30*groove-.14*chip
            hs.append(h)
            v=146+110*h+17*patch-25*groove-23*chip
            stain=max(0,patch-.19)*(1-groove)*(1-chip)
            cs.append((v+(19 if spider else 39)*stain,v-7 if spider else v-13*stain,v-16 if spider else v+7-28*stain))
        a.append(hs);rgb.append(cs)
    def col(v):return round(max(0,min(255,v)))
    def albedo(i,j):return tuple(col(c) for c in rgb[j][i])
    def normal(i,j):
        return tuple(col(127.5*(1+x)) for x in unit(((a[j][(i-1)%n]-a[j][(i+1)%n])*1.25,
            (a[(j-1)%n][i]-a[(j+1)%n][i])*1.25,1)))
    def orm(i,j):return (255,col(241-55*a[j][i]),col(175+47*a[j][i]))
    return [png(n,f) for f in (albedo,normal,orm)]


def author(path,tier,spider,tex):
    high=tier=='highpoly'; near=tier=='15000'; far=tier=='1000'; detail=high or near
    n,k,t,j=({'highpoly':(48,32,27,20),'15000':(18,11,10,6),'5000':(14,8,8,4),'1000':(7,3,5,2)}
           if spider else {'highpoly':(46,30,28,20),'15000':(18,11,10,6),'5000':(14,8,7,4),'1000':(7,3,4,2)})[tier]
    g=ColossusGlb(tex,15 if spider else 30)
    g.data['asset']['generator']='COLOSSUS HUNTER colossus workshop'
    armor=g.material('Fissured iron-bark carapace' if spider else 'Broken ash-slate shield',.12,.84)
    edges=g.material('Sawn chitin and thorn tips' if spider else 'Worn layered plate edges',.19,.78)
    joints=g.material('Weathered flexible joint membrane',.026,.89)
    acc=g.material('Moss and pale fibre' if spider else 'Clay and oxide deposits',.064,.91)
    amber=g.material('Amber optics',.06,.59,(.163,.043,.008))
    vital=g.material('Exposed heat of the plated core',.027,.73,(.36,.089,.011))
    claw=g.material('Hard claws and worn teeth',.05,.78)
    for m,f in [(armor,(.28,.25,.28) if spider else (.59,.64,.70)),
                (edges,(.42,.32,.32) if spider else (.64,.68,.72)),
                (joints,(.46,.43,.47) if spider else (.43,.48,.51)),
                (acc,(.59,.63,.54) if spider else (.72,.60,.46))]:
        g.data['materials'][m]['pbrMetallicRoughness']['baseColorFactor'][:3]=f
    g.data['materials'][armor]['normalTexture']['scale']=1.12
    root=g.node('Deepwood_Spider_Root' if spider else 'Ruined_Ward_Beast_Root')
    o=(0,.410 if spider else .414,0);body=g.node('Mass_Pivot',o,root)
    dark=(.105,.081,.073) if spider else (.102,.108,.121)
    shell=(.192,.139,.109) if spider else (.222,.242,.261)
    rust=(.257,.139,.084) if spider else (.289,.221,.169)
    pale=(.185,.150,.119) if spider else (.344,.330,.286)
    moss=(.094,.129,.067) if spider else (.193,.181,.149)
    flesh=(.159,.106,.094) if spider else (.176,.149,.123)
    shine=(.53,.191,.045)
    def tube(p,r,c,m,b=0):
        a,d=(n,k) if b>0 else (max(3,t-3),max(1,j-2)) if b<0 else (t,j)
        return loft(p,r,a,d,c,m,.135 if m in (armor,edges) else .077)
    def oval(p,r,c,m,b=0):
        return plate(p,r,n if b>0 else t,k if b>0 else j,c,m,2 if m in (joints,armor) else 0)
    def plate0(pos,r,c,m,i,b=0):
        a,d=(n,k) if b>0 else (max(3,t-3),max(1,j-2)) if b<0 else (t,j)
        px,uv,inds,tints,mat=shard(pos,*r,a,d,c,m,i)
        # Staggered chips along tips, without adding complexity or faceting the whole animal.
        ps=[];cs=[]
        for (x,y,z),v in zip(px,tints):
            u=(x-pos[0])/r[0];w=(z-pos[2])/r[2];p=(y-pos[1])/r[1]
            lip=max(0,1-abs(p-.15)*3.2)
            delta=(.08+.06*math.sin(i+7*u-13*w))*lip
            shear=(.21 if spider else .25)*max(0,p)
            ps.append((x-delta*r[0]*u,
                y+(.17*math.sin(7*u+11*w)+.062*math.sin(41*w+13*u)-.17*max(0,w))*r[1]*max(0,p),
                z-delta*r[2]*w-r[2]*shear))
            warm=.90+.115*math.sin(7*u+w*13+i)+.11*(1-lip)
            cs.append(tuple(min(1,v0*(warm+.02*j0*math.cos(w*9))) for j0,v0 in enumerate(v)))
        return ps,uv,inds,cs,mat
    def wide(A,top,bottom,col,mat,b=0):
        return tube([mul(A,u) for u in (-.12,.16,.43,.76,1.10)],
            [(top*.64,top*.66),(top,top*.94),(top*.77+bottom*.24,top*.69+bottom*.27),
             (bottom*1.18,bottom*.92),(bottom*.062,bottom*.065)],col,mat,b)
    waist=g.node('Rear_Mass_Hinge',(0,-.024,-.148 if spider else -.187),body)
    cover=g.node('Carapace',(0,.004,-.064 if spider else -.019),waist,'shell')
    # Parent the visible weak point to the trunk directly, with the existing neutral target at z=-.10.
    core=g.node('Exposed_Core',sub((0,.410 if spider else .520,-.10),o),body,'core')
    ce=[oval((0,0,0),(.116,.147,.155) if spider else (.135,.133,.158),(.48,.116,.025),vital,1)]
    for s in (-1,1):
        ce.append(tube([(s*.109,-.054,.130),(s*.078,.030,.104),(s*.069,.092,.028),(s*.083,.055,-.122)],
                [(.015,.013),(.020,.015),(.026,.022),(.008,.008)],rust if s==1 else dark,edges,-1))
    g.geo(core,ce)
    legs=[];tails=[];jaws=[]
    if spider:
        g.geo(body,[tube([(0,-.014,-.234),(0,-.034,-.112),(0,.018,.049),(0,.032,.189),(0,.047,.276)],
                         [(.095,.065),(.158,.100),(.178,.122),(.161,.110),(.096,.076)],dark,joints,1)])
        g.geo(waist,[tube([(0,.029,.088),(0,-.042,-.062),(0,-.103,-.266),(0,-.099,-.459),(0,-.063,-.659)],
                   [(.102,.073),(.189,.144),(.233,.158),(.213,.139),(.082,.075)],flesh,joints,1)])
        def contour(a,b):
            theta=a*TAU;ph=(b-.5)*math.pi;v=math.sin(ph);r=max(.0001,math.cos(ph))
            z=math.sin(theta);x=math.cos(theta)
            n0=1+.11*math.cos(3*theta-ph)+.07*math.cos(11*theta+2.4*ph)
            dent=max(0,1-abs(math.sin(15*theta+13*ph+1.35*math.cos(3*theta+ph)))*8)**2
            corr=.016*max(0,v)*math.sin(18*theta-13*ph)
            p=(x*.355*r*n0*(1-.26*z),v*.297- .024+.017*z*r+corr-dent*.021,.518*z*r-.222)
            col=.64+.23*v+.21*math.cos(3*theta-ph)-.36*dent
            return p,col
        ss=[surface(n,k,contour,shell,armor,True)]
        for s in (-1,1):
            sg=(
               [( .119,.247,.195,.090,.060,.165),( .184,.234,.037,.123,.059,.198),
                (.221,.198,-.117,.131,.056,.206),(.230,.146,-.301,.119,.050,.176),
                (.178,.103,-.457,.101,.058,.139),(.106,.061,-.572,.076,.045,.091)]
               if detail else [( .178,.231,.102,.146,.063,.221),(.241,.146,-.221,.132,.061,.192),
                               (.139,.088,-.485,.106,.048,.162)] if not far else
                                [(.132,.232,.071,.157,.078,.223),(.200,.124,-.356,.077,.055,.155)])
            for i,(x,y,z,rx,hh,rz) in enumerate(sg):
                pos=(s*x,y-.015,z)
                ss.append(plate0(pos,(rx,hh*.80,rz),rust if i%4==2 else shell,armor if i%2==0 else edges,i+s))
                if detail:
                    a=add(pos,mul((s*rx,hh,-rz),.22))
                    ss.append(tube([add(a,(-s*rx*.56,-.018,rz*.38)),a,add(a,(s*rx*.47,-.023,-rz*.56))],
                                   [(.003,.003),(.011,.012),(.002,.003)],moss if i%2 else pale,acc,-1))
            for i,z in enumerate((-.131,-.261,-.401,-.507) if high else (-.234,-.406) if near else (-.34,) if not far else ()):
                ss.append(plate0((s*(.270-.070*i/4),.112-i*.018,z),(.083,.076,.114),moss,acc,i+s,-1))
        g.geo(cover,ss)
    else:
        g.geo(body,[tube([(0,-.010,-.372),(0,-.018,-.223),(0,-.101,-.013),(0,.075,.167),(0,.091,.352)],
                         [(.122,.094),(.232,.162),(.277,.193),(.279,.238),(.131,.140)],dark,joints,1)])
        g.geo(waist,[tube([(0,-.050,-.389),(0,.018,-.233),(0,-.018,-.048),(0,.022,.187)],
                         [(.111,.091),(.191,.163),(.248,.186),(.254,.180)],dark,joints)])
        ss=[tube([(0,.071,-.433),(0,.082,-.325),(0,.130,-.127),(0,.187,.110),(0,.206,.352),(0,.170,.461)],
                 [(.073,.046),(.196,.088),(.263,.118),(.284,.132),(.268,.156),(.116,.070)],shell,armor,1)]
        for s in (-1,1):
            tiles=[
              (.160,.231,.357,.164,.119,.200),(.222,.186,.198,.137,.139,.166),
              (.247,.158,.036,.129,.123,.165),(.231,.142,-.122,.141,.102,.166),
              (.204,.086,-.278,.120,.085,.134),(.145,.063,-.382,.086,.068,.109)]
            for i,(x,y,z,rx,hh,rz) in enumerate(tiles if not far else tiles[::2]):
                p0=(s*x,y,z)
                ss.append(plate0(p0,(rx,hh,rz),shell if i<3 else pale,armor,i+s,1 if high and i<2 else 0))
                if not far:
                    p1=add(p0,(s*(.041 if i<3 else .017),-.052,-.049))
                    ss.append(plate0(p1,(rx*.69,hh*.60,rz*.73),rust,edges,i-13,-1))
                if detail:
                    p=add(p0,(s*rx*.45,hh*.63,-rz*.28))
                    ss.append(tube([add(p,(-s*rx*.46,.018,rz*.32)),p,add(p,(s*rx*.34,-hh*.28,-rz*.57))],
                                   [(.003,.003),(.013,.011),(.002,.002)],rust,acc,-1))
        g.geo(cover,ss)
        spans=[(0,-.034,-.204),(0,-.041,-.164),(0,-.055,-.141),(0,-.031,-.114),(0,0,-.088),(0,.028,-.074)]
        rs=[.106,.093,.078,.064,.048,.028,.003]
        parent=waist
        for i,v in enumerate(spans):
            nd=g.node('Tail_Armor_'+str(i+1),(0,-.040,-.305) if i==0 else spans[i-1],parent,'tail' if i==0 else None)
            pg=[wide(v,rs[i],rs[i+1],dark,joints)]
            p=add(mul(v,.41),(0,rs[i]*.37,0))
            if i<4 or not far:
                pg.append(plate0(p,(rs[i]*1.0,rs[i]*.84,abs(v[2])*.59),shell,armor,i,-1))
            if high or (near and i<3):
                for s in (-1,1):
                    p=add(mul(v,.58),(s*rs[i]*.58,rs[i]*.27,0))
                    pg.append(plate0(p,(rs[i]*.50,rs[i]*.55,abs(v[2])*.44),pale,edges,i-s,-1))
            tails.append(nd);g.geo(nd,pg);parent=nd
    neck=g.node('Neck_Hinge',(0,-.013 if spider else .076,.202 if spider else .244),body)
    g.geo(neck,[tube([(0,-.010,-.081),(0,.030,.008),(0,.028,.135),(0,-.005,.231)],
          [(.069,.063),(.102,.086),(.084,.083),(.058,.059)] if spider else
          [(.139,.110),(.186,.176),(.145,.128),(.102,.079)],dark,joints)])
    h=g.node('Threat_Profile',(0,-.013 if spider else .026,.117 if spider else .176),neck)
    skull=[tube([(0,.007,-.093),(0,.051,-.021),(0,.023,.081),(0,-.020,.166),(0,-.031,.251),(0,-.035,.269)],
       [(.083,.073),(.138,.109),(.112,.087),(.084,.067),(.038,.026),(.003,.002)] if spider else
       [(.107,.103),(.143,.122),(.154,.106),(.137,.083),(.107,.061),(.021,.021)],dark,joints,1)]
    brow=g.node('Head_Armor',(0,0,0),h,'head')
    mask=[tube([(0,.091,-.124),(0,.125,-.037),(0,.102,.058),(0,.063,.150),(0,.016,.249)],
       [(.059,.034),(.100,.055),(.092,.058),(.060,.039),(.018,.018)] if spider else
       [(.097,.057),(.134,.055),(.139,.061),(.116,.045),(.092,.034)],shell,armor,1)]
    for s in (-1,1):
        for i in range((4 if detail else 3 if not far else 2) if spider else 1):
            x=(.103 if not spider else .033+.025*i)
            y=.026 if not spider else .048+.021*math.sin(i*1.29)
            z=.113 if not spider else .149-.045*i
            r=(.022 if not spider else .027-.003*i)
            skull.append(oval((s*x,y,z),(r,r*.78,r*.86),shine,amber))
        for i in range(4 if detail else 2 if not far else 1):
            pos=(s*(.114+.007*i),.070-.017*i,.127-.057*i)
            mask.append(plate0(pos,(.050-.002*i,.046,.072+.010*i),rust if spider else shell,edges,i+s,-1))
        if not spider:
            skull.append(oval((s*.102,-.009,.242),(.023,.018,.018),dark,joints,-1))
    g.geo(h,skull);g.geo(brow,mask)
    for s in (-1,1) if spider else (0,):
        nd=g.node(('L' if s<0 else 'R')+'_Chelicera' if spider else 'Hinged_Lower_Jaw',
                  (s*.081,-.054,.075),h)
        if spider:
            part=[tube([(0,0,-.047),(s*.044,-.019,.011),(s*.049,-.059,.114),(s*.021,-.079,.176)],
                       [(.037,.037),(.053,.042),(.031,.029),(.019,.019)],rust,edges)]
            part.append(tube([(s*.022,-.058,.132),(s*.021,-.106,.157),(s*.005,-.161,.104),(-s*.020,-.170,.057)],
                             [(.024,.019),(.026,.021),(.012,.009),(.001,.001)],pale,claw))
        else:
            part=[tube([(0,-.004,-.053),(0,-.015,.036),(0,-.032,.126),(0,-.017,.212)],
                       [(.112,.058),(.126,.077),(.130,.049),(.089,.032)],flesh,joints,1)]
            for sd in (-1,1):
                for i,z in enumerate((.043,.081,.120,.155,.184) if detail else (.092,.150) if not far else (.126,)):
                    p=(sd*(.112-.004*i),.002,z)
                    part.append(tube([p,add(p,(-sd*.011,.030,.014)),add(p,(-sd*.020,.058,.010))],
                                     [(.021,.019),(.013,.014),(.002,.002)],pale,claw,-1))
        g.geo(nd,part);jaws.append((s,nd))

    for s,side in [(-1,'L'),(1,'R')]:
        dims=([
           (.138,.432,.245,.349,.749,.477,.484,.030,.690),
           (.159,.445,.156,.462,.803,.284,.659,.025,.391),
           (.155,.430,.039,.473,.754,-.043,.687,.026,-.171),
           (.139,.420,-.054,.417,.672,-.388,.592,.026,-.576)]
           if spider else [
           (.216,.468,.283,.298,.268,.297,.286,.052,.398),
           (.173,.363,-.299,.275,.217,-.193,.259,.054,-.378)])
        for i,(hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate(dims):
            H,K,F=(s*hx,hy,hz),(s*kx,ky,kz),(s*fx,fy,fz)
            D,E=sub(K,H),sub(F,K)
            a=g.node(f'{side}_Leg_{i+1}_Femur',sub(H,o),body,'left' if s==-1 else 'right')
            b=g.node(f'{side}_Leg_{i+1}_Shin',D,a)
            c=g.node(f'{side}_Leg_{i+1}_Foot',E,b)
            legs.append((s,i,H,F,D,E,a,b,c))
            if spider:
                r0=.058 if i==0 else .043;r1=.040 if i==0 else .034;r2=.013
                upper=[wide(D,r0,r1,shell,armor)]
                lower=[tube([mul(E,v) for v in (-.050,.105,.271,.542,.809,1.034)],
                   [(.004,.004),(r1*1.32,r1*.99),(r1*.78,r1*.76),(r1*.62,r1*.56),(r2*1.10,r2),(r2*.55,r2*.62)],
                   rust if i==0 else shell,armor)]
                foot=[tube([(0,.021,-.039),(s*.012,.001,.011),(0,-.011,.040),(-s*.012,-fy+.002,.095)],
                       [(.016,.016),(.020,.015),(.012,.011),(.002,.002)],pale,claw)]
                if not far:
                    for j0 in range(5 if high else 3 if near else 1):
                        p=add(mul(D,.21+j0*.14),(s*r0*.50,.011,.003))
                        upper.append(plate0(p,(r0*.58,r0*.40,r0*.75),moss if j0%2 else dark,acc,j0+s,-1))
                    for j0 in range(4 if detail else 1):
                        p=mul(E,.09+j0*.168)
                        d=(s*(.081-.012*j0),.049-.012*j0,-.024+.010*j0)
                        lower.append(tube([p,mix(p,add(p,d),.57),add(p,d)],
                            [(r0*.59,r0*.51),(r0*.32,r0*.22),(.002,.002)],rust,edges,-1))
                    if high or near:
                        p=add(D,(0,-.017,0))
                        upper.append(oval(p,(r1*.94,r1*1.26,r1*.90),dark,joints,-1))
            else:
                r0,r1,r2=(.137,.115,.079) if i==0 else (.121,.094,.062)
                upper=[wide(D,r0,r1,dark,joints)]
                lower=[wide(E,r1,r2,dark,joints)]
                for j0 in range(6 if high else 4 if near else 2 if not far else 1):
                    p=add(mul(D,.14+j0*.12),(s*r0*.48,.031,.013))
                    upper.append(plate0(p,(r0*.64,r0*.53,r0*.86),shell,armor,j0+s))
                for j0 in range(5 if high else 3 if near else 2 if not far else 1):
                    p=add(mul(E,.13+j0*.16),(s*r1*.39,.013,.049))
                    lower.append(plate0(p,(r1*.81,r1*.55,r1*.84),rust if j0%3==1 else shell,edges,j0))
                foot=[tube([(0,.017,-.050),(0,.007,.004),(0,.004,.080),(0,-.012,.135)],
                           [(r2*.64,.036),(r2*1.12,.052),(r2*1.26,.039),(r2*.94,.021)],dark,joints)]
                for j0 in ([-.6,.6] if far else [-1,0,1] if not detail else [-1.5,-.5,.5,1.5]):
                    x=j0*(.040 if i==0 else .033)
                    foot.append(tube([(x,.007,.106),(x*1.15,-.019,.150),(x*1.30,-fy+.004,.205-.017*abs(j0))],
                               [(.024,.018),(.023,.013),(.002,.003)],pale,claw,-1))
            g.geo(a,upper);g.geo(b,lower);g.geo(c,foot)
    for name,duration in [('Idle',3.19),('Walk',1.73 if spider else 1.86),('Run',.91 if spider else 1.07),
                          ('Attack',1.46 if spider else 1.62),('Hit',.26),('Death',1.58),('Roar',1.47),
                          ('Poison',1.43),('Shockwave',1.63)]+([] if spider else [('Sweep',1.53)]):
        N=max(22,round(duration*50));times=[duration*i/N for i in range(N+1)];tracks={}
        for i in range(N+1):
            u=i/N;phase=u*TAU;walk=name in ('Walk','Run');run=name=='Run'
            stomp=name=='Attack';poison=name=='Poison';shock=name=='Shockwave';sweep=name=='Sweep'
            threat=stomp or poison or shock or sweep or name=='Roar'
            pull=soften(u/.38)*(1-soften((u-.40)/.19)) if threat else 0
            strike=soften((u-.405)/.185)*(1-soften((u-.59)/.40)) if threat else 0
            brace=soften((u-.25)/.34)*(1-soften((u-.70)/.29)) if shock else 0
            hit=math.sin(math.pi*u)*(1-u) if name=='Hit' else 0
            fall=soften((u-.12)/.81) if name=='Death' else 0
            v=math.cos(phase*2)*(1-fall)
            roll=(.034 if spider else .062)*math.sin(phase)*(1-fall)+.27*hit+(.37 if spider else .49)*fall
            rx=-.245*pull*(1 if stomp else .76)-.042*brace+.175*strike+.142*hit+.19*fall
            ry=.041*math.sin(phase)*(1-fall)+.153*hit+.14*fall+(.289*pull-.281*strike if sweep else 0)
            dz=(.081 if spider else .076)*strike*stomp-.067*pull+.061*hit
            dy=(.024 if run else .013 if walk else .007)*v+.115*pull*(1 if stomp else .60)-.040*strike-.063*brace-.063*hit
            dy-=(.263 if spider else .295)*fall
            def put(nd,key,value):tracks.setdefault((nd,key),[]).append(value)
            def qt(x=0,y=0,z=0):return qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x))
            def q(nd,x=0,y=0,z=0):put(nd,'rotation',qt(x,y,z))
            Q=qt(rx,ry,roll)
            put(body,'translation',add(o,(0,dy,dz)));put(body,'rotation',Q)
            # Heavy rear mass follows the planted shoulders with a deliberate phase lag.
            delay=.86 if spider else .57
            slow=math.sin(phase-delay)
            q(waist,(.094 if spider else .045)*slow*(1-fall)+.145*pull-.111*strike+.074*fall,
                -ry*.48+(.060 if spider else .031)*math.sin(phase-.81)*(1-fall),-roll*.63)
            q(neck,-.19*pull+(.27 if poison else .11)*strike-.078*brace+.167*hit+.071*fall,-ry*.52,roll*.24)
            q(h,-.16*pull+.10*strike+.041*math.sin(phase)*(1-fall),-ry*.28,-roll*.11)
            for s,nd in jaws:
                q(nd,.13*pull+(.73 if poison else .54 if name=='Roar' else .19)*strike+.115*fall,
                    s*(.22*pull+(.62 if poison else .36)*strike+.041*math.sin(phase)*(1-fall)),s*.023*hit)
            for j0,tail in enumerate(tails):
                q(tail,.08*math.sin(phase-.52*j0)*(1-fall)-.12*fall-.10*pull,
                       (.157 if walk else .074)*math.cos(phase-j0*.45)*(1-fall)+.109*fall+
                       ((.41-.028*j0)*pull-(.62-.035*j0)*strike if sweep else 0),
                       .064*roll*j0)
            for s,k0,H,F,A,B,a,b,c in legs:
                # Eight-beat gait, not four pairs cloned at the same phase.
                if spider:
                    off=(k0*((.50 if run else .25)+.120)+(s>0)*(.48 if run else .50))%1
                else:
                    off=((k0+(s>0))%2)*.50 if run else k0*.25+(s>0)*.50
                v0=(u+off)%1;share=.60 if run else (.70 if spider else .74)
                travel=v0/share if v0<share else 1-soften((v0-share)/(1-share))
                arc=math.sin(math.pi*(v0-share)/(1-share))**1.37 if v0>share else 0
                step=((.234 if run else .151) if spider else (.224 if run else .137))*(.5-travel) if walk else 0
                lift=(.125 if run else .067)*arc if walk else 0
                if stomp:
                    if k0==0:
                        delayed=max(0,u-(.08 if s>0 and spider else 0))
                        lift+=.172*soften(delayed/.38)*(1-soften((u-.40)/.19))
                        step+=.081*strike-.071*pull
                if shock and k0<=1:
                    lift+=(.089 if k0==0 else .049)*pull
                    step+=(.093 if k0==0 else .064)*strike
                side=F[0]*(1+.141*brace+(.316 if spider else .24)*fall)
                want=(side,F[1]+lift,F[2]+step+(k0-1)*.054*fall)
                local=add(o,rotate(sub(sub(want,(0,dy,dz)),o),inv(Q)))
                q1,q2,q3=leg_angles(H,local,A,B)
                put(a,'rotation',q1);put(b,'rotation',q2)
                put(c,'rotation',qmul(q3,axisq((1,0,0),lift*(1.8 if spider else 2.1)+.18*fall)))
        g.anim(name,times,[(node,key,vals) for (node,key),vals in tracks.items()])
    g.write(path)
    print(json.dumps(dict(stem=path.stem,tris=g.tris,joints=len(g.data['nodes']),tracks=len(g.data['animations'][0]['channels']))))


if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for name,spider in (('deepwood_spider',True),('ruined_ward_beast',False)):
        tex=material_maps(spider)
        for tier in ('highpoly','15000','5000','1000'):
            author(out/(name+'_'+tier+'.glb'),tier,spider,tex)
