#!/usr/bin/env python3
"""Articulated desert scorpion and flightless dune drake; +Z is forward."""
import json, math, random, sys
from pathlib import Path

from create_grassland_boss import Glb, TAU, add, sub, mul, inv, rotate, axisq, qmul, soften, loft, plate, png, surface, unit
from create_ruins_creatures import shard
from create_forest_creatures import leg_angles

SAND=(.398,.267,.129)
GOLD=(.312,.215,.104)
CHEST=(.222,.125,.062)
DARK=(.096,.056,.032)
RED=(.186,.061,.033)
BONE=(.466,.336,.191)
SHADOW=(.145,.108,.073)

def dune_texture(scorpion):
    size=256
    rnd=random.Random(9007 if scorpion else 10511)
    relief=[]; pigments=[]
    for y in range(size):
        rv=[]; pv=[]
        for x in range(size):
            a,b=x/size*TAU,y/size*TAU
            grain=rnd.random()
            veins=math.sin(4*a+7*b+.77*math.sin(3*a-4*b))
            if scorpion:
                rim=abs(math.sin(11*b+3*a+.45*math.sin(7*a)))
                recess=max(0,1-11*rim)
                terrain=.46+.10*math.sin(3*a-5*b)*math.cos(4*a+2*b)+.075*veins-.21*recess
                shade=177+66*terrain+6*veins
            else:
                u=(x/size*15+.19*math.sin(8*b))%1
                v=(y/size*13+.28*math.sin(6*a))%1
                r=(abs(u-.5)**1.55+abs(v-.5)**1.8)
                rim=soften((r-.29)*4.3)
                c=math.cos(5*b+.67*math.sin(a)+.4*math.sin(3*a))
                terrain=.60-.29*rim+.052*veins
                shade=174+68*terrain-48*max(0,c)**3+5.3*veins
            rv.append(terrain+.074*(grain-.5))
            pv.append(shade+11*(grain-.5))
        relief.append(rv);pigments.append(pv)
    def c(v): return max(0,min(255,round(v)))
    def color(x,y):
        p=pigments[y][x]
        return (c(p+14),c(p-1),c(p-18)) if scorpion else (c(p+11),c(p-4),c(p-19))
    def normal(x,y):
        u=unit(((relief[y][(x-1)%size]-relief[y][(x+1)%size])*.94,
                (relief[(y-1)%size][x]-relief[(y+1)%size][x])*.94,1))
        return tuple(c(127.5+127.5*v) for v in u)
    def mr(x,y):
        a=relief[y][x]
        return (255,c(238+14*(.59-a)),c(165+32*a))
    return [png(size,f) for f in (color,normal,mr)]

def scute(center,wide,height,length,n,k,col,mat,seed):
    # Overlapping leaf plates have a central keel and a pinched, rearward tip.
    def pos(u,v):
        a=u*TAU;b=(v-.5)*math.pi
        s,z,h=math.cos(a),math.sin(a),math.sin(b)
        d=max(.0001,math.cos(b))**.64
        s=math.copysign(abs(s)**.88,s)
        z=math.copysign(abs(z)**.78,z)
        x=s*d*wide*(.74+.23*z+.038*math.sin(a*5+seed))
        zz=z*d*length
        yy=height*(h*(.87 if h>=0 else .26)*(.72+.28*(1-abs(s)))+.29*max(0,1-(abs(s)*2.7))*max(0,h))
        return add(center,(x,yy,zz)),.72+.27*max(0,h)+.081*math.sin(5*a+v*17+seed)
    return surface(n,k,pos,col,mat,True)

def shell(center,w,h,l,n,k,c,m,seed):
    return shard(center,w,h,l,n,k,c,m,seed)

