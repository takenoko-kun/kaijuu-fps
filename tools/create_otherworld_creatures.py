#!/usr/bin/env python3
"""No.19 and No.20. Shared rigs and animation timing across sculpt and three LODs."""
import json
import math
import random
import struct
import sys
from pathlib import Path

from create_grassland_boss import (Glb, TAU, add, sub, mul, cross, unit, mix, axisq,
    qmul, inv, rotate, soften, loft, plate, png)
from create_forest_creatures import leg_angles
from create_snow_creatures import weight_attr
from create_ruins_creatures import shard


def maps(insect):
    n=256
    rng=random.Random(1909 if insect else 2029)
    relief=[]; grain=[]
    for j in range(n):
        h=[];c=[]
        for i in range(n):
            x,y=i/n*TAU,j/n*TAU
            noise=rng.random()-.5
            f=math.sin(4*x-7*y+.47*math.sin(5*x+y))
            ridge=math.sin(14*x-17*y+2.7*math.sin(x*1+y*2))
            stipple=math.sin(38*x+51*y)*math.cos(29*x-67*y)
            web=max(0,1-abs(ridge)*7.5)**2
            p=.63+.082*f+.055*stipple+.095*noise-.28*web
            h.append(p)
            c.append(163+111*p+11*f-(5 if insect else 17)*web)
        relief.append(h);grain.append(c)
    def c(v):return round(max(0,min(255,v)))
    def col(i,j):
        x=grain[j][i]
        return (c(x-7),c(x-1),c(x+6)) if insect else (c(x-3),c(x),c(x+3))
    def norm(i,j):
        h=relief
        return tuple(c((v+1)*127.5) for v in unit(((h[j][(i-1)%n]-h[j][(i+1)%n])*1.45,
            (h[(j-1)%n][i]-h[(j+1)%n][i])*1.45,1)))
    def orm(i,j):
        return (255,c(231-49*relief[j][i]),c(197+31*relief[j][i]))
    return [png(n,x) for x in (col,norm,orm)]


def crystal(base, v, width, tint, mat, i, long, sides=5):
    # Flat facets, not lofted horns: offset hexagonal cross sections and an asymmetric crown.
    axis=unit(v); x=unit(cross(axis,(0,0,1))); y=cross(axis,x)
    phase=i*.77
    rings=[]
    for j,(t,r) in enumerate(((0,.83),(.12,1),(.68,.78),(1,.0)) if long else ((0,.86),(.68,.78),(1,0))):
        rings.append([add(add(base,mul(v,t)),add(
          mul(x,math.cos(TAU*k/sides+phase)*width*r*(1+.11*math.sin(k*3.9+i))),
          mul(y,math.sin(TAU*k/sides+phase)*width*r*.84))) for k in range(sides)])
    p=[];uv=[];tr=[];c=[]
    for a in range(len(rings)-1):
        for j in range(sides):
            k=(j+1)%sides
            shade=(.63,.98,1.42,.78,1.20,.88)[j]
            shade*=1.20 if a==len(rings)-2 else 1
            q=len(p)
            p.extend([rings[a][j],rings[a][k],rings[a+1][k]])
            uv.extend(((0,a*.27),(1,a*.27),(1,(a+1)*.27)))
            gradient=(.40,.54,.88,1.20) if long else (.46,.87,1.23)
            col=lambda h:tuple(min(1,t*shade*gradient[h]) for t in tint)
            c.extend([col(a),col(a),col(a+1)])
            tr.extend((q,q+1,q+2))
            if a<len(rings)-2:
                q=len(p);p.extend([rings[a][j],rings[a+1][k],rings[a+1][j]])
                uv.extend(((0,a*.27),(1,(a+1)*.27),(0,(a+1)*.27)))
                gradient=(.40,.54,.88,1.20) if long else (.46,.87,1.23)
            col=lambda h:tuple(min(1,t*shade*gradient[h]) for t in tint)
            c.extend([col(a),col(a),col(a+1)]);tr.extend((q,q+1,q+2))
    return p,uv,tr,c,mat


