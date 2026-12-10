#!/usr/bin/env python3
"""Basalt-backed magma beetle and ember monitor, authored for all four LOD tiers."""
import json, math, random, sys
from pathlib import Path
from create_grassland_boss import Glb, TAU, add, sub, mul, inv, rotate, axisq, qmul, soften, loft, plate, png, unit
from create_ruins_creatures import shard
from create_forest_creatures import leg_angles

BASALT=(.067,.061,.056);SLATE=(.109,.107,.103);COAL=(.053,.050,.047)
SCALE=(.152,.095,.071);FOLD=(.114,.062,.041);WARM=(.207,.082,.030)
ASH=(.292,.220,.166);HOT=(.347,.044,.010);EYE=(.445,.181,.014)

def tectonic_texture(lizard):
    n=256; rng=random.Random(14389 if lizard else 13873)
    height=[];pigment=[]
    for y in range(n):
        h=[];p=[]
        for x in range(n):
            a=x/n*TAU;b=y/n*TAU;t=rng.random()-.5
            f=math.sin(11*a+6*b+.53*math.sin(7*b-2*a))
            if lizard:
                u=(x*15/n+.27*math.sin(b*4))%1;v=(y*18/n+.16*math.sin(a*7))%1
                ridge=soften(((abs(u-.5)**1.8+abs(v-.5)**1.8)-.33)*5)
                z=.66-.25*ridge+.074*f+.07*t
            else:
                r=abs(math.sin(16*b+5*a+.75*math.sin(6*a-7*b)))
                pore=max(0,1-r*9);z=.53+.11*f+.13*math.cos(5*a-3*b)**3-.23*pore+.10*t
            h.append(z);p.append(132+118*z+9*f+14*t)
        height.append(h);pigment.append(p)
    def c(v):return max(0,min(255,round(v)))
    def normal(x,y):
        z=height
        v=unit(((z[y][(x-1)%n]-z[y][(x+1)%n])*.91,(z[(y-1)%n][x]-z[(y+1)%n][x])*.91,1))
        return tuple(c(127.5+127.5*i) for i in v)
    def col(x,y):
        b=pigment[y][x]
        return (c(b+12),c(b),c(b-12)) if lizard else (c(b+3),c(b),c(b-4))
    def rough(x,y):
        b=height[y][x]
        return (255,c(217-27*b if lizard else 235-28*b),c(171+b*43))
    return [png(n,fn) for fn in (col,normal,rough)]

def limb(b,a,r,n,k,c,m,bend=(0,0,0)):
    return loft([mul(b,-.11),mul(b,.22),add(mul(b,.57),bend),mul(b,1.08)],
                [(a*.67,a*.74),(a,a*.76),((a+r)*.58,(a+r)*.52),(r*.70,r*.70)],n,k,c,m,.112)

def sail(x,y,z,w,h,l,n,k,col,mat):
    # A thin raised ridge with an asymmetric point, not a row of spheres.
    return loft([(x,y-.011,z+.067*l),(x,y+.30*h,z-.12*l),(x-.12*w,y+.73*h,z-.46*l),(x+.10*w,y+h,z-.82*l)],
                [(w,l*.57),(w*.85,l*.45),(w*.42,l*.26),(.001,.002)],n,k,col,mat,.081)

def dorsal_height(x,z,panels):
    top=None
    for vertices,_,inds,_,_ in panels:
        for i in range(0,len(inds),3):
            ax,ay,az=vertices[inds[i]];bx,by,bz=vertices[inds[i+1]];cx,cy,cz=vertices[inds[i+2]]
            if x<min(ax,bx,cx) or x>max(ax,bx,cx) or z<min(az,bz,cz) or z>max(az,bz,cz):continue
            d=(bx-ax)*(cz-az)-(cx-ax)*(bz-az)
            if abs(d)<1e-10:continue
            u=((x-ax)*(cz-az)-(z-az)*(cx-ax))/d
            v=((bx-ax)*(z-az)-(bz-az)*(x-ax))/d
            if u<-.00001 or v<-.00001 or u+v>1.00001:continue
            y=ay+u*(by-ay)+v*(cy-ay)
            top=y if top is None else max(top,y)
    return top

