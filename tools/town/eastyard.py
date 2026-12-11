"""Dedicated East Cargo Sorting Shed (GPT Image reference). Metres; +Z front.
Model roof, gantry, loading bays and props at three fidelity levels.
"""
import bpy,bmesh,sys,math,random,json
from array import array
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector

dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
dest.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
palette={
 'mortar':('#766b69',.98,0,'stone'),'mauve':('#91827e',.94,0,'stone'),
 'slate':('#807b77',.96,0,'stone'),'chalk':('#aa9b8e',.94,0,'stone'),
 'beam':('#8d6341',.9,0,'wood'),'grain':('#ad7f53',.9,0,'wood'),
 'dark':('#634932',.97,0,'wood'),'plank':('#957453',.94,0,'wood'),
 'roof':('#6d7980',.78,.36,'roof'),'blue':('#586772',.8,.38,'roof'),
 'tin':('#848b8e',.78,.38,'roof'),'rust':('#926c52',.83,.32,'metal'),
 'iron':('#4b4d49',.86,.48,'metal'),'brass':('#a88959',.76,.37,'metal'),
 'door':('#536575',.96,0,'wood'),'doorL':('#6c7981',.96,0,'wood'),
 'canvas':('#ad8651',.96,0,'canvas'),'canvasD':('#876b43',.96,0,'canvas'),
 'rope':('#c3aa76',.98,0,'canvas'),'pack':('#ad9c7a',.98,0,'canvas'),
 'label':('#d5a34c',.96,0,'plain'),'cream':('#d7ba77',.96,0,'plain'),
 'glass':('#54514a',.58,.18,'plain'),'lum':('#e8bd7d',.85,0,'glow')
}
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def material(k):
    h,r,m,kind=palette[k];raw=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    mat=bpy.data.materials.new(k);mat.use_nodes=True;mat.use_backface_culling=False
    bs=mat.node_tree.nodes.get('Principled BSDF');mat.diffuse_color=(*map(lin,raw),1)
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['Metallic'].default_value=m;bs.inputs['Roughness'].default_value=r
    if kind=='glow':
        bs.inputs['Emission Color'].default_value=mat.diffuse_color
        bs.inputs['Emission Strength'].default_value=1.55
        return mat
    if kind=='plain':return mat
    S=128; rng=random.Random('Pioneer East Cargo Sorting Shed '+k);px=array('f')
    im=bpy.data.images.new(k+' | local baked color',width=S,height=S,alpha=False)
    for v in range(S):
      for u in range(S):
        a,b=u/S,v/S
        n=.041*sin((a*3+b+sin(b*2*pi)*.23)*2*pi)*cos(b*6*pi)+.045*cos((b*4-a*3)*2*pi)+rng.uniform(-.04,.04)
        if kind in ('stone','brick','limeBrick'):
            rows=5 if kind=='stone' else 10; cols=4 if kind=='stone' else 5
            row=int(b*rows); t=a*cols+(row%2)*.5
            col=int(t); xi=t%1; yi=(b*rows)%1
            q=sin(32.1*col+11.8*row)
            grain=.017*sin((u+v)*1.39)+.024*sin((u-v)*.74)
            border=min(xi,1-xi,yi*.78,(1-yi)*.78)
            n+=.165*q+grain-.24*(border<(.038+grain))
        if kind=='clap':
            f=(b*10)%1; idx=int(b*10)
            grain=.042*sin(31*a+f*32+sin(11*a+idx))+.017*cos(64*a+f*71)
            n+=grain+.055*sin(8.72*idx)-.23*max(0,(.13-f)/.13)+.078*max(0,(f-.79)/.21)
            n-=.065*((a*.84+idx*.618)%1<.015)
        if kind=='plaster':
            speck=sin(a*45*pi+sin(b*15)*2)*cos(b*62*pi)
            t=(4.1*a+2.62*b+.09*sin(a*18+b*9)+.04*sin(b*51))%1
            n+=.051*speck+.11*cos(5*a-6*b)*sin(b*7)-(.17 if t<.012 and sin(b*23+a*10)>.0 else 0)
        if kind=='clay':n+=.039*sin(b*66*pi)+.055*cos(b*18*pi)*sin(a*4*pi)
        if kind=='wood':
            board=int(a*10); f=(a*10)%1; v2=b*2*pi
            drift=.13*sin(v2+board*.782)+.028*sin(v2*3+board)
            kk=(f+drift)*2*pi
            n+=.085*sin(board*13.832)+.048*cos(kk*2)+.026*sin(kk*5+sin(v2))+.019*cos(kk*10+v2*.26)
            n-=.115*(f<.028)+.043*((f+.012*sin(v2))%1<.018)
        if kind=='canvas':
            n+=.043*sin(a*93*pi)*cos(b*83*pi)+.068*cos((a*2+b)*pi)
        if kind=='weave':
            r=abs((a*4+b*6)%1-.5)+abs((a*4-b*6)%1-.5)
            n+=.063*cos(a*104*pi)*cos(b*141*pi)-.35*(r>.64)+.17*(r<.15)
        if kind=='limeBrick':
            n+=.085*cos(a*7+b*5)*sin(b*14-a*16)-.18*max(0,(sin(48.2*a+7*b)*cos(42*b-6*a)-.55)*2.2)
        if kind=='basket':
            n+=.127*cos(b*76*pi)+.067*sin(a*70*pi+sin(b*72*pi)*1.4)
        if kind=='soil':
            n+=.15*sin(a*61*pi+b*60*pi)*cos(b*45*pi-a*51*pi)
        if kind=='roof':
            n+=.042*sin(a*72*pi)+.049*cos((a-2*b)*8*pi)+.047*sin(21*a+29*b)
            n-=.14*max(0,sin(17*a+17*b)*cos(9*a-14*b))
        if kind=='metal':
            n+=.086*cos(a*5*pi+b*23*pi)+.11*sin(a*19+b*27)*cos(b*34-a*53)
        if kind=='roof':
            n-=.28*max(0,sin(13*a+20*b)*sin(b*34+a*8)-.27)+.115*max(0,sin(44*a-b*51)*cos(61*b+a*27)-.51)

        px.extend((*[max(.02,min(.98,x*(1+n))) for x in raw],1))
    im.pixels.foreach_set(px);im.pack()
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=im;mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return mat
MAT={k:material(k) for k in palette}
verts=[]; faces=[]; mids=[]
def mesh(p, f, m):
    off=len(verts);verts.extend((x,-z,y) for x,y,z in p)
    faces.extend(tuple(off+i for i in ids) for ids in f);mids.extend([m]*len(f))
