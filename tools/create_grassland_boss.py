#!/usr/bin/env python3
"""Author a six-legged RH/+Z siege beetle with PBR and seven articulated motion clips.

Rest units are metres; the body/foot/horn landmarks are matched to the region-0 boss
and retained at every tier. No Blender, internet, or third-party Python dependencies.
"""
import json, math, pathlib, random, struct, sys, zlib

TAU=math.tau
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def mul(a,k): return tuple(x*k for x in a)
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a,a))
def unit(a): return mul(a,1/max(norm(a),1e-9))
def mix(a,b,t): return add(mul(a,1-t),mul(b,t))
Q0=(0.,0.,0.,1.)
def axisq(axis,r): return (*mul(unit(axis),math.sin(r/2)), math.cos(r/2))
def qmul(a,b):
    av,bv=a[:3],b[:3]
    return (*add(add(mul(bv,a[3]),mul(av,b[3])),cross(av,bv)),a[3]*b[3]-dot(av,bv))
def inv(q): return (-q[0],-q[1],-q[2],q[3])
def rotate(a,q): return qmul(qmul(q,(*a,0)),inv(q))[:3]
def align(a,b):
    a,b=unit(a),unit(b); d=dot(a,b)
    return unit((*cross(a,b),1+d)) if d>-.9999 else axisq(cross(a,(0,1,0)),math.pi)
def lk(a,b,t): return a+(b-a)*t
def soften(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def png(size,pixel):
    def ch(k,b): return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
    rows=bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size): rows.extend(pixel(x,y))
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',size,size,8,2,0,0,0))+ch(b'IDAT',zlib.compress(rows,6))+ch(b'IEND',b'')

def texset():
    r=random.Random(20261209); n=256; grid=[[r.random() for _ in range(n)] for _ in range(n)]
    def samp(x,y):
        a=grid[y%n][x%n]
        grain=math.sin(x*.84+y*.24)*math.sin(y*.55+x*.15)*.064
        scrape=max(0,1-abs(math.sin((x+2.8*y)*.14+math.sin(x*.1)*.65))*18)*.22
        pores=-(max(0,a-.88)*.65)
        return .52 + grain + scrape + pores + (a-.5)*.05
    f=[[samp(x,y) for x in range(n)] for y in range(n)]
    def channel(v): return max(0,min(255,int(v)))
    def base(x,y):
        u=f[y][x]; t=206+u*44+7*math.sin(x*.11)*math.cos(y*.12)
        return (channel(t+1),channel(t),channel(t-4))
    def bump(x,y):
        q=unit(((f[y][(x-1)%n]-f[y][(x+1)%n])*.72,(f[(y-1)%n][x]-f[(y+1)%n][x])*.72,1))
        return tuple(channel(127.5+c*127.5) for c in q)
    def rough(x,y):
        h=f[y][x]; return (255,channel(200+(0.6-h)*128),channel(174+(h-.51)*180))
    return [png(n,cb) for cb in (base,bump,rough)]

