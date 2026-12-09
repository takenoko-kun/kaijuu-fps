#!/usr/bin/env python3
"""Author the two ruins normals from the ant and slate-lizard concepts.

Each tier shares identical hierarchical joints and animation samples. The rigid cuts
are hidden inside natural chitin joints or overlapping scales; toes, jaws, and
each section of the long tail articulate separately.
"""
import json, math, random, sys
from pathlib import Path
from create_grassland_boss import (
    Glb, TAU, add, sub, dot, mul, mix, inv, rotate, axisq, qmul, soften, loft,
    plate, surface, png, unit,
)
from create_forest_creatures import leg_angles

COAL=(.043,.043,.040)
BASALT=(.104,.109,.100)
CONCRETE=(.208,.204,.182)
RUST=(.222,.091,.036)
SKIN=(.100,.069,.046)
SLATE=(.126,.143,.143)
FLEX=(.060,.049,.040)

def texture_set(lizard):
    n=256
    rng=random.Random(612060 if lizard else 612050)
    noise=[[rng.random() for _ in range(n)] for _ in range(n)]
    def relief(x,y):
        u=x/n*TAU;v=y/n*TAU
        base=.50+.065*math.sin(6*u-4*v)*math.cos(5*v+3*u)+.12*(noise[y][x]-.5)
        if lizard:
            # Offset cells, pitted edges, and surface mineral grain.
            sx=(u/TAU*13+.22*math.sin(v*10)+.07*math.sin(v*29))%1
            sy=(v/TAU*10+.13*math.sin(u*13))%1
            d=(abs(sx-.5)**1.7+abs(sy-.5)**1.7)
            base+= .16*math.exp(-7*d)-.17*soften((d-.33)*5)
        else:
            cuts=max(0,1-abs(math.sin(17*u+11*v+.65*math.cos(5*u)))*19)
            base+=.13*math.cos(3*u+2*v)**3-.23*cuts
        return base
    data=[[relief(x,y) for x in range(n)] for y in range(n)]
    def c(v):return round(max(0,min(255,v)))
    def albedo(x,y):
        z=data[y][x]
        v=175+107*z+7*math.cos(x*TAU/n*3)*math.sin(y*TAU/n*2)
        return (c(v+4),c(v),c(v-5)) if lizard else (c(v),c(v-2),c(v-5))
    def normal(x,y):
        f=data
        vec=unit(((f[y][(x-1)%n]-f[y][(x+1)%n])*.93,(f[(y-1)%n][x]-f[(y+1)%n][x])*.93,1))
        return tuple(c(127.5+v*127.5) for v in vec)
    def mr(x,y):
        z=data[y][x]
        return (255,c(240-59*z),c(180+56*z))
    return [png(n,f) for f in (albedo,normal,mr)]

def limb_path(vec,r0,r1,bend):
    return [mul(vec,f) if i!=2 else add(mul(vec,f),bend) for i,f in enumerate([-.09,.22,.59,.85,1.08])],[(r0*.67,r0*.71),(r0,r0*.86),(.65*r0+.35*r1,.53*r0+.38*r1),(r1*.94,r1*.85),(r1*.56,r1*.56)]

def shard(center,width,height,length,n,k,col,mat,seed=0):
    # Broad crown, pointed rear. The top ridge and asymmetry survive all tessellations.
    def point(u,v):
        a=u*TAU; b=(v-.5)*math.pi
        side=math.cos(a); along=math.sin(a); h=math.sin(b)
        r=max(.0001,math.cos(b))**.52
        jag=1+.074*math.sin(3*a+seed)+.053*math.cos(7*a+seed+.8*b)
        x=math.copysign(abs(side)**.74,side)*r*width*jag*(.94+.20*along)
        z=math.copysign(abs(along)**.91,along)*r*length*jag
        # The armour is a thick stone-like slab: broad fractured shoulders,
        # worn ridge, and a narrower tucked undercut, not a row of round pebbles.
        if h < 0:
            x*=.88+.12*r; z*=.90+.10*r
        ridge=(.24*(1-abs(side))+.12*math.sin(3*a+seed))*r
        crown=math.copysign(abs(h)**.71,h)
        y=(crown+max(0,h)**.56*ridge+.055*math.sin(9*a+5*b+seed)*r)*height
        fracture=max(0,1-abs(math.sin(11*b+5*a+seed))*6)
        lip=math.exp(-((h-.40)/.21)**2)
        shade=.61+.33*max(0,h)+.19*lip+.17*math.cos(4*a+seed)-.24*fracture
        return add(center,(x,y,z)),shade
    return surface(n,k,point,col,mat,True)