def cube(x,y,z,a,b,c,m,theta=0):
    pts=[]
    for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
        dx*=a*.5;dy*=b*.5
        pts.append((x+dx*cos(theta)-dy*sin(theta),y+dx*sin(theta)+dy*cos(theta),z+dz*c*.5))
    mesh(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],m)
def plate(profile,z0,z1,m):
    n=len(profile)
    p=[(x,y,z) for z in (z0,z1) for (x,y) in profile]
    mesh(p,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def cylinder(x,y,z,r,no,depth,m,axis='Y',inside=0):
    def point(a,b,ax):
        ca,sa=cos(a)*b,sin(a)*b
        if axis=='Y':return(x+ca,y+ax,z-sa)
        if axis=='X':return(x+ax,y+ca,z+sa)
        return(x+ca,y+sa,z+ax)
    pts=[point(2*pi*i/no,rad,side) for rad in ([r,inside] if inside else [r]) for side in (-depth/2,depth/2) for i in range(no)]
    ff=[(i,(i+1)%no,(i+1)%no+no,i+no) for i in range(no)]
    if inside:
        for i in range(no):
            j=(i+1)%no
            ff.extend([(i+2*no,i+3*no,j+3*no,j+2*no),(i,i+2*no,j+2*no,j),(i+no,j+no,j+3*no,i+3*no)])
    else:ff.extend([tuple(reversed(range(no))),tuple(range(no,no*2))])
    mesh(pts,ff,m)

def bar3(a,b,d,m):
    a,b=Vector(a),Vector(b);v=b-a
    p=v.cross(Vector((0,0,1)))
    if p.length<.0001:p=v.cross(Vector((0,1,0)))
    p.normalize();q=v.cross(p).normalized()
    corners=[tuple(c+(i*p+j*q)*d/2) for c in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    mesh(corners,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],m)
def surface(top,t,m):
    n=len(top);bottom=[(x,y-t,z) for x,y,z in top]
    mesh([*top,*bottom],[tuple(range(n)),tuple(range(n*2-1,n-1,-1))]+[
       (i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)

def side(profile,x0,x1,mat):
    n=len(profile)
    mesh([(x,y,z) for x in (x0,x1) for z,y in profile],
         [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)

def quad(a,b,c,d,k):
    mesh([a,b,c,d],[(0,1,2,3)],k)

def rail(a,b,k,thick=.046):
    bar3(a,b,thick,k)

def rope_curve(points,r,k,seg=6):
    rings=[]
    for i,p in enumerate(points):
        prev=Vector(points[max(0,i-1)]);nxt=Vector(points[min(i+1,len(points)-1)]);t=(nxt-prev).normalized()
        n=t.cross(Vector((0,0,1)))
        if n.length<.01:n=t.cross(Vector((0,1,0)))
        n.normalize();b=t.cross(n)
        rings += [tuple(Vector(p)+r*(cos(j*2*pi/seg)*n+sin(j*2*pi/seg)*b)) for j in range(seg)]
    faces=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(len(points)-1) for j in range(seg)]
    mesh(rings,faces,k)

def slabs(a,b,y_bottom,h,z,mode,seed,rotate=False):
    rng=random.Random(seed);u=a
    while u<b-.11:
        le=min(b-u,rng.uniform(.30,.69) if mode=='master' else rng.uniform(.49,.96))
        a0,a1=u+.016,u+le-.014;u+=le
        j=rng.uniform(-.018,.017);t=min(.09,le*.15);k=rng.choice(('chalk','mauve','mauve','slate'))
        pts=[(a0+t,y_bottom+j),(a1-t,y_bottom+j),(a1,y_bottom+j+t),(a1,y_bottom+h-t*.4),
             (a1-t*.8,y_bottom+h),(a0+t,y_bottom+h-.011),(a0,y_bottom+h-t),(a0,y_bottom+t)]
        bump=rng.uniform(.024,.068); amid=(a0+a1)/2
        def map2(u,y,o):return (o,y,u) if rotate else (u,y,o)
        mesh([map2(x,y,z+.002) for x,y in pts]+[map2(amid,y_bottom+h/2,z+bump)],
             [(i,(i+1)%8,8) for i in range(8)],k)

def metal_pane(x0,x1,z0,y0,z1,y1,mode,seed):
    n={'master':29,'lod0':21,'far':8}[mode] if x1-x0>10 else {'master':17,'lod0':10,'far':5}[mode];rng=random.Random(seed)
    surface([(x0,y0-.012,z0),(x1,y0-.012,z0),(x1,y1-.012,z1),(x0,y1-.012,z1)],.148,'blue')
    for j in range(n):
        a=x0+(x1-x0)*j/n;b=x0+(x1-x0)*(j+1)/n-.014
        t=rng.uniform(.16,.35)
        z=z0+t*(z1-z0);y=y0+t*(y1-y0)
        key=rng.choices(('roof','blue','tin','rust'),(54,33,10,3))[0]
        quad((a,y0,z0),(b,y0,z0),(b,y,z),(a,y,z),key)
        quad((a,y,z),(b,y,z),(b,y1,z1),(a,y1,z1),rng.choice(('roof','roof','blue','tin')))
        if mode!='far':rail((a+.006,y0+.019,z0),(a+.006,y1+.022,z1),'tin' if j%5==0 else 'blue',.041)
        if mode=='master':
            for t in (.15,.48,.80):
                cylinder(a+.055,y0+t*(y1-y0)+.025,z0+t*(z1-z0),.021,6,.023,'iron')
    for u in (x0,x1):rail((u,y0-.064,z0),(u,y1-.064,z1),'beam',.136)
    cube((x0+x1)/2,y0-.09,z0,x1-x0,.14,.14,'beam')

def cargo_icon(x,y,z,s,k='label',simple=False):
    # Paint parallel edges as flat bands. No separate signs or typography.
    edges=[((-.49,.18),(0,.45)),((0,.45),(.49,.18)),((-.49,.18),(0,-.10)),((.49,.18),(0,-.10)),
           ((-.49,.18),(-.49,-.37)),((.49,.18),(.49,-.37)),((-.49,-.37),(0,-.64)),
           ((.49,-.37),(0,-.64)),((0,-.10),(0,-.64))]
    if not simple:edges += [((-.31,.08),(-.31,-.45)),((-.17,.01),(-.17,-.52)),
                           ((.12,-.51),(.38,.04)),((-.24,.04),(.26,.32))]
    for (a,b),(c,d) in edges:
        ln=math.hypot(c-a,d-b);dx=(d-b)/ln*.028;dy=-(c-a)/ln*.028
        quad((x+(a-dx)*s,y+(b-dy)*s,z),(x+(c-dx)*s,y+(d-dy)*s,z),
             (x+(c+dx)*s,y+(d+dy)*s,z),(x+(a+dx)*s,y+(b+dy)*s,z),k)

def stripe(x,y,z,w,h,k):
    quad((x-w*.5,y-h*.5,z),(x+w*.10,y-h*.5,z),(x+w*.52,y+h*.5,z),(x-w*.08,y+h*.5,z),k)

def crate(x,z,b,w,h,d,mode,marked=False):
    cube(x,b+h*.49,z,w*.97,h*.94,d*.93,'dark')
    n=7 if mode=='master' else 5 if mode=='lod0' else 3
    for k in range(n):
        y=b+h*(k+.5)/n
        for sign in (-1,1):
            cube(x,y,z+sign*d*.483,w*.98,h/n-.025,.045,'plank' if k%4!=1 else 'beam')
            if mode!='far':cube(x+sign*w*.498,y,z,.050,h/n-.026,d*.919,'grain' if k%4==0 else 'plank')
    for u in (x-w*.437,x+w*.437):
        for v in (z-d*.494,z+d*.494):
            cube(u,b+h*.50,v,w*.115,h,.063,'beam')
            if mode=='master':
                for t in (.1,.28,.56,.82,.95):cylinder(u,b+h*t,v+(.031 if v>z else -.031),.018,6,.025,'iron','Z')
    if marked:cargo_icon(x,b+h*.57,z+d*.514,min(w,h)*.61,simple=mode=='far')
    if marked and mode!='far':
        for t in [-.24,.04,.32]:stripe(x+w*t,b+h*.105,z+d*.515,w*.23,h*.16,'cream')

def bale(x,z,b,w,h,d,mode):
    corners=[(-.74,-1),(.74,-1),(1,-.72),(1,.71),(.74,1),(-.74,1),(-1,.71),(-1,-.72)]
    rings=[(b,.78),(b+h*.18,1),(b+h*.78,.99),(b+h,.74)] if mode!='far' else [(b,.86),(b+h,.83)]
    pts=[(x+u*w*.5*s,y,z+v*d*.5*s) for y,s in rings for u,v in corners]
    n=len(rings)
    mesh(pts,[tuple(reversed(range(8))),tuple(range((n-1)*8,n*8))]+[
        (i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(n-1) for j in range(8)],'pack')
    for a in (-.20,.20):
        u=x+w*a
        p=[(u,b+h*.04,z+d*.48),(u,b+h*.22,z+d*.514),(u,b+h*.75,z+d*.506),
            (u,b+h*.966,z+d*.40),(u,b+h*1.008,z),(u,b+h*.966,z-d*.40),(u,b+h*.75,z-d*.504),(u,b+h*.22,z-d*.510),(u,b+h*.04,z-d*.48)]
        rope_curve(p if mode!='far' else p[::2],.025,'rope',5 if mode!='master' else 8)

def build(mode):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    rng=random.Random(702)
    detail=mode!='far'; master=mode=='master'
    # One correctly joined stone deck and a long shallow ramp to its centre.
    cube(0,.083,-.06,12.77,.48,9.48,'mortar')
    cube(0,.294,-.06,12.87,.062,9.49,'plank')
    for sign in (-1,1):
        lo,hi=(-6.39,-1.80) if sign<0 else (1.80,6.39)
        slabs(lo,hi,-.040,.328,4.69,mode,12+sign)
    if detail:
        slabs(-4.72,4.65,-.060,.333,6.39,mode,74,rotate=True)
        # Flat painted age marks and plank seams, not raised trip hazards.
        for i in range(23 if master else 16):
            x=-6.26+i*12.52/(22 if master else 15)
            quad((x-.014,.325,-4.80),(x+.015,.325,-4.80),(x+.015,.325,4.70),(x-.014,.325,4.70),'beam')
    ramp=[(-1.79,.325,4.66),(1.79,.325,4.66),(1.70,.017,6.50),(-1.70,.017,6.50)]
    surface(ramp,.078,'plank')
    for sign in (-1,1):
        rail((sign*1.755,.310,4.66),(sign*1.672,.031,6.50),'beam',.088)
    for i in range(16 if master else 10 if detail else 5):
        f=(i+.45)/(16 if master else 10 if detail else 5)
        z=4.67+1.83*f;y=.325-.308*f
        w=1.75-.087*f
        quad((-w,y+.005,z-.016),(w,y+.005,z-.016),(w,y-.0003,z+.016),(-w,y-.0003,z+.016),'beam')
    # Blue closed storage room; left and centre are visually open with supported rafters.
    cube(4.18,1.84,-.05,4.25,3.03,8.85,'doorL')
    cube(3.82,1.66,4.44,3.07,2.65,.18,'dark')
    for i in range(12 if detail else 8):
        n=12 if detail else 8
        u=2.33+(i+.5)*2.98/n
        cube(u,1.665,4.572,2.98/n-.014,2.56,.092,'door' if i%4 else 'doorL')
    cube(3.83,3.01,4.571,3.5,.16,.26,'beam')
    for x in (2.35,3.84,5.32):
        cube(x,1.69,4.64,.093,2.58,.09,'dark')
    for x in (3.69,3.99):
        cube(x,1.54,4.68,.063,.28,.071,'iron')
    cargo_icon(4.60,1.96,4.689,1.05,simple=mode=='far')
    for u in [4.13,4.62,5.11]:stripe(u,.67,4.687,.54,.195,'cream')
    if detail:
        for i in range(16 if master else 8):
            cube(6.315,1.77,-4.13+i*8.5/(15 if master else 7),.122,2.80,.055,'tin')
        for x in (2.57,3.65,4.01,5.12):
            cube(x,2.87,4.684,.12,.27,.10,'iron')
            cylinder(x,2.94,4.737,.043,9 if master else 6,.033,'iron','Z')
    cube(-6.27,1.82,-.75,.23,2.99,7.5,'plank')
    cube(-2.02,1.88,-4.44,8.51,3.11,.29,'plank')
    for z in (-4.29,-1.47,1.38,4.39):
        for x in [-6.20,-2.59,1.99,6.20]:
            if z==4.39 and x==-2.59:continue
            cube(x,1.83,z,.238,3.02,.258,'beam')
        cube(0,3.24,z,12.65,.21,.25,'dark')
        if detail:
            for x,sg in [(-6.13,1),(-2.55,-1),(2.04,-1),(6.18,-1)]:
                if z==4.39 and x==-2.55:continue
                rail((x,2.64,z),(x+sg*.60,3.21,z),'beam',.125)
    # Main gable plus two separate raised vent housings; slats show their use.
    metal_pane(-6.56,6.56,4.71,3.46,.0,4.51,mode,128)
    metal_pane(-6.56,6.56,-4.82,3.44,.0,4.51,mode,304)
    for x in (-6.32,6.30):
        side([(-4.43,3.27),(4.5,3.29),(0,4.44)],x-.087,x+.078,'beam')
    for l,r,top in [(-4.80,-.57,5.26),(-.47,4.37,5.37)]:
        m=(l+r)/2;wid=r-l
        cube(m,4.66,0,wid,.52,1.63,'dark')
        for sg in (-1,1):
            for i in range(4 if detail else 2):
                cube(m,4.475+i*(.118 if detail else .27),sg*.854,wid-.12,.071,.093,'beam')
            metal_pane(l-.15,r+.15,sg*.98,top-.28,0,top,mode,904+(sg+1)*2+(0 if m<0 else 1))
        for x in (l+.05,m,r-.05):cube(x,4.64,.909,.115,.587,.118,'grain')
    # Timber gantry is a recognisable silhouette even without nearby props.
    for u in (-2.16,2.16):
        cube(u,.369,5.22,.58,.74,.60,'mauve')
        cube(u,2.28,5.22,.335,3.43,.344,'beam')
        rail((u,3.14,5.23),(u+(1 if u<0 else -1)*.54,3.79,5.23),'grain',.155)
        for y in (1.20,3.55,3.87):cube(u,y,5.221,.364,.15,.366,'iron')
        if detail:
            for y in (1.19,3.53,3.86):
                for off in (-.11,.11):cylinder(u+off,y,5.409,.030,8 if master else 6,.034,'iron','Z')
    cube(-.23,3.93,5.22,5.20,.26,.32,'beam')
    # Decorative tackle sits over the left stock, not over the player's aisle.
    u=-2.465;z=5.33
    cylinder(u,3.91,z,.166,12 if master else 10,.17,'iron','X',.087)
    turns=10 if master else 6 if detail else 4
    segs=16 if master else 12
    for i in range(turns):
        xx=u-.142+i*.283/(turns-1)
        path=[(xx,3.93+.195*cos(k*2*pi/segs),5.22+.207*sin(k*2*pi/segs)) for k in range(segs+1)]
        rope_curve(path,.021,'rope',6 if master else 4)
    cylinder(u,3.46,z+.075,.146,12 if master else 8,.10,'iron','Z',.105)
    if detail:
        for a in range(5):
            angle=2*pi*a/5
            rail((u,3.46,z+.112),(u+.115*cos(angle),3.46+.115*sin(angle),z+.112),'brass',.032)
    rope_curve([(u+.06,3.87,z+.13),(u+.06,3.46,z+.183),(u+.06,2.87,z+.184),(u+.06,2.59,z+.183)],.019,'rope',5)
    hook=[(u+.065+.118*sin(t*2*pi/17),2.47+.14*cos(t*2*pi/17),z+.18) for t in range(14)]
    rope_curve(hook,.024,'iron',5)
    rope_curve([(-1.88,3.89,5.10),(-1.58,3.77,5.09),(-1.13,3.65,5.08),(-.69,3.65,5.09),(-.23,3.73,5.09),(.15,3.90,5.10)],.027,'rope',5)
    # Drooping patchwork awning over the left sorting area.
    n=16 if master else 10 if detail else 5
    for i in range(n):
        l=-6.49+3.88*i/n;r=l+3.88/n
        sections=[(3.30,4.61),(3.15,4.89),(2.88,5.14),(2.69,5.35),(2.667,5.55)]
        for j in range(len(sections)-1):
            y,z=sections[j];Y,Z=sections[j+1]
            def v(u,h,d):return(u,h-.085*sin(pi*(u+6.49)/3.88)**2-.025*sin(13*u+d),d)
            quad(v(l,y,z),v(r,y,z),v(r,Y,Z),v(l,Y,Z),'canvasD' if i in (2,n-2) and j>0 else 'canvas')
    rail((-6.51,2.66,5.52),(-2.62,2.66,5.52),'beam',.11)
    for u in (-6.25,-2.67):rail((u,3.28,4.48),(u,2.65,5.54),'beam',.105)
    # Visible sorted cargo is grouped to the sides. Uncluttered 3m central lane.
    stocks=[(-5.42,3.75,.324,1.34,.97,1.18,True),(-3.87,3.48,.324,1.08,.82,1.02,True),
        (-5.57,2.56,.324,1.16,.95,.87,False),(-4.38,2.02,.324,1.27,.85,1.02,False),
        (-5.57,2.56,1.263,.97,.69,.78,False),(-3.28,-2.53,.324,.97,.78,.86,True),
        (-4.82,-3.35,.324,1.30,.79,1.08,False),(2.87,-3.78,.324,1.10,.94,.74,False)]
    for i,args in enumerate(stocks):
        if detail or i in (0,1,2,3):crate(*args[:-1],mode,args[-1])
    for (u,v,b,w,h,d) in [(-4.38,2.00,1.163,1.07,.61,.82),(1.48,1.79,.324,.76,.67,1.03),
                           (1.48,1.79,.99,.72,.58,.96),(1.44,-.32,.324,.69,.57,.84),
                           (-3.78,.82,.324,1.04,.56,.91)]:
        bale(u,v,b,w,h,d,mode)
    if detail:
        for u,v in [(-5.67,.57),(-5.52,-.41)]:
            cylinder(u,.82,v,.352,12 if master else 9,.99,'plank')
            for y in (.48,1.14):cylinder(u,y,v,.370,12 if master else 9,.078,'iron')
        for u,v in [(1.86,3.89),(-2.56,-1.34)]:
            rail((u,3.19,v),(u,2.86,v),'iron')
            cylinder(u,2.80,v,.112,8,.060,'iron')
            cylinder(u,2.65,v,.088,8,.25,'glass')
            cylinder(u,2.51,v,.107,8,.064,'iron')
            cylinder(u,2.62,v,.061,8,.115,'lum')
            for i in range(4):
                dx=.085*sin(i*pi/2);dz=.085*cos(i*pi/2)
                rail((u+dx,2.54,v+dz),(u+dx,2.77,v+dz),'iron',.020)
    if master:
        for x in (-6.14,-2.56,2.04,6.16):
            for v in (-4.27,-1.45,1.4,4.39):
                for yo in (1.04,1.82,3.12):
                    for offset in (-.062,.061):
                        cylinder(x+offset,yo,v+.13,.030,7,.02,'iron','Z')
        for i in range(72):
            x=rng.uniform(-6.34,6.33);z=rng.uniform(-4.67,4.48)
            quad((x,.3253,z),(x+.056,.3253,z+.021),(x+.09,.3253,z+.022),(x+.016,.3253,z-.004),'beam')
    else:
        # Never add collision/geometry-only detail to the runtime after rendering.
        pass
    me=bpy.data.meshes.new('East Cargo Sorting Shed geometry '+mode)
    me.from_pydata(verts,[],faces);me.update()
    for key in palette:me.materials.append(MAT[key])
    idx={k:i for i,k in enumerate(palette)}
    for p,k in zip(me.polygons,mids):p.material_index=idx[k]
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        k=list(palette)[p.material_index];nx,ny,nz=(abs(x) for x in p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.66 or k in ('roof','blue','tin','rust') else (y,z) if nx>ny else (x,z)
            q=2.72 if k in ('mauve','slate','chalk','mortar') else 1.94 if k in ('canvas','rope','pack') else 2.83
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    ob=bpy.data.objects.new('Pioneer_East_Cargo_Sorting_Shed_'+mode,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'eastyard-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('eastyard.glb' if level=='lod0' else 'eastyard-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'eastyard.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=350,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((3,-10,4.4),1200,(1,.94,.84),9,(0,1.2,1.65)),
      ((-2.15,-8.1,2.18),460,(1,.81,.64),4.1,(-3.4,-.1,1.04)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(-8.7,-29,8.1));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=17.6;aim(cam,(.02,-.39,2.58))
    s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.adaptive_threshold=.020;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'eastyard-render.png');bpy.ops.render.render(write_still=True)
