"""East Street Inn: architectural GPT Image reference, locally embedded PBR.
Model in metres; GLB uses +Z front, origin at ground centre.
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
 'stone':('#82796c',.97,0,'stone'),'mauve':('#9a8b81',.98,0,'stone'),
 'chalk':('#b8a995',.96,0,'stone'),'limestone':('#a69985',.96,0,'stone'),
 'plaster':('#c4ae90',.97,0,'plaster'),'beam':('#75553d',.93,0,'wood'),
 'rim':('#8d6948',.94,0,'wood'),'dark':('#543e2e',.96,0,'wood'),
 'door':('#765338',.95,0,'wood'),'roof':('#515b54',.92,.06,'roof'),
 'roofD':('#414b49',.94,.06,'roof'),'roofL':('#63716a',.92,.04,'roof'),
 'moss':('#6d7354',.96,0,'roof'),'amber':('#bd8645',.66,0,'glow'),
 'lit':('#efa750',.53,0,'glow'),'soil':('#574135',.98,0,'soil'),
 'leaf':('#6f7850',.98,0,'plain'),'linen':('#c1a078',.96,0,'canvas'),
 'shade':('#98774c',.97,0,'canvas'),'cream':('#ded2a6',.94,0,'plain'),
 'green':('#365044',.95,0,'wood'),'greenD':('#314138',.95,0,'wood'),
 'gold':('#c1974b',.86,.15,'plain'),'iron':('#4c4640',.86,.49,'metal'),
 'brass':('#a28354',.77,.48,'metal'),'terracotta':('#995c43',.94,0,'clay'),
 'bag':('#855f43',.94,0,'canvas'),'bagL':('#9a7550',.94,0,'canvas')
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
        bs.inputs['Emission Strength'].default_value=.39 if k=='amber' else 1.35
        return mat
    if kind=='plain':return mat
    S=128; rng=random.Random('Pioneer East Street Inn '+k);px=array('f')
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

        tone=1.45 if kind=='wood' else 1.24 if kind in ('roof','metal') else 1.08
        px.extend((*[max(.014,min(.98,x**tone*(1+n))) for x in raw],1))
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

def quad(a,b,c,d,k):mesh([a,b,c,d],[(0,1,2,3)],k)

def ring(x,y,z,r,t,k,n=12):
    cylinder(x,y,z,r,n,t,k,'Z',r*.69)

PROFILE=[(-6.86,3.59),(-4.67,7.42),(-4.40,7.53),(-3.48,6.77),(-1.55,5.62),(.45,4.76),(3.16,3.96),(6.93,3.34)]
def height(x):
    for (a,b),(c,d) in zip(PROFILE,PROFILE[1:]):
        if a-1e-8<=x<=c+1e-8:return b+(d-b)*(x-a)/(c-a)
    return PROFILE[0 if x<0 else -1][1]

def shingle_roof(s,v0,v1,mode,seed):
    rng=random.Random(seed)
    master=mode=='master';close=mode!='far'
    for (x,y),(X,Y) in zip(s,s[1:]):
        # A connected dark substrate is visible between offset tile courses.
        if X-x<.30:
            surface([(x,y,v0),(X,Y,v0),(X,Y,v1),(x,y,v1)],.135,'roofD')
            continue
        surface([(x,y-.026,v0),(X,Y-.026,v0),(X,Y-.026,v1),(x,y-.026,v1)],.135,'roofD')
        rows=max(1,math.ceil(math.hypot(X-x,Y-y)/(.31 if master else .53 if close else .91)))
        gaps=math.ceil((v1-v0)/(.43 if master else .76 if close else 1.58))
        st=[(v1-v0)/gaps*i for i in range(gaps+1)];asc=Y>y
        for i in range(rows):
            a=i/rows;b=(i+.996)/rows
            for j in range(gaps+(i%2)):
                l=max(v0,v0+(j-.49*(i%2))*(v1-v0)/gaps+.009)
                r=min(v1,v0+(j+1-.49*(i%2))*(v1-v0)/gaps-.009)
                if r-l<.021:continue
                x0=x+(X-x)*a;x1=x+(X-x)*b
                y0=y+(Y-y)*a+.013;y1=y+(Y-y)*b+.013
                rim=rng.uniform(.020,.038)
                k=rng.choices(('roof','roofD','roofL','moss'),(57,22,15,6))[0]
                quad((x0,y0+(0 if asc else rim),l),(x1,y1+(rim if asc else 0),l),
                     (x1,y1+(rim if asc else 0),r),(x0,y0+(0 if asc else rim),r),k)
                if close:
                    xe,ye=(x1,y1) if asc else (x0,y0)
                    quad((xe,ye-.016,l),(xe,ye+rim,l),(xe,ye+rim,r),(xe,ye-.016,r),'roofD')
        for z in (v0-.01,v1+.011):
            bar3((x,y-.089,z),(X,Y-.089,z),.157,'beam')
    if close:
        for (x,y),(X,Y) in zip(s,s[1:]):
            t=4 if master else 3
            for j in range(t):
                frac=(j+.45)/t;u=x+(X-x)*frac;h=y+(Y-y)*frac-.21
                if X-x>.36:
                    cube(u,h,v1-.04,.112,.155,.27,'beam')
                    cube(u,h,v0+.04,.112,.155,.27,'beam')

def stone_run(start,end,z0,base,rows,mode,seed,rot=False):
    master=mode=='master';detail=mode!='far';r=random.Random(seed)
    for i in range(rows if detail else max(1,rows//2)):
        n=rows if detail else max(1,rows//2)
        x=start
        while x<end-.12:
            w=min(end-x,r.uniform(.26,.65) if master else r.uniform(.49,1.10))
            l=x+.014;rgt=x+w-.016;x+=w
            y=base+i*.65/n+r.uniform(-.019,.017);h=.65/n-.018
            cut=min(.10,(rgt-l)*.22);off=r.uniform(.038,.088)
            p=[(l+cut,y),(rgt-cut,y-.002),(rgt,y+cut*.7),(rgt,y+h-cut*.61),
              (rgt-cut,y+h),(l+cut,y+h+.005),(l,y+h-cut),(l,y+cut*.52)]
            k=r.choice(('limestone','mauve','chalk','stone'))
            f=lambda u,b,d:(d,b,u) if rot else (u,b,d)
            mesh([f(u,b,z0) for u,b in p]+[f((l+rgt)*.5,y+h*.5,z0+off)],
                [(a,(a+1)%8,8) for a in range(8)],k)

def window(x,y,z,w,h,mode):
    master=mode=='master'; detail=mode!='far'
    cube(x,y,z,w+.23,h+.22,.155,'dark')
    cube(x,y,z+.09,w,h,.074,'amber')
    if detail:
        # Slightly dimmer cloth frames the central lit view instead of filling the whole glass.
        for sign in (-1,1):
            e=x+sign*w*.474;q=x+sign*w*.335
            plate([(e,y-h*.449),(q,y-h*.318),(q+sign*w*.081,y-h*.061),
                   (q-sign*w*.044,y+h*.467),(e,y+h*.467)],z+.128,z+.140,'shade')
    t=.076 if detail else .113
    for sign in (-1,1):
        u=x+sign*w*.5
        cube(u,y,z+.143,.155,h+.213,.145,'beam')
        cube(x,y+sign*h*.5,z+.163,w+.26,.144,.218,'rim')
        if detail:
            # Curtain folds kept behind the grid; small warm stripes on the clear pane.
            for j in range(5 if master else 3):
                u=x+sign*(w*.45-.021-w*.032*j)
                railA=(u,y+h*.39,z+.132)
                railB=(u+sign*w*.060,y-h*.17,z+.132)
                bar3(railA,railB,.037,'linen' if j%2 else 'shade')
    cube(x,y,z+.198,t,h-.04,.09,'dark')
    for j in range(1,4 if detail else 3):
        cube(x,y-h*.5+j*h/(4 if detail else 3),z+.194,w,t*.76,.090,'beam')

def arch_band(cx,z,span,bottom,top,width,mode):
    steps=12 if mode=='master' else 8 if mode=='lod0' else 5
    for i in range(steps):
        t0=pi*i/steps;t1=pi*(i+1)/steps
        a=(cx+cos(t0)*span,bottom+sin(t0)*(top-bottom))
        b=(cx+cos(t1)*span,bottom+sin(t1)*(top-bottom))
        c=(cx+cos(t1)*(span-width),bottom+sin(t1)*(top-bottom-width))
        d=(cx+cos(t0)*(span-width),bottom+sin(t0)*(top-bottom-width))
        plate([a,b,c,d],z-.069,z+.076,'rim' if i%3==1 else 'beam')

def tile_canopy(x0,x1,v0,v1,y0,y1,mode):
    surface([(x0,y0,v0),(x1,y0,v0),(x1,y1,v1),(x0,y1,v1)],.124,'roofD')
    n=9 if mode=='master' else 6 if mode=='lod0' else 4
    rows=7 if mode=='master' else 4 if mode=='lod0' else 2
    for j in range(rows):
        a=j/rows;b=(j+.99)/rows;z=v0+a*(v1-v0);Z=v0+b*(v1-v0);y=y0+a*(y1-y0);Y=y0+b*(y1-y0)
        for i in range(n+(j%2)):
            u=max(x0,x0+(i-.5*(j%2))*(x1-x0)/n+.015)
            U=min(x1,x0+(i+1-.5*(j%2))*(x1-x0)/n-.012)
            if U-u>.03:quad((u,y+.011,z),(u,Y+.037,Z),(U,Y+.037,Z),(U,y+.011,z),('roof','roof','roofD','roofL','moss')[(i*7+j*3)%5])
    cube((x0+x1)/2,y1-.095,v1,x1-x0+.1,.152,.19,'beam')
    for u in (x0,x1):bar3((u,y0-.073,v0),(u,y1-.073,v1),.134,'rim')

def lodge_sign(x,y,z,mode):
    # Brand is recessed into painted wood. Flat design uses clean bed and crescent geometry only.
    base=[(-1.00,-.47),(-.84,-.58),(.84,-.58),(1,-.47),(1,.43),(.77,.48),(.62,.57),(-.62,.57),(-.77,.48),(-1,.43)]
    plate([(x+u,y+a) for u,a in base],z-.095,z+.012,'beam')
    plate([(x+u*.925,y+a*.88) for u,a in base],z+.008,z+.056,'green')
    z+=.058
    for u in [-.474,.469]:
        cube(x+u,y-.140,z,.066,.452,.031,'cream')
        cylinder(x+u,y+.112,z,.064,8 if mode=='master' else 6,.025,'cream','Z')
    cube(x,y-.258,z,.885,.109,.030,'cream')
    plate([(x-.402,y-.195),(x+.417,y-.195),(x+.385,y-.073),(x+.314,y-.028),
           (x+.049,y-.010),(x-.10,y-.062),(x-.39,y-.077)],z-.008,z+.015,'linen')
    # Two different arcs leave a truly open crescent silhouette.
    for j in range(18 if mode=='master' else 14 if mode=='lod0' else 9):
        n=18 if mode=='master' else 14 if mode=='lod0' else 9
        def moon(t,inner):
            angle=(.47+1.53*t)*pi
            X=x+.16*cos(angle)+.048;Y=y+.247+.16*sin(angle)
            if inner:X+=.117*sin(pi*t)
            return (X,Y,z+.016)
        t=j/n;T=(j+1)/n
        quad(moon(t,False),moon(T,False),moon(T,True),moon(t,True),'gold')
    if mode!='far':
        for i in range(3):
            cube(x,y-.35+i*.227,z-.003,1.76,.016,.014,'greenD')
    cube(x,y+.835,z-.335,2.47,.139,.76,'dark')
    for u in [-.70,.70]:
        for dy in [.65,.72,.77]:
            ring(x+u,y+dy,z,.033,.025,'iron',8)
        cube(x+u,y+.584,z,.045,.09,.048,'iron')

def lantern(x,y,z,mode):
    # Visible warm panes and top hood, fixture is attached to a hung iron arm.
    n=10 if mode=='master' else 6
    bar3((x,y+.63,z-.33),(x,y+.63,z),.054,'iron')
    bar3((x,y+.61,z),(x,y+.30,z),.042,'iron')
    ring(x,y+.273,z,.047,.023,'iron',n)
    cylinder(x,y+.164,z,.135,n,.088,'iron')
    cylinder(x,y+.01,z,.111,n,.259,'lit')
    cylinder(x,y-.129,z,.125,n,.083,'iron')
    for a in range(n if mode=='master' else 5):
        t=a*2*pi/(n if mode=='master' else 5)
        bar3((x+cos(t)*.105,y+.142,z+sin(t)*.105),
             (x+cos(t)*.121,y-.145,z+sin(t)*.121),.023,'iron')
    cylinder(x,y-.193,z,.056,7,.048,'brass')

def build(mode):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=mode=='master';detail=mode!='far';rng=random.Random(984)
    # Stable front doorstep, an open entrance and a separate right porch.
    cube(0,-.005,-.18,13.04,.245,9.35,'stone')
    cube(.06,.044,4.78,13.21,.138,1.13,'limestone')
    if detail:
        for i in range(7):
            a=-.99+i*.308
            cube(a,.064,5.28,.299,.113,.35,'chalk' if i%3==0 else 'limestone')
    # Rear mass and left wing are closed, cut to the varied roof instead of a cube above the eaves.
    fill=[(-6.53,.091),(6.62,.091),*(reversed([(u,height(u)-.188) for u in [-6.53,-4.67,-4.40,-3.48,-1.55,.45,3.16,6.62]]))]
    plate(fill,-4.68,1.94,'plaster')
    fill2=[(-6.53,.091),(-1.50,.091),*(reversed([(u,height(u)-.203) for u in [-6.53,-4.67,-4.40,-3.48,-1.50]]))]
    plate(fill2,1.94,4.38,'plaster')
    upper=[(-1.57,3.48),(2.16,3.48),(2.16,height(2.16)-.19),(.45,height(.45)-.19),(-1.57,height(-1.57)-.19)]
    plate(upper,1.91,4.38,'plaster')
    cube(4.49,1.493,2.095,4.33,2.80,.295,'plaster')
    cube(6.53,1.475,3.51,.198,2.72,2.80,'plaster')
    for u,v,w,l in [(-4.015,4.374,5.03,.168),(-.14,1.98,2.83,.13),(4.42,2.26,4.43,.13)]:
        cube(u,.345,v,w,.648,l,'stone')
        if detail:stone_run(u-w*.5,u+w*.5,v+.10,.075,3,mode,round(u*127))
    if detail:
        stone_run(-4.50,4.30,6.63,.08,3,mode,8,True)
        for i in range(15 if master else 10):
            x=-6.21+(i+.5)*(12.74/(15 if master else 10));z=4.60+rng.uniform(-.12,.5)
            if -1.11<x<1.1:continue
            face=[(x-.19,.1142,z-.145),(x+.18,.1142,z-.14),(x+.22,.1142,z+.12),(x-.13,.1142,z+.16)]
            mesh(face,[(0,1,2,3)],'mauve' if i%4 else 'chalk')
    shingle_roof(PROFILE,-5.06,4.66,mode,470)
    # Low side alcove roof reads as a separate use; tiny left bay shares the slate palette.
    tile_canopy(2.15,6.95,4.15,5.43,3.26,2.862,mode)
    tile_canopy(-6.06,-2.63,4.36,5.147,2.80,2.507,mode)
    cube(-4.335,1.59,4.507,2.87,1.86,.267,'dark')
    window(-4.32,1.65,4.64,2.14,1.30,mode)
    for u in [-5.62,-3.015]:
        cube(u,1.65,4.57,.267,1.61,.23,'rim',.12 if u<0 else -.12)
    cube(-4.32,.937,4.99,2.62,.281,.438,'beam')
    if detail:
        cube(-4.32,1.095,4.99,2.38,.04,.35,'soil')
        for j in range(32 if master else 19):
            x=-5.46+j*(2.29/(31 if master else 18));v=4.99+rng.uniform(-.12,.14)
            h=rng.uniform(.08,.24)
            bar3((x,1.11,v),(x+rng.uniform(-.08,.08),1.11+h,v+.10),.033,'leaf')
            if j%4 in (0,1):
                h2=1.10+h
                mesh([(x-.049,h2,v+.04),(x+.04,h2+.05,v),(x+.054,h2+.031,v+.114),(x-.025,h2-.041,v+.112)],
                     [(0,1,2,3)],'cream' if j%4==0 else 'moss')
    window(-4.48,4.52,4.39,1.54,1.69,mode)
    window(-.64,4.23,4.39,1.34,1.24,mode)
    for x in [-6.54,-2.99,-1.52,1.96]:
        lo=3.52 if x>0 else .43;hi=height(x)-.15
        cube(x,(hi+lo)*.5,4.429,.215,hi-lo,.235,'beam')
    cube(-2.157,3.46,4.459,8.77,.266,.27,'beam')
    for a,b in [((-6.31,.68,4.51),(-5.69,1.58,4.51)),((-6.38,3.55,4.51),(-5.62,4.63,4.51)),
                ((-5.76,4.64,4.51),(-5.23,5.57,4.51)),((-3.73,5.15,4.51),(-3.21,6.38,4.51)),
                ((-.27,3.56,4.51),(.51,4.41,4.51)),((1.03,3.55,4.51),(1.68,4.07,4.51))]:
        bar3(a,b,.15,'beam')
    # A clipped dormer rises from the east wing of the roof. Below-roof sides are hidden.
    dX=2.71;dZ=2.05;start=height(dX)-.16
    dorm=[(dX-.70,start),(dX+.71,start-.19),(dX+.71,4.95),(dX+.03,5.57),(dX-.70,4.95)]
    plate(dorm,dZ-1.01,dZ+.75,'beam')
    for a,b,c in [(dX-.85,dX+.03,4.89),(dX+.03,dX+.83,5.69)]:
        shingle_roof([(a,c),(b,5.69 if a<dX else 4.88)],dZ-1.18,dZ+.84,mode,394+round(a))
    window(dX+.018,4.80,dZ+.763,1.01,.85,mode)
    # Stacked masonry chimney is placed behind the dormer and still reads from the lane.
    cx=4.88;cz=-1.86
    cube(cx,3.60,cz,1.07,4.32,.98,'stone')
    top=5.82
    if detail:
        for y in (3.71,4.34,4.97,5.55):
            stone_run(cx-.54,cx+.545,cz+.492,y-.35,3,mode,int(y*417))
            stone_run(cz-.494,cz+.50,cx+.532,y-.35,3,mode,int(y*832),True)
    cube(cx,top-.028,cz,1.22,.206,1.13,'limestone')
    cylinder(cx,top+.265,cz,.242,13 if master else 9,.463,'terracotta')
    cylinder(cx,top+.499,cz,.275,13 if master else 9,.085,'terracotta','Y',.15)
    # Front threshold, arched structure, a closed recessed door and porch seat.
    x=.194
    for u in [-1.315,1.704,2.325,6.644]:
        v=4.60 if u<2 else 5.01
        h=3.44 if u<2 else 2.795
        cube(u,(h+.085)*.5,v,.265,h-.085,.270,'beam')
        cube(u,.351,v,.442,.49,.440,'limestone')
    arch_band(x,4.605,1.493,1.84,3.18,.211,mode)
    cube(x,3.306,4.59,3.24,.19,.296,'beam')
    for u,sg in [(2.33,-1),(6.615,1)]:
        bar3((u,1.93,5.01),(u-sg*.476,2.747,5.01),.159,'rim')
        bar3((u,1.93,5.01),(u,2.77,4.43),.132,'beam')
    cube(x,1.377,2.106,1.455,2.453,.239,'dark')
    for j in range(7 if detail else 4):
        n=7 if detail else 4
        cube(x-.645+(j+.5)*1.29/n,1.371,2.245,1.29/n-.013,2.268,.065,'rim' if j%3==2 else 'door')
    for y in [.508,1.658,2.313]:cube(x,y,2.286,1.255,.109,.087,'beam')
    ring(x+.461,1.214,2.375,.084,.041,'iron',10)
    lodge_sign(x,3.258,4.947,mode)
    lantern(1.706,2.656,5.12,mode)
    # A low sitting place and carried bag separate the porch from the house fronts.
    bX=4.404;bZ=3.376
    for u in [-.89,.89]:
        for v in (-.218,.243):cube(bX+u,.341,bZ+v,.133,.449,.126,'dark')
        cube(bX+u,.838,bZ-.246,.126,.647,.115,'beam')
        cube(bX+u,.761,bZ,.112,.099,.536,'rim')
    cube(bX,.565,bZ,2.02,.115,.556,'rim')
    cube(bX,.978,bZ-.246,1.96,.198,.121,'door')
    if detail:
        for j in range(5):cube(bX-.71+.355*j,.786,bZ-.255,.073,.447,.100,'beam')
    cube(5.697,.355,3.116,.72,.468,.51,'bag',-.08)
    cube(5.706,.608,3.123,.701,.051,.521,'bagL')
    for u in [5.58,5.836]:
        cube(u,.415,3.378,.047,.343,.039,'rim')
        if detail:cube(u,.491,3.404,.094,.084,.039,'brass')
    if master:
        for u in [-6.51,-2.99,-1.54,-1.315,1.704,2.325,6.644]:
            for y in [.61,1.32,1.96,2.51]:
                z=4.57 if u<2 else 5.145
                for off in [-.063,.054]:cylinder(u+off,y,z,.024,7,.019,'iron','Z')
    me=bpy.data.meshes.new('East Street Inn geometry '+mode)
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
            a,b=(x,y) if nz>.66 or k in ('roof','roofD','roofL','moss') else (y,z) if nx>ny else (x,z)
            q=2.72 if k in ('stone','mauve','limestone','chalk') else 1.94 if k in ('linen','shade','bag','bagL') else 2.83
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    ob=bpy.data.objects.new('Pioneer_East_Street_Inn_'+mode,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'eastinn-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('eastinn.glb' if level=='lod0' else 'eastinn-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'eastinn.glb'))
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
    bpy.ops.object.camera_add(location=(-7.40,-30,9.2));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=17.5;aim(cam,(-.08,-.35,3.47))
    s.render.engine='CYCLES';s.cycles.samples=68;s.cycles.adaptive_threshold=.020;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'eastinn-render.png');bpy.ops.render.render(write_still=True)