class Glb:
    def __init__(self,textures):
        self.buf=bytearray(); self.tris=0
        self.data=dict(asset=dict(version='2.0',generator='COLOSSUS HUNTER grassland creature workshop'),scene=0,scenes=[dict(nodes=[0])],
                       nodes=[],meshes=[],materials=[],textures=[dict(source=i) for i in range(3)],images=[],accessors=[],bufferViews=[],animations=[])
        for p in textures:self.data['images'].append(dict(bufferView=self.view(p),mimeType='image/png'))
    def view(self,b,target=None):
        self.buf.extend(b'\0'*(-len(self.buf)%4))
        q=dict(buffer=0,byteOffset=len(self.buf),byteLength=len(b))
        if target:q['target']=target
        self.buf.extend(b); self.data['bufferViews'].append(q);return len(self.data['bufferViews'])-1
    def acc(self,values,shape, target=None, indices=False,bounds=False):
        dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[shape]; a=list(values)
        flat=a if dim==1 else [x for v in a for x in v]
        code='I' if indices and max(a,default=0)>65535 else 'H' if indices else 'f'
        idx=self.view(struct.pack('<'+str(len(flat))+code,*flat),target)
        q=dict(bufferView=idx,componentType={'I':5125,'H':5123,'f':5126}[code],count=len(a),type=shape)
        if bounds:q.update(min=[min(flat[j::dim]) for j in range(dim)],max=[max(flat[j::dim]) for j in range(dim)])
        self.data['accessors'].append(q);return len(self.data['accessors'])-1
    def node(self,name,t=(0,0,0),parent=None,tag=None):
        q=dict(name=name,translation=list(t))
        if tag:q['extras']=dict(part=tag)
        i=len(self.data['nodes']);self.data['nodes'].append(q)
        if parent is not None:self.data['nodes'][parent].setdefault('children',[]).append(i)
        return i
    def material(self,name,metal,rough,glow=None):
        q=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],baseColorTexture=dict(index=0),metallicFactor=metal,roughnessFactor=rough,metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1,scale=.56))
        if glow:q['emissiveFactor']=list(glow)
        self.data['materials'].append(q);return len(self.data['materials'])-1
    def geo(self,node,pieces):
        by={}
        for pos,uv,inds,col,material in pieces:
            p,u,tr,c=by.setdefault(material,([],[],[],[]))
            j=len(p);p.extend(pos);u.extend(uv);tr.extend([j+i for i in inds]);c.extend(col)
        prim=[]
        for m,(p,u,tr,c) in by.items():
            face=[[0.,0.,0.] for x in p]
            for k in range(0,len(tr),3):
                a,b,d=tr[k:k+3];n=cross(sub(p[b],p[a]),sub(p[d],p[a]))
                for j in (a,b,d):
                    for axis in range(3):face[j][axis]+=n[axis]
            normals=[unit(x) if norm(x)>1e-9 else (0,1,0) for x in face]
            prim.append(dict(attributes=dict(POSITION=self.acc(p,'VEC3',34962,bounds=True),NORMAL=self.acc(normals,'VEC3',34962),TEXCOORD_0=self.acc(u,'VEC2',34962),COLOR_0=self.acc(c,'VEC3',34962)),indices=self.acc(tr,'SCALAR',34963,indices=True),material=m))
            self.tris+=len(tr)//3
        if prim:
            self.data['nodes'][node]['mesh']=len(self.data['meshes'])
            self.data['meshes'].append(dict(name=self.data['nodes'][node]['name'],primitives=prim))
    def anim(self,name,times,tracks):
        idx=self.acc(times,'SCALAR',bounds=True); samplers=[];channels=[]
        for node,path,values in tracks:
            fixed=[];prev=Q0
            for v in values:
                if path=='rotation' and dot(prev,v)<0:v=mul(v,-1)
                fixed.append(v);prev=v
            channels.append(dict(sampler=len(samplers),target=dict(node=node,path=path)))
            samplers.append(dict(input=idx,output=self.acc(fixed,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        self.data['animations'].append(dict(name=name,channels=channels,samplers=samplers))
    def write(self,p):
        self.buf.extend(b'\0'*(-len(self.buf)%4))
        self.data['buffers']=[dict(byteLength=len(self.buf))]
        self.data['extras']=dict(triangles=self.tris,forward='+Z',units='m',origin='ground centre')
        j=json.dumps(self.data,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
        p.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(self.buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(self.buf),b'BIN\0')+self.buf)

def surface(n,k,op,col,mat,flip=False):
    points=[];uv=[];colors=[];inds=[]
    for y in range(k+1):
        for x in range(n+1):
            a=x/n;b=y/k
            q,sh=op(a,b);points.append(q);uv.append((a,b))
            grain=.95+.05*math.cos(a*27+b*49)
            colors.append(tuple(max(.004,min(1,c*sh*grain)) for c in col))
    for j in range(k):
        for i in range(n):
            a=j*(n+1)+i;b=a+n+1
            inds.extend((a,b,a+1,a+1,b,b+1) if flip else (a,a+1,b,a+1,b+1,b))
    return points,uv,inds,colors,mat

def plate(center,rad,n,k,col,mat,mode=0):
    def op(a,b):
        theta=a*TAU; ph=(b-.5)*math.pi
        h=math.sin(ph);r=max(0.0001,math.cos(ph));s=math.cos(theta);c=math.sin(theta)
        if mode:
            modulation=(1+(.052*math.cos(theta*6+ph*1.7)+.018*math.cos(theta*11))*r)
            power=.79 if mode==2 else .92
            f=lambda x:math.copysign(abs(x)**power,x)
            v=(r*f(s)*modulation,h+math.cos(theta*3)*max(0,h)*r*.045,r*f(c)*modulation)
        else:v=(r*s,h,r*c)
        sh=.74+.23*(h*.5+.5)+.16*max(0,math.cos(theta*3.1)*h)
        if mode:
            scuff=max(0,1-abs(math.sin((b+a*.18)*29+math.sin(theta*5)*.48))*9)
            sh-=.32*scuff
            sh+=.49*max(0,1-abs(math.sin((b+a*.18)*29+math.sin(theta*5)*.48+.28))*14)*max(0,h)
        return add(center,tuple(x*y for x,y in zip(v,rad))),sh
    return surface(n,k,op,col,mat,True)

def path_pos(p,i,t):
    a=p[max(0,i-1)];b=p[i];c=p[i+1];d=p[min(len(p)-1,i+2)]
    return tuple(.5*(2*y+(-x+z)*t+(2*x-5*y+4*z-w)*t*t+(-x+3*y-3*z+w)*t*t*t) for x,y,z,w in zip(a,b,c,d))

def loft(path,radii,n,k,col,mat,ridges=0):
    def along(a):
        t=max(0,min(.999999,a))*(len(path)-1);j=int(t);u=t-j
        return path_pos(path,j,u),mix(radii[j],radii[j+1],u)
    def op(a,b):
        v,sz=along(b);v1,_=along(b-.003);v2,_=along(b+.003);axis=unit(sub(v2,v1))
        z=unit(cross(axis,(0,1,0) if abs(axis[1])<.82 else (0,0,1)));w=cross(axis,z);th=TAU*a
        teeth=1+ridges*math.cos(th*5+2*math.sin(b*4))+.05*math.cos(th*8)
        yz=add(mul(z,sz[0]*math.cos(th)*teeth),mul(w,sz[1]*math.sin(th)*teeth))
        fade=.77+.28*max(0,math.cos(th-.6))+.1*math.cos(b*38)*ridges*3
        return add(v,yz),fade
    return surface(n,k,op,col,mat,True)

def build(output, tier, tex):
    # Each tier uses the same joints and exact animation samples.
    R={
       'highpoly':(46,37,32,25,True),
       '15000':(22,14,13,9,True),
       '5000':(13,8,9,6,False),
       '1000':(6,4,5,3,False)
    }[tier]
    n,k,t,j,detail=R
    distant=tier=="1000"
    g=Glb(tex)
    armor=g.material('Weathered chitin · olive black',.40,.67)
    edge=g.material('Burnished chitin edges',.48,.57)
    skin=g.material('Graphite joint membranes',.13,.92)
    eye=g.material('Amber compound facets',.22,.52,(.26,.075,.007))
    coal=(.031,.039,.031);green=(.055,.061,.038);ochre=(.146,.077,.035); dark=(.019,.023,.021); brass=(.30,.169,.066);amber=(.56,.21,.025)
    root=g.node('Colossus_Root')
    body0=(0,1.7,0);body=g.node('Thorax_Rig',body0,root)
    g.geo(body,[plate((0,-.12,-.25),(1.36,.67,1.85),n,k,dark,skin,2),
                plate((0,.13,.12),(1.39,.67,.86),n,k,green,armor,2),
                plate((0,-.31,.47),(.66,.37,.90),max(5,n-4),max(3,k-3),dark,skin,1)][:2 if distant else 3])
    shell=g.node('Carapace', (0,0,-.38),body,'shell')
    ss=[]
    for side in (-1,1):
        ss.append(plate((side*.59,.15,-.59),(.82,.76,1.68),n,k,coal,armor,2))
        # Raised edge from forward shoulder all the way to the tapered rear.
        ss.append(loft([(side*x,y,z) for x,y,z in ((.83,.31,.81),(1.27,.09,.28),(1.40,.02,-.51),(1.16,.01,-1.39),(.72,.08,-1.90),(.10,.19,-2.13))],
                       [(.012,.012),(.088,.052),(.076,.045),(.068,.045),(.061,.041),(.009,.009)],max(4,t-5),j,ochre,edge,.11))
        for i in range(3 if detail else 0 if distant else 1):
            y=.56-.07*i; z=.28-.51*i;x=.66+.13*i
            ss.append(loft([(side*.13,y+.20,z-.12),(side*.55,y+.30,z-.22),(side*x,y+.24,z-.38),(side*(x+.35),y+.04,z-.55)],
                        [(.021,.013),(.064,.036),(.077,.037),(.009,.006)],max(5,t-6),max(3,j-3),green,armor,.08))
        if detail:
            for i in range(3):
                x=side*(1.25-.04*i);z=-.38-.46*i;y=-.04
                ss.append(plate((x,y,z),(.18,.23,.45),max(5,t-6),max(4,j-3),coal,armor,2))
    g.geo(shell,ss)
    core=g.node('Exposed_Core',(0,.48,-.56),body,'core')
    g.geo(core,[plate((0,0,0),(.45,.32,.64),max(6,t-3),max(4,j-2),(.36,.10,.021),eye,2),
                loft([(-.37,0,-.30),(-.29,.19,-.31),(0,.33,-.36),(.29,.19,-.31),(.37,0,-.30)],
                     [(.018,.014),(.039,.032),(.055,.03),(.039,.032),(.018,.014)],max(5,t-7),max(3,j-2),dark,skin)])
    head=g.node('Head_Rig',(0,-.08,1.27),body)
    hs=[plate((0,.07,.14),(.78,.50,.74),n,k,green,armor,2),
        plate((0,-.26,.43),(.6,.31,.55),max(7,n-6),max(5,k-4),dark,skin,1)]
    for side in (-1,1):
        hs.append(plate((side*.61,.11,.48),(.19,.21,.22),max(4,t-3),max(3,j-3),amber,eye,2))
        hs.append(loft([(side*.34,.37,.44),(side*.62,.34,.53),(side*.82,.17,.56)],
                       [(.015,.011),(.094,.056),(.019,.012)],max(5,t-8),max(3,j-3),brass,edge))
    g.geo(head,[hs[0],hs[2],hs[4]] if distant else hs)
    # Wide, swept horn guard, distinct from the long forked primary horn.
    collar=g.node('Horn_Guard',(0,.33,-.36),head)
    guard=loft([(0,-.14,-.42),(0,.03,-.16),(0,.22,.08),(0,.54,.42),(0,.77,.90)],
               [(.48,.22),(.81,.25),(.94,.19),(.68,.12),(.19,.009)],max(5,t),max(3,j),coal,armor,.18)
    g.geo(collar,[guard])
    horn=g.node('Great_Horn',(0,.18,.47),head,'head')
    g.geo(horn,[loft([(0,-.07,-.35),(0,.04,.02),(0,.20,.46),(0,.31,.88),(0,.49,1.23),(.022,.71,1.59)],
                    [(.45,.32),(.38,.26),(.27,.19),(.21,.15),(.155,.108),(.004,.005)],t,j,ochre,edge,.16),
               loft([(.01,.30,.92),(.02,.54,1.10),(.04,.70,1.28),(.09,.71,1.44)],
                    [(.19,.12),(.114,.096),(.075,.055),(.003,.003)],max(6,t-4),max(4,j-2),brass,edge,.11),
               plate((0,.02,-.13),(.53,.34,.46),max(5,t-2),max(3,j-2),coal,armor,2)][:2 if distant else 3])
    jaws=[]
    for side in (-1,1):
        q=g.node(('L' if side<0 else 'R')+'_Mandible',(side*.42,-.20,.56),head);jaws.append((side,q))
        g.geo(q,[loft([(0,0,-.10),(side*.25,-.13,.21),(side*.17,-.19,.56),(side*-.04,-.16,.60)],
                       [(.20,.14),(.21,.16),(.13,.085),(.004,.004)],max(6,t-3),max(4,j-2),ochre,edge,.17)])
    legs=[]
    for side,label in ((-1,'L'),(1,'R')):
        for i,(tag,hp,kp,fp) in enumerate((
             ('Front',(.76,1.48,1.04),(1.59,1.24,1.59),(2.19,.20,1.97)),
             ('Mid',(.88,1.43,.17),(1.89,1.16,.26),(2.46,.20,.52)),
             ('Rear',(.89,1.40,-.61),(1.63,1.02,-1.23),(2.14,.20,-1.74)))):
            hp,kp,fp=[(side*x,y,z) for x,y,z in (hp,kp,fp)]
            upper,lower=sub(kp,hp),sub(fp,kp)
            h=g.node(f'{label}_{tag}_Femur',sub(hp,body0),body, 'left' if side<0 else 'right')
            l=g.node(f'{label}_{tag}_Tibia',upper,h)
            f=g.node(f'{label}_{tag}_Tarsus',lower,l)
            legs.append((side,i,hp,fp,upper,lower,h,l,f))
            g.geo(h,[loft([mul(upper,s) for s in (0,.22,.62,.93,1)],
                          [(.19,.18),(.29,.24),(.27,.25),(.18,.14),(.13,.13)],t,j,green,armor,.15),
                     plate(mul(upper,.12),(.25,.24,.28),max(6,t-4),max(4,j-3),dark,skin,1)][:1 if distant else 2])
            low=[loft([mul(lower,s) for s in (0,.16,.48,.81,1)],
                      [(.19,.18),(.235,.21),(.155,.155),(.122,.10),(.085,.075)],t,j,coal,armor,.18)]
            for q in ((.24,.54,.75) if detail else () if distant else (.50,)):
                origin=mul(lower,q)
                low.append(loft([origin,add(origin,(side*.16,.02,.06)),add(origin,(side*.31,.045,.08))],
                             [(.091,.080),(.066,.058),(.002,.003)],max(4,t-8),max(3,j-4),ochre,edge,.11))
            g.geo(l,low)
            g.geo(f,[loft([(0,.02,-.15),(0,-.04,.045),(side*.047,-.14,.24),(side*.033,-.16,.38)],
                          [(.12,.096),(.16,.12),(.076,.05),(.005,.006)],max(4,t-4),max(3,j-2),ochre,edge,.13),
                     loft([(.035*side,-.035,.04),(.145*side,-.12,.17),(.143*side,-.165,.25)],
                          [(.093,.075),(.055,.045),(.004,.004)],max(4,t-8),max(3,j-4),dark,skin)][:1 if distant else 2])
    def solve(hip,target,u,l):
        v=sub(target,hip);axis=unit(v)
        L1,L2=norm(u),norm(l);d=max(abs(L1-L2)+.001,min(norm(v),L1+L2-.001))
        toward=unit(sub(u,mul(axis,dot(u,axis)))); along=(L1*L1-L2*L2+d*d)/(2*d)
        up=add(mul(toward,math.sqrt(max(0,L1*L1-along*along))),mul(axis,along)); down=sub(mul(axis,d),up)
        a,b=align(u,up),align(l,down)
        return a,qmul(inv(a),b),inv(b)
    def motion(name,u):
        rise=headpitch=headyaw=jawswell=0; weight=1;stride=lift=0
        theta=u*TAU
        if name=='Idle':rise=.018*math.sin(theta);headpitch=.018*math.sin(theta+.45);headyaw=.034*math.sin(theta)
        if name in ('Walk','Run'):
            fast=name=='Run';stride=.56 if fast else .31;lift=.31 if fast else .18
            rise=(.058 if fast else .033)*math.sin(2*theta);headpitch=.06*math.cos(theta);headyaw=.046*math.sin(theta)
        if name in ('Attack','Roar'):
            up=soften(u/(.51 if name=='Attack' else .24));fall=soften((u-.59)/.27)
            w=up*(1-fall); slam=soften((u-.53)/.10)*(1-soften((u-.63)/.25))
            rise=.145*w-.07*slam; headpitch=-.42*w+.19*slam
            headyaw=.035*math.sin(21*u)*w; jawswell=.36*w
        if name=='Hit':
            w=math.sin(math.pi*u)*(1-u);rise=-.11*w;headpitch=.28*w;headyaw=.21*w
        if name=='Death':
            w=soften(u/.76);rise=-.87*w;headpitch=.31*w;headyaw=.19*w;jawswell=.28*w;weight=1+.11*w
        return rise,headpitch,headyaw,jawswell,stride,lift,weight
    for name,T in [('Idle',2.1),('Walk',1.0),('Run',.62),('Attack',1.25),('Hit',.24),('Death',1.55),('Roar',1.35)]:
        count=max(10,round(T*30));times=[T*k/count for k in range(count+1)];tracks={}
        for k in range(count+1):
            u=k/count;phase=u*TAU;rise,pitch,yaw,openjaw,stride,lift,width=motion(name,u)
            def put(i,p,v): tracks.setdefault((i,p),[]).append(v)
            put(body,'translation',add(body0,(0,rise,0)));put(head,'rotation',qmul(axisq((0,1,0),yaw),axisq((1,0,0),pitch)))
            put(horn,'rotation',axisq((1,0,0),pitch*.08));put(collar,'rotation',axisq((1,0,0),-pitch*.17))
            put(shell,'rotation',axisq((1,0,0),-rise*.09))
            for side,node in jaws:put(node,'rotation',axisq((0,1,0),side*(.035*math.sin(phase)+openjaw)))
            for side,i,hip,foot,up,down,H,L,F in legs:
                cycle=(u+(.5 if (side<0)==(i%2==0) else 0))%1
                step=cycle/.60 if cycle<.60 else 1-(cycle-.60)/.40
                airborne=0 if cycle<.60 else math.sin(math.pi*(cycle-.60)/.40)
                target=(foot[0]*width,foot[1]+lift*airborne,foot[2]+(stride*(.5-step)))
                a,b,c=solve(hip,sub(target,(0,rise,0)),up,down)
                put(H,'rotation',a);put(L,'rotation',b);put(F,'rotation',c)
        g.anim(name,times,[(i,p,a) for (i,p),a in tracks.items()])
    g.write(output)
    print(json.dumps(dict(file=output.name,triangles=g.tris,joints=len(g.data['nodes']),skin='rigid joint hierarchy',clips=[a['name'] for a in g.data['animations']],bytes=output.stat().st_size)))

if __name__=='__main__':
    out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    tex=texset()
    for tier in ('highpoly','15000','5000','1000'):
        build(out/('great_horn_beetle_'+tier+'.glb'),tier,tex)