def wing(g,root,name,side,start,knuckle,shoulder,elbow,tips,points,level,mat):
    """Triangular membrane cells sharing the same weights on their boundaries."""
    p=[];uv=[];tr=[];tint=[];ji=[];w=[]
    bind=[(shoulder,start),(elbow,knuckle),*zip(tips,points)]
    outline=[(start,0)]+[(q,i+2) for i,q in enumerate(points)]+[(start,0)]
    for sector,((a,ai),(b,bi)) in enumerate(zip(outline,outline[1:])):
        idx={}
        for i in range(level+1):
            for j in range(level+1-i):
                u=i/level;v=j/level
                notch=(.075 if sector in (0,1) else .145)*4*u*v
                k=u*(1-notch);l=v*(1-notch);m=1-k-l
                r=add(mul(knuckle,m),add(mul(a,k),mul(b,l)))
                convex=math.sin(math.pi*(u+v))*u*v
                r=add(r,(0,.116*convex,-.032*convex))
                idx[i,j]=len(p)
                p.append(r);uv.append(((sector+v)/(len(outline)-1),u+v))
                v0=max(0,1-abs(math.sin((u+v)*18.85+sector*.7))*11)
                q=.55+.28*m+.43*v0+.31*(1-abs(u-v))
                tint.append((.091*q,.293*q,.433*q))
                ji.append((1,ai,bi,0));w.append((m,k,l,0))
        for i in range(level):
            for j in range(level-i):
                a0,b0,c0=idx[i,j],idx[i+1,j],idx[i,j+1]
                tr.extend((a0,b0,c0) if side<0 else (a0,c0,b0))
                if i+j+1<level:
                    d0=idx[i+1,j+1]
                    tr.extend((b0,d0,c0) if side<0 else (b0,c0,d0))
    node=g.node(name,(0,0,0),root)
    g.geo(node,[(p,uv,tr,tint,mat)])
    primitive=g.data['meshes'][g.data['nodes'][node]['mesh']]['primitives'][0]
    primitive['attributes']['JOINTS_0']=weight_attr(g,ji,joint=True)
    primitive['attributes']['WEIGHTS_0']=weight_attr(g,w)
    matrix=[]
    for _,(x,y,z) in bind:matrix.extend((1,0,0,0,0,1,0,0,0,0,1,0,-x,-y,-z,1))
    i=g.view(struct.pack('<'+'f'*len(matrix),*matrix))
    g.data['accessors'].append(dict(bufferView=i,componentType=5126,count=len(bind),type='MAT4'))
    skins=g.data.setdefault('skins',[])
    g.data['nodes'][node]['skin']=len(skins)
    skins.append(dict(joints=[i for i,p in bind],inverseBindMatrices=len(g.data['accessors'])-1,name=name+'_Skin'))