def author(path,tier,lizard,tex):
    hi=tier=='highpoly';near=tier in ('highpoly','4000');far=tier=='400'
    n,k,t,j={'highpoly':(38,24,23,16),'4000':(15,8,9,4),'1500':(9,5,6,3),'400':(5,2,3,2)}[tier]
    g=Glb(tex); g.data['asset']['generator']='COLOSSUS HUNTER basalt creature workshop'
    armor=g.material('Fractured basalt' if not lizard else 'Cold charred scales',.085,.88)
    flex=g.material('Recessed copper joints' if not lizard else 'Elastic chest folds',.024,.82)
    ember=g.material('Incandescent seam interior' if not lizard else 'Glowing dorsal rim',.028,.72,(.30,.048,.008))
    horn=g.material('Dark horn and claws',.045,.76)
    eye=g.material('Deep orange eyes',.018,.57,(.22,.065,.008))
    root=g.node('Ember_Monitor_Root' if lizard else 'Magma_Beetle_Root')
    origin=(0,.317 if lizard else .272,0)
    body=g.node('Pelvis' if lizard else 'Prothorax',origin,root)
    legs=[];tails=[];mandibles=[]
    if not lizard:
        g.geo(body,[loft([(0,-.027,-.254),(0,-.005,-.081),(0,.008,.098),(0,-.017,.237),(0,-.054,.306)],
                 [(.089,.060),(.198,.114),(.201,.116),(.151,.079),(.057,.042)],n,k,COAL,flex,.13)])
        shell=g.node('Basalt_Pronotum',(0,.033,-.025),body,'shell')
        covers=[shard((0,.046,.061),.248,.120,.251,n,k,SLATE,armor,91)]
        for s in [-1,1]:
            p=(s*.148,.065,.185)
            covers.append(loft([p,add(p,(s*.032,-.011,.100)),add(p,(s*.064,-.038,.134))],
                         [(.057,.049),(.048,.037),(.002,.002)],max(3,t),max(1,j),BASALT,armor,.108))
        g.geo(shell,covers)
        head=g.node('Brow',(0,-.039,.228),body,'head')
        hg=[shard((0,.005,.077),.150,.080,.147,max(4,t),max(2,j),BASALT,armor,83)]
        for s in [-1,1]:
            hg.append(plate((s*.098,.035,.144),(.032,.020,.023),max(3,t-2),max(1,j-1),EYE,eye))
        g.geo(head,hg)
        for s,key in [(-1,'L'),(1,'R')]:
            jaw=g.node(key+'_Basalt_Hook',(s*.061,-.031,.146),head)
            mandibles.append((s,jaw))
            a=[loft([(0,0,-.037),(s*.076,-.018,.071),(s*.093,-.001,.145),(s*.131,.097,.187),(s*.094,.154,.155)],
                    [(.053,.053),(.047,.044),(.042,.034),(.024,.025),(.002,.002)],max(4,t),max(2,j),SLATE,horn,.139)]
            if near:
                a.append(loft([(s*.088,-.013,.121),(s*.044,.015,.149),(s*.033,.064,.175)],[(.025,.022),(.018,.014),(.001,.002)],max(3,t-2),max(1,j-2),WARM,horn))
            g.geo(jaw,a)
        mid=(0,-.004,-.162)
        abdomen=g.node('Abdomen_Flex_Joint',mid,body)
        g.geo(abdomen,[loft([(0,.014,.052),(0,.011,-.055),(0,.002,-.220),(0,-.016,-.393),(0,-.004,-.495)],
               [(.130,.087),(.213,.118),(.239,.143),(.154,.093),(.051,.038)],n,k,WARM,flex,.124)])
        for s,key in [(-1,'L'),(1,'R')]:
            el=g.node(key+'_Split_Elytron',(s*.087,.027,-.066),abdomen)
            tails.append((s,el))
            centers=[.004,-.148,-.276] if not far else [-.050,-.232]
            panels=[shard((s*.039,.043-i*.009,z),[.167,.159,.128][i],[.147,.131,.091][i],
                          .141 if i<2 else .105,n if i<2 else t,max(2,k-2),
                          BASALT if i!=1 else SLATE,armor,i*3+s) for i,z in enumerate(centers)]
            cs=panels[:]
            for i,z in enumerate(centers):
                # Trace the brow of each plate on the actual geometry. The narrow
                # line is embedded in the surface even on low-poly game LODs.
                line=[]; widths=[]
                for u0 in range(7):
                    u=u0/6
                    x=s*(.155-.131*u)
                    zz=z-.063-.022*math.sin(math.pi*u)+.013*math.sin(10*u+i)
                    y=dorsal_height(x,zz,panels)
                    if y is None:
                        x*=.78;y=dorsal_height(x,zz,panels)
                    p=(x,(y if y is not None else .062)+.0025,zz)
                    line.append(p)
                    w=.003+.004*math.sin(math.pi*u)+.0018*math.sin(u*15+i)
                    widths.append((w,w*.77))
                cs.append(loft(line,widths,max(3,t-3),max(1,j-2),HOT,ember,.05))
                if hi:
                    for q in range(3):
                        x=s*(.040+.039*q);zz=z-.037
                        y=dorsal_height(x,zz,panels)
                        p=(x,(y if y is not None else .088)-.001,zz)
                        cs.append(loft([p,add(p,(s*.019,.004,-.017)),add(p,(s*.024,-.009,-.029+.006*q))],
                                       [(.012,.015),(.008,.009),(.002,.002)],max(3,t-4),max(1,j-3),SLATE,armor))
            g.geo(el,cs)
        hips=[(.131,.268,.157,.344,.367,.287,.513,.030,.444),
              (.166,.269,.045,.431,.377,.054,.622,.029,-.014),
              (.153,.261,-.087,.402,.347,-.265,.525,.026,-.502)]
    else:
        g.geo(body,[loft([(0,-.033,-.326),(0,.001,-.196),(0,.030,-.013),(0,.026,.144),(0,.004,.291)],
          [(.041,.047),(.124,.103),(.158,.136),(.132,.125),(.083,.076)],n,k,SCALE,flex,.104)])
        shell=g.node('Ember_Ridge',(0,.034,.019),body,'shell')
        spinal=[loft([(0,.020,-.286),(0,.066,-.178),(0,.082,-.033),(0,.078,.121),(0,.038,.251)],
                   [(.056,.048),(.108,.066),(.129,.076),(.109,.073),(.068,.038)],n,k,COAL,armor,.128)]
        for i,z in enumerate([.186,.112,.035,-.044,-.127,-.212,-.268] if near else [.184,.079,-.042,-.144,-.245] if not far else [.179,.024,-.139,-.244]):
            height=.115-.010*i
            q=(0,.119-.007*i,z)
            spinal.append(sail(*q,.031,height,.110,max(3,t-1),max(1,j-1),BASALT,armor))
            spinal.append(sail(.003,.155-.010*i,z-.017,.010,height*.70,.056,max(3,t-4),max(1,j-2),HOT,ember))
        g.geo(shell,spinal)
        neck=g.node('Arched_Cervicals',(0,.040,.208),body)
        neckGeo=[loft([(0,-.007,-.075),(0,.039,.014),(0,.082,.109),(0,.099,.201)],
              [(.111,.094),(.099,.092),(.075,.071),(.060,.051)],n,k,SCALE,flex,.107)]
        for i in range(3 if not far else 2):
            y,z=.106+i*.024,-.014+i*.056
            neckGeo.append(sail(0,y,z,.029,.098+.014*i,.11,max(3,t-2),max(1,j-1),COAL,armor))
            neckGeo.append(sail(0,y+.029,z-.018,.010,.076+.009*i,.068,max(3,t-4),max(1,j-2),HOT,ember))
        g.geo(neck,neckGeo)
        head=g.node('Scout_Snout',(0,.089,.173),neck,'head')
        p=[loft([(0,.009,-.091),(0,.021,-.023),(0,.008,.076),(0,-.026,.187),(0,-.028,.252)],
                [(.070,.058),(.105,.074),(.087,.046),(.045,.023),(.023,.012)],n,k,BASALT,armor,.064)]
        for s in [-1,1]:
            p.append(plate((s*.089,.032,.056),(.024,.018,.024),max(4,t-2),max(1,j-1),EYE,eye))
            p.append(shard((s*.080,.052,.055),.036,.019,.063,max(3,t-2),max(1,j-2),SLATE,armor,s+9))
        g.geo(head,p)
        jaw=g.node('Lower_Jaw',(0,-.037,-.027),head);mandibles.append((1,jaw))
        q=[loft([(0,.002,-.048),(0,-.025,.036),(0,-.031,.144),(0,-.028,.235)],
                 [(.065,.044),(.086,.044),(.068,.026),(.033,.013)],max(4,t),j,FOLD,flex,.078)]
        if near:
            for s in [-1,1]:
                for i in range(3):
                    a=(s*(.076-.012*i),-.023,.079+.046*i)
                    q.append(loft([a,add(a,(-s*.004,.027,.011)),add(a,(-s*.009,.045,.014))],
                             [(.012,.009),(.008,.007),(.001,.001)],max(3,t-4),max(1,j-2),ASH,horn))
        g.geo(jaw,q)
        vectors=[(0,-.036,-.223),(0,-.050,-.191),(0,-.041,-.172),(0,-.009,-.147),(0,.012,-.120),(0,.031,-.096),(.009,.050,-.071),(.021,.037,-.044)]
        radii=[.109,.088,.066,.051,.038,.027,.018,.009,.001]
        prev=body
        for i,v in enumerate(vectors):
            pivot=(0,.009,-.259) if i==0 else vectors[i-1]
            nd=g.node('Whip_Tail_'+str(i+1),pivot,prev,'tail' if i==0 else None)
            prev=nd;tails.append((i,nd));a,b=radii[i:i+2]
            tail=[loft([mul(v,f) for f in (-.12,.21,.64,1.07)],[(a,a*.87),(a*.93,a*.81),((a+b)*.55,(a+b)*.48),(b,b*.85)],t,max(1,j),SCALE,flex,.10)]
            if i<6 and (not far or i in (0,2)):
                x,y,z=add(mul(v,.51),(0,a*.53,0))
                tail.append(sail(x,y,z,a*.33,a*.73,abs(v[2])*.48,max(3,t-2),max(1,j-2),BASALT,armor))
                if near:tail.append(sail(x,y+.021,z-.016,a*.19,a*.62,abs(v[2])*.30,max(3,t-4),max(1,j-2),HOT,ember))
            g.geo(nd,tail)
        hips=[(.114,.304,.155,.261,.175,.203,.275,.060,.302),(.125,.302,-.164,.279,.174,-.265,.320,.059,-.136)]
    for s,key in [(-1,'L'),(1,'R')]:
        for i,(hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate(hips):
            H=(s*hx,hy,hz);K=(s*kx,ky,kz);F=(s*fx,fy,fz);A=sub(K,H);B=sub(F,K)
            a=g.node(key+str(i+1)+'_Femur',sub(H,origin),body,'left' if s<0 else 'right')
            b=g.node(key+str(i+1)+'_Tibia',A,a);c=g.node(key+str(i+1)+'_Foot',B,b)
            legs.append((s,i,H,F,A,B,a,b,c))
            va=.075 if lizard else .044
            vb=.047 if lizard else .033
            p=[limb(A,va*(1.25 if i==0 and not lizard else 1),vb,t,j,SCALE if lizard else BASALT,flex,(s*.011,.009,-.001))]
            q=[limb(B,vb,.032 if lizard else .011,t,j,FOLD if lizard else COAL,armor,(s*.009,.003,0))]
            if not far:
                p.append(shard(mul(A,.37),va*.88,va*.61,.090 if lizard else .074,max(3,t-2),max(1,j-2),BASALT,armor,i+7))
                if near and not lizard:
                    x=mul(B,.42)
                    q.append(loft([x,add(x,(s*.042,-.008,-.022)),add(x,(s*.059,-.021,-.031))],
                       [(.026,.021),(.018,.015),(.001,.001)],max(3,t-3),max(1,j-2),SLATE,armor))
            g.geo(a,p);g.geo(b,q)
            if lizard:
                ft=[loft([(0,.018,-.035),(0,-.009,.030),(0,-.031,.100),(0,-.037,.136)],[(.031,.034),(.047,.037),(.064,.028),(.043,.019)],max(4,t),max(2,j),SCALE,flex,.11)]
                for v in ([0] if far else [-1,0,1] if not hi else [-1.5,-.5,.5,1.5]):
                    x=v*.033
                    ft.append(loft([(x,-.031,.111),(x*1.23,-.044,.167),(x*1.44,-.057,.206-.020*abs(v))],
                       [(.017,.015),(.014,.011),(.001,.001)],max(3,t-3),max(1,j-2),ASH,horn))
            else:
                ft=[loft([(0,.005,-.031),(s*.009,-.007,.032),(s*.025,-.024,.074),(s*.040,-.025,.099)],
                      [(.018,.015),(.017,.012),(.012,.009),(.002,.002)],max(3,t-1),max(1,j-1),COAL,horn)]
            g.geo(c,ft)
    clips=[('Idle',2.30 if lizard else 2.7),('Walk',.93 if lizard else 1.43),('Run',.61 if lizard else .95),('Attack',.95 if lizard else 1.13),('Hit',.22),('Death',1.10)]
    for name,length in clips:
        steps=max(16,round(length*46)); times=[length*i/steps for i in range(steps+1)];tracks={}
        for i in range(steps+1):
            u=i/steps;w=TAU*u;walk=name in ('Walk','Run');run=name=='Run';attack=name=='Attack'
            ready=soften(u/.38)*(1-soften((u-.40)/.19)) if attack else 0
            snap=soften((u-.43)/.16)*(1-soften((u-.60)/.37)) if attack else 0
            hurt=math.sin(math.pi*u)*(1-u) if name=='Hit' else 0
            down=soften(u/.85) if name=='Death' else 0
            y=(.021 if lizard and run else .012 if walk else .004)*math.cos((2 if walk else 1)*w)*(1-down)
            y+=.025*ready-.029*snap-.073*hurt-(.211 if lizard else .203)*down
            yaw=(.133 if lizard and walk else .050 if walk else .034)*math.sin(w)*(1-down)+.087*hurt+.14*down
            roll=(.064 if lizard else .039)*math.sin(w)*(1-down)+.18*hurt+(.45 if lizard else .57)*down
            pitch=-(.125 if lizard else .241)*ready+.219*snap+.15*hurt+.17*down
            def put(n,c,v):tracks.setdefault((n,c),[]).append(v)
            def quat(a=0,b=0,c=0):return qmul(qmul(axisq((0,0,1),c),axisq((0,1,0),b)),axisq((1,0,0),a))
            def rot(n,a=0,b=0,c=0):put(n,'rotation',quat(a,b,c))
            q=quat(pitch,yaw,roll)
            put(body,'translation',add(origin,(0,y,0)));put(body,'rotation',q)
            rot(shell,.039*math.cos(w)*(1-down)+.04*ready-.075*snap,-.41*yaw,-.43*roll)
            rot(head,-.19*ready+.18*snap+.18*hurt+.24*down,-.29*yaw,.12*down)
            if lizard:
                rot(neck,-.24*ready+.30*snap+.20*hurt+.18*down,-.41*yaw,.14*down)
                rot(mandibles[0][1],.04*math.sin(w)*(1-down)+.67*ready-.095*snap+.18*down)
                for j0,nd in tails:
                    rot(nd,.049*math.sin(w-.53*j0)+.071*ready-.049*snap,
                          (.181 if walk else .079)*math.cos(w-.62*j0)*(1-down)+.10*snap+.13*down,.075*down)
            else:
                rot(abdomen,.047*math.sin(w)*(1-down)-.095*ready+.06*snap,-.39*yaw,-.45*roll)
                for s,nd in tails:
                    rot(nd,.018*math.sin(w+s*.51)*(1-down)+.048*ready+.064*hurt,s*(.024+.062*ready+.12*down),s*(.035+.21*down))
                for s,nd in mandibles:
                    rot(nd,.093*ready-.13*snap,s*(.087+.52*ready-.16*snap+.20*down),s*.127*down)
            for s,i0,H,F,A,B,a,b,c in legs:
                if lizard and not run:offset=(.50 if s>0 else 0)+(.25 if i0==1 else 0)
                else:offset=.50 if ((s>0)==(i0%2==0)) else 0
                pp=(u+offset)%1;support=(.54 if lizard else .66) if run else (.64 if lizard else .75)
                sweep=pp/support if pp<support else 1-soften((pp-support)/(1-support))
                lift=math.sin(math.pi*(pp-support)/(1-support))**1.25 if pp>support else 0
                stride=(.332 if run else .173) if lizard else (.199 if run else .102)
                lo=(.104 if run else .059) if lizard else (.070 if run else .039)
                push=.119*snap if i0==0 else -.042*snap
                z=F[2]+(stride*(.5-sweep) if walk else 0)+push+(.09 if i0%2==0 else -.11)*down
                dy=(lo*lift if walk else 0)+max(0,push)*.29
                aim=(F[0]*(1+.28*down),F[1]+dy,z)
                res=add(origin,rotate(sub(sub(aim,(0,y,0)),origin),inv(q)))
                r1,r2,r3=leg_angles(H,res,A,B)
                put(a,'rotation',r1);put(b,'rotation',r2);put(c,'rotation',qmul(r3,axisq((1,0,0),dy*2.5+.13*down)))
        g.anim(name,times,[(n,ch,v) for (n,ch),v in tracks.items()])
    g.write(path)
    print(json.dumps(dict(stem=path.stem,triangles=g.tris,joints=len(g.data['nodes']),tracks=len(g.data['animations'][0]['channels']))))

if __name__=='__main__':
    d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True)
    for stem,lizard in [('magma_beetle',False),('ember_monitor',True)]:
        tex=tectonic_texture(lizard)
        for tier in ['highpoly','4000','1500','400']:
            author(d/(stem+'_'+tier+'.glb'),tier,lizard,tex)