def joint_mesh(vec,a,b,n,k,color,material,bend=(0,0,0),ridges=.08):
    points=[mul(vec,-.08),mul(vec,.20),add(mul(vec,.62),bend),mul(vec,1.07)]
    return loft(points,[(a*.74,a*.72),(a,a*.84),(.46*a+.54*b,.41*a+.48*b),(b*.68,b*.64)],n,k,color,material,ridges)

def author(path,tier,scorpion,tex):
    hi=tier=='highpoly'; near=tier in ('highpoly','4000'); far=tier=='400'
    n,k,t,j={'highpoly':(36,25,24,17),'4000':(14,8,8,5),'1500':(9,5,6,3),'400':(5,3,3,2)}[tier]
    if scorpion:
        n,k,t,j={'highpoly':(36,25,24,17),'4000':(13,8,8,4),'1500':(8,4,5,3),'400':(5,2,3,1)}[tier]
    elif tier=='4000':
        n=12
    g=Glb(tex)
    g.data['asset']['generator']='COLOSSUS HUNTER desert creature workshop'
    car=g.material('Wind-scoured chitin' if scorpion else 'Sand-polished scale plates',.064,.90)
    hide=g.material('Dark joint membrane' if scorpion else 'Flexible granular flank',.02,.91)
    tip=g.material('Oxide-stained venom barb' if scorpion else 'Dune digging claws',.05,.82)
    eye=g.material('Small shaded eye',.02,.48,(.13,.044,.009))
    rt=g.node('Dune_Scorpion_Root' if scorpion else 'Sand_Drake_Root')
    origin=(0,.270 if scorpion else .292,0)
    body=g.node('Prosoma' if scorpion else 'Pelvis',origin,rt)
    tails=[]; legs=[]; claws=[]
    neck=None
    if scorpion:
        g.geo(body,[loft([(0,-.004,-.28),(0,.018,-.142),(0,.034,.045),(0,.008,.229),(0,-.010,.288)],
             [(.048,.032),(.152,.083),(.193,.106),(.132,.078),(.046,.030)],n,k,CHEST,hide,.074)])
        head=g.node('Eyes_and_forehead',(0,.041,.118),body,'head')
        p=[shell((0,.038,.010),.181,.096,.182,n,k,SAND,car,6),
           loft([(0,.032,.103),(0,-.002,.171),(0,-.025,.226)],[ (.112,.045),(.099,.034),(.031,.015)],t,j,GOLD,car)]
        for s in [-1,1]:
            p.append(plate((s*.037,.061,.160),(.015,.012,.018),max(3,t-1),max(1,j-1),RED,eye))
        g.geo(head,p)
        jaw=g.node('Mouthparts',(0,-.030,.153),head)
        g.geo(jaw,[loft([(s*.037,0,0),(s*.050,-.028,.047),(s*.018,-.045,.063)],[(.027,.024),(.022,.018),(.003,.003)],t,j,DARK,tip) for s in [-1,1]])
        abdomen=g.node('Dorsal_segmented_abdomen',(0,.018,-.122),body,'shell')
        p=[loft([(0,0,.101),(0,.005,.021),(0,.002,-.117),(0,.004,-.263),(0,.030,-.336)],
             [(.111,.071),(.181,.096),(.175,.090),(.103,.071),(.058,.042)],n,k,GOLD,car,.08)]
        for a,z in enumerate([-.045,-.112,-.177,-.238,-.295] if not far else [-.071,-.189]):
            p.append(shell((0,.062,z),(.165-.019*a),.050-a*.002,.066,max(3,t-1),max(1,j-1),SAND if a%2==0 else GOLD,car,a+7))
        g.geo(abdomen,p)
        vectors=[(0,.115,-.135),(0,.164,-.094),(0,.169,-.011),(0,.132,.076),(0,.042,.130),(0,-.046,.110)]
        prev=abdomen
        for i,v in enumerate(vectors):
            pivot=(0,.028,-.330) if i==0 else vectors[i-1]
            nd=g.node(('Tail_Segment_'+str(i+1)) if i<5 else 'Telson',pivot,prev,'tail' if i==0 else None)
            a=.067-i*.0045;b=a*.83
            q=[joint_mesh(v,a,b,max(3,t),max(1,j),SAND if i%2==0 else GOLD,car,(0,0,-.007),.132)]
            if near:
                q.append(shell(mul(v,.35),a*.94,a*.66,.063,max(3,t-3),max(1,j-2),GOLD,car,11+i))
            g.geo(nd,q)
            prev=nd;tails.append(nd)
        sting=g.node('Venom_Barb',vectors[-1],prev)
        g.geo(sting,[loft([(0,.004,-.034),(0,-.005,.012),(0,-.059,.071),(0,-.130,.065),(0,-.166,.016)],
              [(.042,.044),(.039,.046),(.028,.032),(.017,.012),(.002,.002)],max(4,t),max(3,j),RED,tip,.06)])
        tails.append(sting)
        for s,L in [(-1,'L'),(1,'R')]:
            a=g.node(L+'_Pincer_Shoulder',(s*.118,-.024,.163),body)
            pick=(s*.135,-.041,.205)
            b=g.node(L+'_Pincer_Elbow',pick,a)
            hand=(s*.138,-.054,.185)
            p=g.node(L+'_Chela_Palm',hand,b)
            fixed=g.node(L+'_Fixed_Finger',(s*.067,.013,.108),p)
            mobile=g.node(L+'_Mobile_Finger',(-s*.062,-.006,.096),p)
            claws.append((s,a,b,p,fixed,mobile))
            g.geo(a,[joint_mesh(pick,.050,.044,t,j,GOLD,car)])
            g.geo(b,[joint_mesh(hand,.057,.053,t,j,SAND,car)])
            g.geo(p,[shell((s*.008,.005,.055),.102,.068,.136,n,max(2,k-1),GOLD,car,10+s)])
            for nd,flip in [(fixed,1),(mobile,-1)]:
                d=s*flip
                # Different lengths and sweeps form a clearly open pincer silhouette.
                Lg=1 if flip>0 else .83
                g.geo(nd,[loft([(0,0,-.037),(d*.042,.003,.056),(d*.023,-.012,.136*Lg),(-d*.054,-.028,.183*Lg)],
                  [(.055,.045),(.040,.031),(.025,.021),(.001,.002)],max(3,t),max(2,j),CHEST if flip<0 else SAND,car,.128)])
        hips=[(.106,.259,.210,.354,.325,.338,.564,.016,.468),
              (.150,.260,.111,.385,.330,.157,.659,.016,.215),
              (.140,.263,-.018,.386,.339,-.081,.651,.016,-.181),
              (.121,.266,-.132,.323,.330,-.267,.528,.016,-.440)]
    else:
        g.geo(body,[loft([(0,-.019,-.360),(0,.002,-.205),(0,.045,-.020),(0,.054,.180),(0,.024,.351),(0,.018,.423)],
             [(.073,.060),(.173,.125),(.230,.168),(.229,.168),(.149,.127),(.107,.099)],n,k,CHEST,hide,.102)])
        abdomen=g.node('Armoured_Spine',(0,.030,.026),body,'shell')
        p=[loft([(0,.033,-.299),(0,.078,-.152),(0,.085,.048),(0,.080,.212),(0,.048,.340)],
              [(.113,.043),(.177,.111),(.217,.144),(.199,.123),(.103,.057)],n,k,GOLD,car,.083)]
        for a,z in enumerate([.223,.147,.072,-.007,-.094,-.178,-.255] if near else [.198,.071,-.062,-.200] if not far else [.144,-.077]):
            f=(z+.26)/.50
            p.append(scute((0,.162-.066*(1-f)**1.7,z),.116+.059*f,.048 if a%2==0 else .039,.115,max(3,t-1),max(1,j-1),SAND if a%2==0 else CHEST,car,12+a))
            if near:
                for s in [-1,1]:
                    p.append(scute((s*(.126+.034*f),.127-.047*(1-f),z-.028),.084,.036,.117,max(3,t-3),max(1,j-2),GOLD if a%2==0 else CHEST,car,s+a+8))
        g.geo(abdomen,p)
        neck=g.node('Low_Neck',(0,.033,.348),body)
        g.geo(neck,[loft([(0,.008,-.145),(0,.021,-.015),(0,.008,.098),(0,-.009,.193)],[(.156,.104),(.156,.108),(.135,.088),(.121,.072)],max(4,t),j,CHEST,hide,.061)])
        head=g.node('Wedge_Snout',(0,.007,.123),neck,'head')
        p=[loft([(0,.015,-.110),(0,.032,-.003),(0,.000,.104),(0,-.034,.235),(0,-.045,.296)],
              [(.098,.076),(.152,.090),(.137,.059),(.092,.029),(.028,.012)],n,k,GOLD,car,.073),
           shell((0,.078,-.035),.133,.040,.130,max(3,t-1),max(1,j-1),SAND,car,3)]
        for s in [-1,1]:
            p.append(plate((s*.126,.047,.056),(.021,.017,.023),max(3,t-2),max(1,j-1),RED,eye))
            if not far:
                p.append(shell((s*.115,.058,.040),.041,.029,.075,max(3,t-3),max(1,j-2),GOLD,car,s+5))
        g.geo(head,p)
        jaw=g.node('Lower_Jaw',(0,-.033,-.013),head)
        p=[loft([(0,-.003,-.057),(0,-.028,.027),(0,-.043,.148),(0,-.047,.257),(0,-.045,.288)],
            [(.102,.048),(.126,.040),(.113,.030),(.067,.012),(.023,.012)],max(4,t),j,CHEST,hide,.10)]
        if near:
            for s in [-1,1]:
                for i in range(4):
                    x=s*(.107-i*.011);z=.092+i*.041
                    p.append(loft([(x,-.018,z),(x*.97,.005,z+.007),(x*.93,.019,z+.002)],
                        [(.009,.008),(.006,.005),(.001,.001)],max(3,t-4),max(1,j-3),BONE,tip))
        g.geo(jaw,p)
        vectors=[(0,-.043,-.228),(0,-.061,-.202),(0,-.042,-.187),(0,-.019,-.170),(0,.001,-.146),(0,.016,-.127),(0,.023,-.084)]
        rad=[.123,.108,.085,.065,.044,.026,.014,.002]
        prev=body
        for i,v in enumerate(vectors):
            nd=g.node('Tail_'+str(i+1),(0,.005,-.290) if i==0 else vectors[i-1],prev,'tail' if i==0 else None)
            a,b=rad[i:i+2]
            q=[loft([mul(v,-.15),mul(v,.30),mul(v,.68),mul(v,1.08)],[(a,a*.8),(a*.93,a*.75),(b*.55+a*.45,b*.63+a*.33),(b,b*.8)],max(3,t),max(1,j),CHEST,hide,.078)]
            if (not far and i<5) or i==0:
                q.append(shell(add(mul(v,.4),(0,a*.64,0)),a*.94,a*.42,abs(v[2])*.49,max(3,t-2),max(1,j-1),GOLD if i%2 else SAND,car,4+i))
            g.geo(nd,q)
            prev=nd;tails.append(nd)
        hips=[(.146,.277,.229,.338,.159,.205,.368,.054,.340),
              (.153,.267,-.196,.343,.177,-.305,.361,.054,-.165)]
    for s,L in [(-1,'L'),(1,'R')]:
        for i,(hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate(hips):
            h=(s*hx,hy,hz);kn=(s*kx,ky,kz);f=(s*fx,fy,fz)
            A=sub(kn,h);B=sub(f,kn);label=L+str(i+1)
            femur=g.node(label+'_Femur',sub(h,origin),body,'left' if s<0 else 'right')
            knee=g.node(label+'_Tibia',A,femur);foot=g.node(label+'_Foot',B,knee)
            legs.append((s,i,h,f,A,B,femur,knee,foot))
            if scorpion:
                g.geo(femur,[joint_mesh(A,.034,.025,t,j,GOLD,car)])
                g.geo(knee,[joint_mesh(B,.026,.009,t,j,CHEST,car,(s*.015,.008,.002))])
                g.geo(foot,[loft([(0,.005,-.029),(s*.019,-.006,.018),(s*.036,-.015,.049)],[(.014,.011),(.012,.008),(.001,.001)],max(3,t-2),max(1,j-1),SHADOW,tip)])
            else:
                a=[joint_mesh(A,.091 if i==0 else .107,.064,t+int(near),j,CHEST,hide,(s*.012,.006,0),.15)]
                b=[joint_mesh(B,.062,.041,t,j,GOLD,hide,(s*.017,.004,0),.137)]
                if not far:
                    a.append(shell(mul(A,.38),.066,.055,.094,max(3,t-2),max(1,j-1),GOLD,car,i+8))
                g.geo(femur,a);g.geo(knee,b)
                p=[loft([(0,.006,-.025),(0,-.015,.026),(s*.010,-.032,.101),(s*.015,-.033,.137)],[(.043,.044),(.059,.035),(.078,.022),(.041,.014)],max(4,t),max(2,j),GOLD,hide)]
                for d in ([0] if far else [-1,0,1] if not hi else [-1.5,-.5,.5,1.5]):
                    x=d*.044
                    p.append(loft([(x,-.025,.100),(x*1.08,-.030,.156),(x*1.28,-.051,.200-.021*abs(d))],
                        [(.024,.018),(.019,.012),(.002,.001)],max(3,t-3),max(1,j-2),BONE,tip))
                g.geo(foot,p)

    clips=[('Idle',2.48),('Walk',1.24),('Run',.76),('Attack',1.03),('Hit',.22),('Death',1.10)]
    if scorpion:clips.append(('Poison',1.06))
    for name,duration in clips:
        steps=max(16,round(duration*48)); times=[i*duration/steps for i in range(steps+1)]; tracks={}
        for f in range(steps+1):
            u=f/steps; w=TAU*u; walk=name in ('Walk','Run'); fast=name=='Run'; poison=name=='Poison'; attack=name in ('Poison','Attack')
            wind=soften(u/.38)*(1-soften((u-.40)/.19)) if attack else 0
            strike=soften((u-.43)/.16)*(1-soften((u-.60)/.37)) if attack else 0
            hurt=math.sin(math.pi*u)*(1-u) if name=='Hit' else 0
            die=soften(u/.83) if name=='Death' else 0
            y=(.017 if fast else .007 if walk else .005)*math.cos(w*(2 if walk else 1))*(1-die)
            y+=.026*wind-.016*strike-.073*hurt-(.198 if scorpion else .172)*die
            yaw=(.071 if walk else .033)*math.sin(w)*(1-die)+.09*hurt+.15*die
            roll=(.048 if fast else .026)*math.sin(w)*(1-die)+.13*hurt+(.39 if scorpion else .24)*die
            pitch=-.094*wind+.121*strike+.15*hurt+.155*die
            def put(i,c,v):tracks.setdefault((i,c),[]).append(v)
            def q(a=0,b=0,c=0):return qmul(qmul(axisq((0,0,1),c),axisq((0,1,0),b)),axisq((1,0,0),a))
            def rot(i,a=0,b=0,c=0):put(i,'rotation',q(a,b,c))
            base=q(pitch,yaw,roll)
            put(body,'translation',add(origin,(0,y,0)));put(body,'rotation',base)
            rot(abdomen,.04*math.sin(w+.44)*(1-die)+.10*wind-.07*strike,-.57*yaw,-.38*roll)
            if neck is not None:rot(neck,-.19*wind+.28*strike+.14*hurt-.11*die,-.55*yaw,-.32*roll)
            rot(head,-.07*wind+.10*strike+.14*die,-.35*yaw,.08*hurt)
            rot(jaw,(.06 if scorpion else .065)*math.sin(w)*(1-die)+(.22 if scorpion else .58)*wind+.14*strike+.17*die)
            for i,nd in enumerate(tails):
                wave=.037*math.sin(w-i*.5)*(1-die)
                az=(.095 if walk else .055)*math.cos(w-i*.62)*(1-die)
                if scorpion:
                    # Each plate contributes to the arch, extending on wind-up and releasing
                    # into a forward sting on the existing toxic projectile impact frame.
                    curl=[.40,.28,.04,-.16,-.29,-.28,-.25][i]
                    release=[-.41,-.25,.11,.35,.42,.39,.22][i]
                    bend=(curl*wind+release*strike) if poison else .11*wind-.08*strike
                    rot(nd,wave+bend+.34*die,az-.065*die+.06*hurt,.30*die if i<2 else .08*die)
                else:
                    rot(nd,wave-.05*wind+.07*strike+.037*die,az+.13*strike+.13*die,.06*die)
            for s,a,b,p,d,m in claws:
                grab=0 if poison else strike
                apart=.041*math.sin(w+s*.5)*(1-die)
                rot(a,.11*wind-.14*grab,s*(.21*wind-.26*grab-.17*die+apart),s*.17*die)
                rot(b,-.13*wind+.18*grab,s*(.15*wind-.08*grab)+apart)
                rot(p,.08*wind-.12*grab,s*(-.12*wind+.16*grab),s*.21*die)
                rot(d,-.025*grab,s*(.077+.20*wind-.18*grab-.18*die))
                rot(m,.048*grab,-s*(.082+.48*wind-.54*grab-.18*die))
            for s,i,h,f0,A,B,a,b,c in legs:
                # Scorpion alternates tetrapods; drake walks in a four-beat lateral
                # sequence and runs with paired diagonals. Feet plant during stance.
                offset=(.5 if (i%2==0)==(s>0) else 0) if scorpion or fast else ((0 if s<0 else .50)+(.75 if i==1 else 0))
                p=(u+offset)%1; ground=.60 if fast else .70 if not scorpion else .64
                zf=p/ground if p<ground else 1-soften((p-ground)/(1-ground))
                arc=0 if p<=ground else math.sin(math.pi*(p-ground)/(1-ground))**1.3
                step=(.233 if fast else .128) if walk else 0
                lift=(.094 if fast else .047)*arc if walk else 0
                push=(.104 if not scorpion else .046)*strike if i==0 and not poison else 0
                z=f0[2]+step*(.5-zf)+push+(.067 if i%2==0 else -.071)*die
                dst=(f0[0]*(1+(.24 if scorpion else .32)*die),f0[1]+lift+.41*push,z)
                local=add(origin,rotate(sub(sub(dst,(0,y,0)),origin),inv(base)))
                r1,r2,r3=leg_angles(h,local,A,B)
                put(a,'rotation',r1);put(b,'rotation',r2);put(c,'rotation',qmul(r3,axisq((1,0,0),lift*2.7+.12*die)))
        g.anim(name,times,[(n,ch,vals) for (n,ch),vals in tracks.items()])
    g.write(path)
    print(json.dumps(dict(stem=path.stem,triangles=g.tris,joints=len(g.data['nodes']),tracks=len(g.data['animations'][0]['channels']))))

if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
    for name,scorpion in [('dune_scorpion',True),('sand_drake',False)]:
        tex=dune_texture(scorpion)
        for tier in ('highpoly','4000','1500','400'):
            author(dest/(name+'_'+tier+'.glb'),tier,scorpion,tex)