def build(path,tier,is_lizard,textures):
    high=tier=="highpoly";detail=high or tier=="4000";far=tier=="400"
    n,k,t,j={
      "highpoly":(37,28,23,16),
      "4000":(15,9,7 if is_lizard else 8,5),
      "1500":(10,5,6,3 if is_lizard else 4),
      "400":(6,3,3,2),
    }[tier]
    g=Glb(textures)
    g.data["asset"]["generator"]="COLOSSUS HUNTER ruins creature workshop"
    stone=g.material("Layered slate" if is_lizard else "Chipped dust and chitin",.035 if is_lizard else .16,.95 if is_lizard else .87)
    g.data["materials"][stone]["normalTexture"]["scale"]=.90
    soft=g.material("Wrinkled leathery skin" if is_lizard else "Black chitin joints",.015 if is_lizard else .09,.91)
    horn=g.material("Claw keratin" if is_lizard else "Oxidized mandible edges",.02 if is_lizard else .20,.80)
    eye=g.material("Amber eye" if is_lizard else "Oxblood compound eye",.01,.61,(.08,.035,.002) if is_lizard else (.045,.006,.002))
    root=g.node("Slateback_Root" if is_lizard else "Ruin_Ant_Root")
    origin=(0,.465 if is_lizard else .345,0)
    body=g.node("Spine_Rig" if is_lizard else "Thorax_Rig",origin,root)
    hull=g.node("Dorsal_Armor" if is_lizard else "Plated_Gaster",(0,.02,-.145 if is_lizard else -.27),body,"shell")
    neck=g.node("Neck_Rig",(0,.12 if is_lizard else -.016,.24),body)
    head=g.node("Head_Rig",(0,.035 if is_lizard else -.007,.134 if is_lizard else .076),neck,"head")
    jaws=[];antennae=[];tail=[]
    def armor(q,w,h,l,col,seq):
        return shard(q,w,h,l,max(3,t-1),max(1,j-1),col,stone,seq)
    if is_lizard:
        core=[loft([(0,-.035,-.45),(0,-.015,-.23),(0,.010,.01),(0,.055,.21),(0,.12,.30)],
          [(.098,.112),(.264,.180),(.273,.249),(.201,.169),(.136,.112)],n,k,SKIN,soft,.06)]
        # Irregular, overlapping scallops, wider at shoulders and tightly spaced at tail.
        crest=[]
        for a,z in enumerate([.32,.19,.05,-.095,-.24] if not far else [.24,.04,-.17]):
            y=.181+.051*math.cos((z-.06)*6)
            crest.append(armor((.012*math.sin(a*4),y,z),.125 if far else .15,.069 if far else .085,.123 if far else .104,SLATE if a%2 else BASALT,a))
            if not far:
                for sign in [-1,1]:
                    crest.append(armor((sign*(.176-.043*abs(z)),y-.075,z+.028),.099,.060,.111,SLATE if a%2 else (.152,.146,.126),a*3+sign))
        if detail:
            for sign in [-1,1]:
                for a,z in enumerate([-.324,-.172,-.014,.151]):
                    core.append(armor((sign*(.233-.038*abs(z)),.060+.025*math.sin(a*2),z),.054,.076,.093,SLATE,a+sign*.4))
        g.geo(body,core);g.geo(hull,crest)
        g.geo(neck,[loft([(0,-.04,-.08),(0,.003,.02),(0,.007,.178)],[(.184,.145),(.169,.116),(.123,.086)],max(4,t),max(2,j),SKIN,soft,.04)])
        hs=[loft([(0,.009,-.04),(0,.017,.069),(0,-.004,.189),(0,-.023,.280),(0,-.028,.30)],
                [(.158,.143),(.187,.132),(.143,.086),(.093,.046),(.056,.033)],n,k,SKIN,soft,.056)]
        hs.append(armor((0,.088,.116),.165,.062,.21,SLATE,44))
        for sign in [-1,1]:
            hs.append(plate((sign*.157,.035,.122),(.031,.025,.036),max(4,t-2),max(2,j-2),(.36,.19,.032),eye,2))
            if not far:
                hs.append(armor((sign*.143,.064,.138),.055,.036,.080,SLATE,19+sign))
                hs.append(plate((sign*.070,-.006,.275),(.016,.010,.015),max(3,t-3),max(2,j-2),COAL,soft))
        g.geo(head,hs)
        jaw=g.node("Lower_Jaw",(0,-.060,.025),head)
        jaws.append((1,jaw))
        molars=[loft([(0,0,-.055),(0,-.040,.03),(0,-.022,.17),(0,-.007,.245),(0,0,.277)],
            [(.075,.038),(.152,.047),(.128,.043),(.078,.031),(.037,.015)],n if detail else max(4,t),j,SKIN,soft,.027)]
        if detail:
            for sign in [-1,1]:
                for a in range(3):
                    z=.111+.043*a;x=sign*(.114-.016*a)
                    molars.append(loft([(x,-.009,z),(x,.018,z+.007),(x*.94,.036,z+.008)],
                       [(.010,.013),(.008,.008),(.001,.001)],max(3,t-4),max(1,j-3),CONCRETE,horn))
        g.geo(jaw,molars)
        prev=hull
        lengths=[.235,.212,.183,.151,.126]
        radii=[.139,.118,.086,.061,.032,.002]
        for i,L in enumerate(lengths):
            pivot=(0,-.082,-.204) if i==0 else (0,-.018 if i<3 else .009,-lengths[i-1])
            nd=g.node("Tail_"+str(i+1),pivot,prev,"tail" if i==0 else None);prev=nd;tail.append(nd)
            a,b=radii[i:i+2]
            p=[loft([(0,0,.026),(0,-.012,-L*.46),(0,-.018,-L)],[(a,a*.85),((a+b)*.52,(a+b)*.41),(b,b*.78)],max(3,t),max(1,j),SKIN,soft,.082)]
            if not far or i<3:p.append(armor((0,a*.64,-L*.32),a*.94,a*.57,L*.59,SLATE,i*7))
            g.geo(nd,p)
    else:
        hull0=[shard((0,0,-.165),.225,.159,.282,n,k,COAL,stone,3)]
        for a,(x,z,w,h,L) in enumerate([(-.095,-.071,.148,.047,.150),(.086,-.13,.127,.064,.146),(0,-.221,.153,.057,.134),(-.087,-.276,.119,.049,.120),(.110,-.284,.107,.044,.096)]):
            if far and a not in (0,2):continue
            if not detail and not far and a>3:continue
            hull0.append(armor((x,.121-abs(x)*.37,z),w,h,L,BASALT if a%2 else CONCRETE,a))
        g.geo(hull,hull0)
        body_geo=[loft([(0,-.015,-.288),(0,.006,-.189),(0,.042,-.021),(0,.018,.133),(0,-.01,.247)],
             [(.049,.065),(.111,.092),(.181,.139),(.139,.117),(.057,.053)],n,k,COAL,stone,.10)]
        for i in range(2 if far else 3):
            body_geo.append(armor((.026*math.cos(i*3),.111,.012+.082*i),.145-.020*i,.066,.099,BASALT if i%2 else COAL,2+i))
        g.geo(body,body_geo)
        g.geo(neck,[plate((0,0,-.012),(.099,.078,.112),max(3,t-1),max(2,j-1),FLEX,soft,2)])
        hs=[shard((0,.005,.022),.160,.113,.162,n,k,COAL,stone,12)]
        hs.append(armor((-.014,.078,.062),.147,.052,.134,CONCRETE,21))
        for sign,s in [(-1,"L"),(1,"R")]:
            hs.append(plate((sign*.138,.006,.105),(.042,.039,.051),max(4,t-2),max(2,j-2),(.113,.025,.011),eye,2))
            nd=g.node(s+"_Sickle_Mandible",(sign*.088,-.039,.135),head);jaws.append((sign,nd))
            reach=1.0 if sign<0 else .84
            p=[loft([(0,0,-.025),(sign*.061,-.022,.063),(sign*.073,-.060,.145*reach),
               (sign*.043,-.107,.202*reach),(-sign*.015,-.121,.228*reach)],
               [(.048,.055),(.056,.042),(.038,.033),(.027,.019),(.002,.002)],
               max(4,t),max(2,j),RUST,horn,.14)]
            if detail:
                for i in range(3):
                    x=sign*(.057+.009*math.sin(i));y=-.024-i*.021;z=.071+i*.029
                    p.append(loft([(x,y,z),(x-sign*.028,y-.008,z+.011),(x-sign*.058,y-.019,z+.014)],[(.022,.017),(.014,.010),(.001,.001)],max(3,t-4),max(1,j-2),BASALT,horn,.10))
            g.geo(nd,p)
            a=g.node(s+"_Antenna_Base",(sign*.062,.078,.113),head)
            b=g.node(s+"_Antenna_Tip",(sign*.099,.144,.147),a)
            antennae.append((sign,a,b))
            g.geo(a,[loft([(0,0,0),(sign*.033,.069,.036),(sign*.066,.137,.097),(sign*.099,.144,.151)],
                   [(.020,.016),(.017,.014),(.011,.011),(.010,.010)],max(3,t-1),max(2,j),COAL,soft,.03)])
            g.geo(b,[loft([(0,0,-.013),(sign*.036,.023,.111),(sign*.025,-.002,.195),(sign*.008,-.071,.246)],
                   [(.012,.012),(.010,.009),(.007,.006),(.002,.002)],max(3,t-2),max(2,j),BASALT,soft,.03)])
        g.geo(head,hs)
    legs=[]
    for side,s in [(-1,"L"),(1,"R")]:
        specs=(("Front",.174,.462,.243,.356,.259,.332,.421,.047,.385),
               ("Hind",.178,.405,-.240,.392,.254,-.133,.436,.046,-.363)) if is_lizard else (
               ("Front",.113,.323,.151,.307,.410,.301,.428,.022,.484),
               ("Middle",.133,.341,.054,.371,.437,.097,.534,.022,.046),
               ("Rear",.113,.325,-.066,.320,.421,-.223,.469,.022,-.452))
        for i,(name,hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate(specs):
            hip=(side*hx,hy,hz);knee=(side*kx,ky,kz);foot=(side*fx,fy,fz)
            A=sub(knee,hip);B=sub(foot,knee)
            h=g.node(s+"_"+name+"_Upper",sub(hip,origin),body)
            k0=g.node(s+"_"+name+"_Lower",A,h)
            f=g.node(s+"_"+name+"_Foot",B,k0)
            legs.append((side,i,hip,foot,A,B,h,k0,f))
            r,sr=(.111,.087) if is_lizard else (.039,.025)
            p,w=limb_path(A,r,sr,(side*r*.21,.017,-.014))
            upper=[loft(p,w,t,j,SKIN if is_lizard else COAL,soft,.12)]
            p,w=limb_path(B,sr,sr*(.72 if is_lizard else .42),(side*.013,.013,.025))
            lower=[loft(p,w,t,j,SKIN if is_lizard else BASALT,soft,.12)]
            if detail:
                upper.append(armor(mul(A,.49),r*.87,r*.62,r*1.1,SLATE if is_lizard else BASALT,i))
                lower.append(armor(mul(B,.24),sr*.81,sr*.83,sr*.9,SLATE if is_lizard else CONCRETE,i))
            g.geo(h,upper);g.geo(k0,lower)
            if is_lizard:
                tips=[plate((0,-.004,.046),(.081,.036,.101),max(4,t),max(1,j-1),SKIN,soft,2)]
                for a in range(1 if far else 3 if not high else 4):
                    offset=(a-(0 if far else 1 if not high else 1.5))*.040
                    tips.append(loft([(offset,-.005,.068),(offset*1.43,-.018,.128),(offset*1.66,-.041,.165-abs(offset)*.73)],
                     [(.025,.025),(.017,.015),(.002,.003)],max(3,t-4),max(1,j-2),CONCRETE,horn,.08))
            else:
                tips=[loft([(0,0,-.02),(side*.012,-.007,.029),(side*.024,-.020,.061)],[(.021,.019),(.013,.010),(.002,.002)],max(3,t-4),max(1,j-2),BASALT,soft,.09)]
            g.geo(f,tips)
    for name,duration in [("Idle",1.85),("Walk",1.02),("Run",.68),("Attack",1.02),("Hit",.22),("Death",1.10)]:
        steps=max(16,round(duration*46));ts=[duration*i/steps for i in range(steps+1)];tracks={}
        for frame in range(steps+1):
            u=frame/steps;ph=u*TAU;moving=name in ("Walk","Run");fast=name=="Run"
            prep=soften(u/.40)*(1-soften((u-.43)/.17)) if name=="Attack" else 0
            bite=soften((u-.45)/.14)*(1-soften((u-.62)/.33)) if name=="Attack" else 0
            recoil=math.sin(math.pi*u)*(1-u) if name=="Hit" else 0
            fall=soften(u/.90) if name=="Death" else 0
            amp=.024 if fast else .012 if moving else .005
            dy=amp*math.sin(ph*(2 if moving else 1))+.065*prep-.027*bite-.089*recoil-(.30 if is_lizard else .235)*fall
            mult=1-fall
            tilt=.054*math.sin(ph)*mult+.12*recoil+.29*fall
            alignbody=axisq((0,0,1),tilt)
            def p(node,ch,value):tracks.setdefault((node,ch),[]).append(value)
            def rot(node,x=0,y=0,z=0):
                p(node,"rotation",qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x)))
            p(body,"translation",add(origin,(0,dy,0)));p(body,"rotation",alignbody)
            rot(hull, .055*math.sin(ph)*mult+.18*prep-.092*bite-.024*fall,.085*math.cos(ph)*mult,.09*fall)
            rot(neck,-.25*prep+.24*bite+.27*recoil+.20*fall,.115*math.sin(ph+.35)*mult)
            rot(head,-.17*prep+.21*bite-.079*recoil+.20*fall,-.038*math.sin(ph)*mult,.13*fall)
            for a,nd in jaws:
                if is_lizard:rot(nd,.052*math.sin(ph)*mult+.63*prep-.05*bite+.21*recoil+.25*fall)
                else:rot(nd,.055*prep,a*(.057*math.sin(ph)*mult+.48*prep-.08*bite+.41*fall),.06*a*fall)
            for side,a,b in antennae:
                rot(a,-.17*math.sin(ph+side*.45)*mult-.27*prep+.43*recoil+.37*fall,side*(.11+.20*bite))
                rot(b,.27*math.cos(ph+side*.7)*mult+.41*recoil+.52*fall,side*.16*math.sin(ph))
            for i,nd in enumerate(tail):
                delay=i*.56
                rot(nd,(.09*math.sin(ph-delay)*mult+.11*prep-.17*bite)*(.8 if i else 1)+(.09 if i in [0,1] else -.025)*fall,
                    (.21 if moving else .10)*math.sin(ph-delay)*mult+(.15 if i%2==0 else -.055)*bite+.18*fall)
            for side,i,hip,foot,A,B,h,k0,f in legs:
                phase=(u+(.5 if (i%2==0)==(side<0) else 0))%1
                # Stance passes smoothly into swing with planted toes. No whole-model slide.
                early=.61 if not fast else .53
                sweep=phase/early if phase<early else 1-soften((phase-early)/(1-early))
                swing=0 if phase<early else math.sin(math.pi*(phase-early)/(1-early))**1.25
                stride=(.32 if fast else .18) if moving else 0
                lift=(.108 if fast else .064) if moving else 0
                extend=(.104*bite-.062*prep) if i==0 else -.027*bite
                ground=(foot[0]*(1+.16*fall),foot[1]+swing*lift,foot[2]+stride*(.5-sweep)+extend+.065*fall*(1 if i==0 else -1))
                local=add(origin,rotate(sub(sub(ground,(0,dy,0)),origin),inv(alignbody)))
                r1,r2,r3=leg_angles(hip,local,A,B)
                p(h,"rotation",r1);p(k0,"rotation",r2);p(f,"rotation",qmul(r3,axisq((1,0,0),swing*lift*2.7)))
        g.anim(name,ts,[(nd,ch,v) for (nd,ch),v in tracks.items()])
    g.write(path)
    print(json.dumps(dict(stem=path.stem,triangles=g.tris,joints=len(g.data["nodes"]),tracks=len(g.data["animations"][0]["channels"]))))

if __name__=="__main__":
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    for stem,lizard in [("ruin_ant",False),("slateback_lizard",True)]:
        tex=texture_set(lizard)
        for tier in ["highpoly","4000","1500","400"]:
            build(out/(stem+"_"+tier+".glb"),tier,lizard,tex)