def author(out,tier,fly,tex):
    hi=tier=='highpoly';near=tier=='4000';far=tier=='400'
    n,k,t,j,w,q=(
      {'highpoly':(38,23,21,14,21,4),'4000':(14,7,7,3,5,4),'1500':(9,4,5,2,3,3),'400':(5,2,3,1,1,1)}
      if fly else {'highpoly':(42,25,25,18,0,6),'4000':(16,8,8,4,0,5),'1500':(11,5,6,2,0,5),'400':(5,2,3,1,0,5)}
    )[tier]
    g=Glb(tex);g.data['asset']['generator']='COLOSSUS HUNTER otherworld creature workshop'
    skin=g.material('Iridescent midnight carapace' if fly else 'Basalt-grey creased hide',.12 if fly else .025,.71 if fly else .87)
    ridge=g.material('Shoulder armor and keratin',.21,.74)
    flesh=g.material('Violet hinge membrane',.03,.88)
    eye=g.material('Turquoise compound eye' if fly else 'Ice-cyan slit eye',.09,.42,(.018,.168,.196))
    lens=g.material('Living turquoise photophore' if fly else 'Crystal growth seams',.08,.50,(.025,.28,.29) if fly else (.009,.105,.152))
    lilac=g.material('Orchid nacre' if fly else 'Clouded amethyst',.26,.48,(.078,.012,.086) if fly else (.019,.006,.028))
    blue=g.material('Blue inclusions in crystal',.30,.40,(.003,.033,.060))
    web=g.material('Translucent blue-violet wing film',.16,.48,(.011,.025,.062))
    g.data['materials'][web]['alphaMode']='BLEND'
    g.data['materials'][web]['pbrMetallicRoughness']['baseColorFactor'][-1]=.62
    for i,fac in [(skin,(.29,.29,.40) if fly else (.39,.46,.53)),
                  (ridge,(.31,.34,.46)),(flesh,(.39,.36,.43)),
                  (blue,(.091,.164,.31)),(lilac,(.22,.13,.25)),(web,(.16,.31,.52))]:
        g.data['materials'][i]['pbrMetallicRoughness']['baseColorFactor'][:3]=fac
    for i in (lens,blue,lilac,web):
        g.data['materials'][i]['normalTexture']['scale']=.23
    bark=(.080,.079,.125) if fly else (.114,.131,.156)
    armor=(.158,.118,.231) if fly else (.151,.170,.193)
    obs=(.077,.082,.121); palm=(.131,.11,.167); teal=(.134,.74,.65)
    violet=(.315,.17,.50); pale=(.296,.372,.401)
    root=g.node('Otherworld_Insect_Root' if fly else 'Void_Beast_Root')
    o=(0,.410 if fly else .495,0);body=g.node('Torso',o,root)
    def tube(p,r,c,m,d=0):
        nt,nj=(n,k) if d>0 else (max(3,t-2),max(1,j-1)) if d<0 else (t,j)
        return loft(p,r,nt,nj,c,m,.077 if m==skin else .027)
    def muscular(v,a,b,c,m,d=0):
        return tube([mul(v,l) for l in (-.15,.17,.53,.83,1.12)],
            [(a*.67,a*.61),(a,a*.90),(a*.65+b*.39,a*.61+b*.44),(b,b*.90),(b*.65,b*.72)],c,m,d)
    def oval(p,s,c,m,d=0):
        return plate(p,s,n if d>0 else t,k if d>0 else j,c,m,2 if m==skin else 0)
    chestPos=(0,.026,.145);chestWorld=add(o,chestPos);chest=g.node('Shoulder_Girdle',chestPos,body,'shell')
    jaws=[];appendages=[];tails=[];wings=[];legs=[]
    if fly:
        g.geo(body,[tube([(0,0,-.305),(0,.035,-.185),(0,.035,.034),(0,.055,.225),(0,.025,.336)],
                        [(.072,.059),(.151,.124),(.168,.150),(.126,.109),(.078,.071)],bark,skin,1)])
        cg=[oval((0,.026,.037),(.180,.119,.229),armor,ridge,1)]
        for s in (-1,1):
            cg.append(tube([(s*.124,.016,.145),(s*.148,.079,.015),(s*.176,.102,-.116),(s*.197,.081,-.233)],
                           [(.036,.041),(.067,.057),(.052,.046),(.002,.003)],( .192,.154,.295),ridge))
        g.geo(chest,cg)
        ap=(0,-.018,-.218);abdomen=g.node('Segmented_Abdomen',ap,body,'shell')
        shell=[tube([(0,.014,.033),(0,.018,-.091),(0,-.006,-.295),(0,-.041,-.514),(0,-.068,-.672)],
                    [(.079,.078),(.169,.139),(.176,.141),(.113,.092),(.021,.023)],bark,skin,1)]
        # A single lens set INTO the abdomen; edge plates frame both sides rather than floating above it.
        lens_geo=oval((0,-.047,-.277),(.195,.117,.215),teal,lens,1)
        ps,uv,idx,tints,mat=lens_geo
        # Color-only vascular ribs keep the profile continuous at a distance.
        tints=[tuple(c*(.48+.52*(.5+.5*math.cos((z+.28)*109+3*x))**.55) for c in col)
               for (x,y,z),col in zip(ps,tints)]
        shell.append((ps,uv,idx,tints,mat))
        for s in (-1,1):
            for i,z in enumerate((-.080,-.187,-.304,-.435,-.547) if not far else (-.133,-.347,-.52)):
                zf=abs(z);x=s*(.159-.32*(zf-.23)**2-.14*max(0,zf-.32))
                shell.append(tube([(x,.084-.04*zf,z+.042),(x*1.06,.027,z-.014),
                                  (x*.92,-.070,z-.044),(x*.66,-.135,z-.047)],
                                  [(.030,.029),(.034,.031),(.021,.026),(.002,.002)],
                                  armor if i%2 else violet,ridge,-1))
                if hi or (near and i%2==0):
                    shell.append(oval((x*.92,-.074,z-.044),(.016,.019,.014),violet,lilac))
        g.geo(abdomen,shell);tails.append(abdomen)
        tip=g.node('Abdomen_Tip',(0,-.057,-.581),abdomen)
        g.geo(tip,[tube([(0,.032,.015),(0,-.012,-.068),(0,-.055,-.154),(0,-.016,-.229)],
                       [(.054,.048),(.044,.042),(.024,.027),(.001,.001)],armor,ridge)])
        tails.append(tip)
    else:
        hips=[tube([(0,-.111,-.574),(0,-.068,-.405),(0,-.026,-.154),(0,.036,.143),(0,.014,.377)],
                        [(.083,.086),(.255,.202),(.290,.223),(.333,.247),(.223,.143)],bark,skin,1)]
        for j0,(p0,v0,w0,m0) in enumerate([
            ((-.143,.131,-.343),(-.133,.251,-.245),.138,blue),
            ((.100,.113,-.417),(.147,.182,-.196),.109,blue),
            ((-.055,.155,-.455),(.006,.192,-.141),.094,lilac),
        ]):
            hips.append(crystal(add(p0,(0,-.08,0)),add(v0,(0,.08,0)),w0,(.17,.31,.48),m0,j0,hi or near,q))
        g.geo(body,hips)
        cg=[tube([(0,.019,-.316),(0,.088,-.12),(0,.116,.112),(0,.047,.355)],
                 [(.226,.135),(.315,.211),(.324,.244),(.157,.153)],bark,skin,1)]
        clusters=[
            # Offset diamond slabs rooted below the shoulder surface.
            ((-.216,.179,.178),(-.344,.441,-.207),.147,(.161,.321,.481),blue),
            ((-.135,.249,.066),(-.089,.645,-.246),.181,(.162,.260,.401),blue),
            ((-.244,.218,-.042),(-.282,.381,-.281),.133,(.241,.198,.351),lilac),
            ((.154,.206,.136),(.181,.368,-.061),.136,(.271,.179,.333),lilac),
            ((-.062,.227,-.106),(-.008,.445,-.322),.138,(.21,.341,.50),blue),
            ((.242,.187,-.020),(.306,.284,-.128),.111,(.211,.341,.421),blue),
            ((-.281,.175,.063),(-.295,.204,.012),.091,(.130,.289,.418),blue)]
        for i,(p,v,r,c,m) in enumerate(clusters[:4] if far else clusters if near or hi else clusters[:6]):
            # Sink the irregular cluster bases below both the smooth and coarse chitin surface.
            da=(-.26*p[0],-.105,.009)
            cg.append(crystal(add(p,da),sub(v,da),r,c,m,i,not far,q))
            if not far:
                cg.append(shard(add(p,(0,-.067,0)),r*1.2,r*.50,r*1.28,max(3,t-2),max(1,j-1),obs,ridge,i))
            if hi or near and i in (0,1,3):
                cg.append(crystal(add(p,(.061,-.125,-.064)),add(mul(v,.42),(0,.065,0)),r*.50,
                                  (.119,.495,.65),lens,i+13,True,5))
        for side in (-1,1):
            for j0 in range(4 if hi else 2 if near else 1 if not far else 0):
                p=(side*(.267-.022*j0),.046,.233-j0*.143)
                cg.append(shard(p,.095,.094,.131, max(3,t-1),max(2,j-2),armor,ridge,j0+side))
        g.geo(chest,cg)
        tailVec=[(0,-.066,-.252),(0,-.042,-.240),(0,-.004,-.208),(0,.019,-.169),(0,.052,-.127),(0,.051,-.103)]
        radii=[.154,.133,.105,.078,.053,.030,.003]
        parent=body
        for i,v in enumerate(tailVec):
            nd=g.node('Heavy_Tail_'+str(i+1),(0,-.112,-.462) if i==0 else tailVec[i-1],parent,'tail' if i==0 else None)
            p=[muscular(v,radii[i],radii[i+1],bark,skin)];tails.append(nd)
            if i<3 and (i<2 or not far):
                p.append(crystal(add(mul(v,.30),(.036,.018,0)),
                         ((.06 if i%2==0 else -.05),.288-.044*i,-.118),.082-.013*i,
                         (.17,.27,.40),blue,i,not far,q))
            g.geo(nd,p);parent=nd
    neck=g.node('Neck',(0,.025 if fly else .041,.218 if fly else .271),chest)
    g.geo(neck,[tube([(0,.004,-.070),(0,.028,.028),(0,0,.173),(0,-.051,.245)],
                    [(.072,.060),(.100,.082),(.081,.066),(.053,.045)] if fly else
                    [(.185,.128),(.181,.148),(.143,.117),(.108,.102)],bark,skin)])
    head=g.node('Brow_and_Snout',(0,-.015,.164 if fly else .205),neck,'head')
    skull=[tube([(0,0,-.113),(0,.021,-.013),(0,.011,.099),(0,-.021,.212),(0,-.038,.303)],
                [(.070,.057),(.136,.113),(.099,.082),(.049,.041),(.005,.008)] if fly else
                [(.137,.101),(.179,.135),(.156,.112),(.126,.072),(.109,.051)],bark,skin,1)]
    skull.append(tube([(0,.065,-.102),(0,.096,.011),(0,.063,.114),(0,.015,.258),(0,-.020,.330)],
                      [(.086,.026),(.092,.048),(.063,.026),(.026,.012),(.001,.002)] if fly else
                      [(.093,.031),(.124,.047),(.083,.036),(.079,.036),(.071,.024)],armor,ridge))
    for side in (-1,1):
        x=side*(.103 if fly else .153)
        skull.append(oval((x,.029,.100),(.032,.046,.038) if fly else (.022,.015,.036),teal,eye))
        if not far:
            skull.append(tube([(x*.90,.067,.147),(x*1.17,.071,.073),(x*1.14,.067,-.045)],
                         [(.021,.017),(.048,.027),(.034,.023)],armor,ridge,-1))
            if not fly:
                skull.append(oval((side*.094,-.016,.286),(.013,.012,.018),obs,flesh))
        if fly:
            ant=g.node(('L' if side<0 else 'R')+'_Antenna',(x*.59,.081,.032),head)
            tip=g.node(('L' if side<0 else 'R')+'_Antenna_Tip',(side*.145,.131,-.118),ant)
            g.geo(ant,[tube([(0,0,0),(side*.063,.104,-.040),(side*.145,.131,-.118)],
                           [(.026,.022),(.019,.019),(.013,.014)],armor,ridge,-1)])
            g.geo(tip,[tube([(0,0,0),(side*.112,.073,-.088),(side*.171,.186,-.116)],
                           [(.014,.014),(.009,.009),(.001,.001)],violet,lilac,-1)])
            appendages.append((side,ant,tip))
    g.geo(head,skull)
    for side in (-1,1) if fly else (0,):
        jaw=g.node(('L' if side<0 else 'R')+'_Mandible' if fly else 'Lower_Jaw',(side*.070,-.051,.048),head)
        p=[tube([(0,0,-.042),(side*.032,-.016,.036),(side*.044,-.037,.129),(side*.010,-.023,.207)],
                 [(.023,.024),(.036,.036),(.024,.022),(.002,.002)] if fly else
                 [(.109,.055),(.138,.059),(.119,.044),(.088,.026)],palm if fly else bark,flesh)]
        if not fly and not far:
            for s in (-1,1):
                for i,z in enumerate((.078,.124,.157,.185) if hi else (.09,.148) if near else (.122,)):
                    pos=(s*(.108-.012*i),-.005,z)
                    p.append(tube([pos,add(pos,(-s*.009,.037,.009)),add(pos,(-s*.015,.076,.007))],
                             [(.018,.014),(.013,.014),(.001,.001)],pale,ridge,-1))
        g.geo(jaw,p);jaws.append((side,jaw))
    for s,key in ((-1,'L'),(1,'R')):
        dims=([
          (.112,.447,.252,.254,.289,.429,.286,.026,.502),
          (.141,.437,.141,.309,.250,.172,.335,.027,.220),
          (.135,.428,.025,.298,.266,-.135,.337,.026,-.158)]
          if fly else [
          (.232,.542,.286,.321,.266,.330,.309,.070,.466),
          (.198,.460,-.397,.301,.250,-.269,.294,.064,-.486)])
        for i,(hx,hy,hz,kx,ky,kz,px,py,pz) in enumerate(dims):
            H,K,F=(s*hx,hy,hz),(s*kx,ky,kz),(s*px,py,pz)
            A,B=sub(K,H),sub(F,K)
            a=g.node(f'{key}_Leg_{i+1}_Femur',sub(H,o),body,'left' if s<0 else 'right')
            b=g.node(f'{key}_Leg_{i+1}_Shin',A,a)
            c=g.node(f'{key}_Leg_{i+1}_Foot',B,b)
            legs.append((s,i,H,F,A,B,a,b,c))
            radii=(.040,.028,.016) if fly else (.177,.141,.093) if i==0 else (.156,.102,.066)
            w0,w1,w2=radii
            upper=[muscular(A,w0,w1,bark,skin)]
            lower=[muscular(B,w1,w2,bark,skin)]
            if not far:
                a0=add(mul(A,.49),(s*w0*.41,.039,.014))
                upper.append(shard(a0,w0*.80,w0*.55,w0*1.18,max(3,t-1),max(1,j-1),armor,ridge,i+s))
                for k0 in range(4 if hi and not fly else 2 if near else 1):
                    a0=add(mul(B,.20+k0*.184),(s*w1*.40,.025,.037))
                    lower.append(shard(a0,w1*.85,w1*.43,w1*1.09,max(3,t-1),max(1,j-1),armor,ridge,k0))
            toe=[]
            if fly:
                toe.append(tube([(0,.014,-.034),(s*.027,-.002,.002),(s*.029,-.012,.051),(s*.006,-.025,.104)],
                               [(.021,.024),(.028,.022),(.018,.014),(.001,.001)],armor,ridge))
            else:
                w1*=1.06 if i==0 else 1.18
                toe.append(tube([(0,.018,-.063),(0,.011,.019),(0,-.019,.127),(0,-.024,.175)],
                          [(w1*.68,.042),(w1,.062),(w1*.90,.037),(w1*.67,.017)],bark,skin))
                for j0 in ([-.5,.5] if far else [-1,0,1] if not hi else [-1.5,-.5,.5,1.5]):
                    x=j0*(.061 if i==0 else .045)
                    toe.append(tube([(x,-.009,.130),(x*1.075,-.026,.175),(x*1.14,-py+.003,.221-.018*abs(j0))],
                                    [(.027,.022),(.022,.017),(.004,.004)],pale,ridge,-1))
            g.geo(a,upper);g.geo(b,lower);g.geo(c,toe)
        if not fly:continue
        for small in (False,True):
            name=key+('_Rear_Wing' if small else '_Front_Wing')
            start=add(chestWorld,(s*(.141 if small else .158),.048 if small else .091,-.150 if small else -.054))
            knuckle=add(start,(s*(.323 if small else .432),.036 if small else .105,-.155 if small else -.086))
            a=g.node(name+'_Root',sub(start,chestWorld),chest,key)
            b=g.node(name+'_Elbow',sub(knuckle,start),a)
            g.geo(a,[muscular(sub(knuckle,start),.028 if small else .037,.016,armor,ridge,-1)])
            finish=([
               (.362,-.019,-.233),(.467,-.024,-.426),(.347,-.041,-.624),(.140,-.071,-.598),(-.078,-.061,-.453)]
               if small else [
               (.465,.121,.012),(.752,.222,-.044),(.560,.138,-.252),(.358,.060,-.424),(.041,-.040,-.388)])
            tips=[];points=[];fingers=[]
            for i,(x,y,z) in enumerate(finish):
                v=(s*x,y,z);nd=g.node(f'{name}_Vein_{i+1}',(0,0,0),b)
                ti=g.node(f'{name}_Tip_{i+1}',v,nd);tips.append(ti);points.append(add(knuckle,v))
                fingers.append(nd)
                if not far or i in (1,3):
                    r=.0047 if i!=1 else .010
                    p=[tube([(0,0,0),add(mul(v,.35),(s*.018,.010,.018)),mul(v,.76),v],
                           [(r*1.6,r*1.4),(r,r*.66),(r*.49,r*.45),(.0003,.0003)],
                           (.315,.239,.510) if i%2 else (.108,.315,.571),lilac if i%2 else ridge,-1)]
                    if hi or near and i in (1,3):
                        z0=mul(v,.59);end=add(mul(v,.88),(s*.024,.012,.038 if i%2 else -.034))
                        p.append(tube([z0,mix(z0,end,.43),end],[(r*.48,r*.43),(r*.27,r*.29),(.0004,.0004)],
                                 (.22,.45,.565),ridge,-1))
                    g.geo(nd,p)
            wing(g,root,name+'_Film',s,start,knuckle,a,b,tips,points,w,web)
            wings.append((s,small,a,b,fingers))

    clips=[('Idle',2.67),('Walk',1.28 if fly else 1.36),('Run',.69 if fly else .82),
           ('Attack',.98 if fly else 1.14),('Hit',.22),('Death',1.10)]
    if fly:clips += [('Flight',.72),('Poison',1.09)]
    for name,duration in clips:
        N=max(16,round(duration*48));times=[duration*i/N for i in range(N+1)];tracks={}
        for i in range(N+1):
            u=i/N;phase=u*TAU;walk=name in ('Walk','Run');run=name=='Run'
            airborne=name=='Flight';poison=name=='Poison';attack=name in ('Attack','Poison')
            coil=soften(u/.37)*(1-soften((u-.40)/.19)) if attack else 0
            thrust=soften((u-.40)/.19)*(1-soften((u-.59)/.41)) if attack else 0
            hit=(1-u)*math.sin(math.pi*u) if name=='Hit' else 0
            down=soften(u/.91) if name=='Death' else 0
            dz=(.041 if fly else .059)*thrust-.020*coil
            dy=(.022 if run else .013 if walk else .006)*math.cos(phase*(2 if walk else 1))*(1-down)
            dy+=.068*coil-.036*thrust-.059*hit-(.196 if fly else .293)*down
            if airborne:dy+=.027*math.sin(phase+.71)
            rx=-.252*coil+.281*thrust+.14*hit+.19*down-.084*airborne
            ry=.043*math.sin(phase)*(1-down)+.25*hit+.17*down
            rz=(.029 if fly else .054)*math.sin(phase)*(1-down)+.18*hit+(.83 if fly else .56)*down
            def put(n,k,v):tracks.setdefault((n,k),[]).append(v)
            def quat(x=0,y=0,z=0):return qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x))
            def rot(n,x=0,y=0,z=0):put(n,'rotation',quat(x,y,z))
            Q=quat(rx,ry,rz)
            put(body,'translation',add(o,(0,dy,dz)));put(body,'rotation',Q)
            rot(chest,-.051*math.cos(phase)*(1-down)-.082*coil+.099*thrust,-ry*.50,-rz*.48)
            rot(neck,-.22*coil+.20*thrust+.12*hit+.21*down,-.63*ry,.10*down)
            rot(head,.053*math.cos(phase)*(1-down)-.18*coil+.11*thrust+.14*hit,-.30*ry,.035*down)
            for s,nd in jaws:
                rot(nd,(.29 if fly else .51)*coil+(.49 if poison else .23)*thrust+.18*down,
                    s*(.24*coil+.58*thrust+.06*math.sin(phase)*(1-down)),s*.11*thrust)
            for s,a,b in appendages:
                rot(a,-.22*coil+.20*thrust-.44*down+.061*math.sin(phase+s*.23),s*.16*thrust,s*.07*math.cos(phase))
                rot(b,.13*math.sin(phase-.62)*(1-down)+.24*hit+.42*down,0,s*.091*math.sin(phase-.52))
            for j0,nd in enumerate(tails):
                amp=(.075 if fly else .152) if walk or airborne else .058
                rot(nd,.041*math.sin(phase-.45*j0)*(1-down)-(.39 if fly else .13)*coil+.12*thrust+.081*down,
                    amp*math.cos(phase-j0*.48)*(1-down)+.155*down,.056*down)
            for s,k0,H,F,A,B,a,b,c in legs:
                # Alternating tripod on the insect; the beast uses four beat walk and diagonal run.
                off=((k0+(s>0))%2)*.50 if fly or run else (k0*.25+(s>0)*.50)
                p=(u+off)%1;stance=.54 if run else .69
                sweep=p/stance if p<stance else 1-soften((p-stance)/(1-stance))
                lift=math.sin(math.pi*(p-stance)/(1-stance))**1.30 if p>stance else 0
                step=(.26 if run else .176)*(.5-sweep) if walk else 0
                up=(.118 if run else .066)*lift if walk else 0
                if fly and (airborne or attack):
                    up+=.190+.025*math.sin(phase-.36*k0+s*.38)
                    step-=.131+.014*k0
                    if attack and k0==0: step+=.177*thrust;up+=.063*coil
                elif attack and k0==0:
                    up+=.098*coil;step+=.088*thrust-.044*coil
                target=(F[0]*(1+.188*down),F[1]+up,F[2]+step+(.069 if k0 else -.105)*down)
                local=add(o,rotate(sub(sub(target,(0,dy,dz)),o),inv(Q)))
                r0,r1,r2=leg_angles(H,local,A,B)
                put(a,'rotation',r0);put(b,'rotation',r1)
                put(c,'rotation',qmul(r2,axisq((1,0,0),up*(3 if fly else 1.85)+.17*down)))
            for s,small,a,b,fingers in wings:
                w0=phase-(.55 if small else 0)
                fold=.17 if airborne else .31 if poison else .54
                flap=(.63 if small else .83)*math.sin(w0)+.11*math.sin(2*w0-.47) if airborne else .078*math.sin(w0)-.43*thrust+.11*coil
                rot(a,.091*coil+.06*down,s*(-fold-.29*down),s*(flap+.136-.36*down))
                rot(b,.102*math.cos(w0)*(1-down),s*(.23*fold-.11*thrust),
                    s*((.29*math.sin(w0-.68) if airborne else .075*math.sin(w0-.7))+.16*down))
                for j0,n0 in enumerate(fingers):
                    rot(n0,.121*math.sin(w0-.28*j0)*(1-down)+.060*thrust,
                        s*(j0*.038*fold-.044*coil),s*(.16*math.sin(w0-.34*j0)*(1-down)-.031*j0*thrust))
        g.anim(name,times,[(n,k,v) for (n,k),v in tracks.items()])
    g.write(out)
    print(json.dumps(dict(stem=out.stem,triangles=g.tris,joints=len(g.data['nodes']),tracks=len(g.data['animations'][0]['channels']))))


if __name__=='__main__':
    d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True)
    for stem,fly in (('otherworld_insect',True),('void_beast',False)):
        tex=maps(fly)
        for tier in ('highpoly','4000','1500','400'):author(d/(stem+'_'+tier+'.glb'),tier,fly,tex)
