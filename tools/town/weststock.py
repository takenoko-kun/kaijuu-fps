"""Western Reserve Depot, based on its individual GPT Image reference.
Run Blender with -- OUTPUT_FOLDER [--render]. Metres, +Z is the front.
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
 'wood':('#7b7664',.96,0,'wood'),'olive':('#686b56',.98,0,'wood'),'grey':('#888273',.97,0,'wood'),
 'beam':('#725a44',.94,0,'wood'),'raw':('#b48f64',.93,0,'wood'),'crate':('#a18767',.94,0,'wood'),
 'crate2':('#c19e73',.95,0,'wood'),'door':('#65594b',.92,0,'wood'),
 'floor':('#958a76',.95,0,'plaster'),'rock':('#90877a',.98,0,'stone'),'tan':('#ac9069',.98,0,'stone'),
 'pale':('#ad9d89',.98,0,'stone'),'mortar':('#786d60',.99,0,'stone'),'darkstone':('#776f62',.98,0,'stone'),
 'tin':('#50554d',.78,.40,'roof'),'tin2':('#67665a',.81,.35,'roof'),
 'rust':('#795745',.89,.28,'metal'),'iron':('#3c382f',.82,.41,'metal'),'ink':('#3d372d',.98,0,'plain'),
 'sack':('#a49a87',.97,0,'canvas'),'canvas':('#b6a995',.94,0,'canvas'),'strap':('#847251',.97,0,'canvas')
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
    S=128; rng=random.Random('Western Reserve Depot '+k);px=array('f')
    im=bpy.data.images.new(k+' | local baked color',width=S,height=S,alpha=False)
    for v in range(S):
      for u in range(S):
        a,b=u/S,v/S
        n=.041*sin((a*3+b+sin(b*2*pi)*.23)*2*pi)*cos(b*6*pi)+.045*cos((b*4-a*3)*2*pi)+rng.uniform(-.04,.04)
        if kind in ('stone','brick'):
            rows=5 if kind=='stone' else 8; cols=4 if kind=='stone' else 5
            row=int(b*rows); t=a*cols+(row%2)*.5
            col=int(t); xi=t%1; yi=(b*rows)%1
            q=sin(32.1*col+11.8*row)
            grain=.017*sin((u+v)*1.39)+.024*sin((u-v)*.74)
            border=min(xi,1-xi,yi*.78,(1-yi)*.78)
            n+=.165*q+grain-.24*(border<(.038+grain))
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
        if kind=='roof':
            n+=.042*sin(a*72*pi)+.049*cos((a-2*b)*8*pi)+.047*sin(21*a+29*b)
            n-=.14*max(0,sin(17*a+17*b)*cos(9*a-14*b))
        if kind=='metal':n+=.073*cos(a*5*pi+b*23*pi)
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

def roof_h(v):
    return 6.05-abs(v+.09)*.373

def planks(a,b,y0,y1,fn,mode,seed):
    r=random.Random(seed);n=max(3,round((b-a)/(.147 if mode=='master' else .345 if mode=='lod0' else .53)))
    for j in range(n):
        f=(b-a)/n;t=a+j*f+.009
        fn(t+(f-.019)*.5,(y0+y1)*.5,f-.019,y1-y0,r.choice(('olive','wood','olive','grey','wood','wood')),r)
def masonry(x,z,w,d,y,mode,seed):
    r=random.Random(seed)
    cube(x,(y-.035)*.5,z,w,y+.035,d,'mortar')
    if mode=='lod1':return
    rows=3 if mode=='master' else 2
    if w>=d:
        n=max(1,round(w/(.31 if mode=='master' else .58)));h=y/rows;side=1 if z>0 else -1
        for row in range(rows):
            for i in range(n):
                a=-w*.5+i*w/n;b=a+w/n
                delta=(.12 if row%2 else -.09)*(i>0 and i<n-1)
                mat=r.choice(('rock','tan','rock','pale','rock','darkstone'))
                cube(x+(a+b)/2+delta,(row+.5)*h+r.uniform(-.018,.018),z+side*(d*.5+.016),w/n-.025,h-.018,.073,mat)
    else:
        n=max(1,round(d/(.35 if mode=='master' else .60)));h=y/rows;side=1 if x>0 else -1
        for row in range(rows):
            for i in range(n):
                a=-d*.5+i*d/n
                cube(x+side*(w*.5+.016),(row+.5)*h+r.uniform(-.02,.02),z+a+d/n*.5,.075,h-.025,d/n-.03,r.choice(('rock','tan','rock','pale','rock','darkstone')))

def roof_strip(u0,u1,v0,v1,mat,t=.11,dy=0):
    surface([(u0,roof_h(v0)+dy,v0),(u1,roof_h(v0)+dy,v0),(u1,roof_h(v1)+dy,v1),(u0,roof_h(v1)+dy,v1)],t,mat)

def monitor(u0,u1,v0,v1,mat):
    a,b=(6.58-.184*abs(v+.08) for v in (v0,v1))
    surface([(u0,a,v0),(u1,a,v0),(u1,b,v1),(u0,b,v1)],.096,mat)

def cargo_case(x,z,w,d,h,base,style,mode,rng):
    cube(x,base+h*.5,z,w,h,d,'crate' if style else 'raw')
    front=z+d*.5+.025
    if mode!='lod1':
        for k in range(7 if mode=='master' else 4):
            n=7 if mode=='master' else 4
            cube(x+(k+.5)*w/n-w*.5,base+h*.5,front,w/n-.011,h-.067,.038,rng.choice(('crate','raw','crate','crate2')))
    for yy in [base+h-.039,base+.05]:
        cube(x,yy,front+.026,w+.025,.084,.052,'beam')
    if style==1 and mode!='lod1':
        th=.017;yy=base+h*.49;r=min(w,h)*.28
        coords=[(x-r,yy-r,front+.063),(x+r,yy-r,front+.063),(x,yy+r,front+.063)]
        for a,b in zip(coords,coords[1:]+coords[:1]):bar3(a,b,th,'ink')
    if style==2 and mode!='lod1':
        yy=base+h*.51;r=min(w,h)*.25
        coords=[(x-r,yy-r,front+.057),(x+r,yy-r,front+.057),(x+r,yy+r,front+.057),(x-r,yy+r,front+.057)]
        for a,b in zip(coords,coords[1:]+coords[:1]):bar3(a,b,.018,'ink')

def bale(x,y,z,a,b,c,m,n):
    # Soft rounded eight-corner ring loft, never a bare box.
    rings=[(-.5,.70),(-.41,.95),(.37,1),(.5,.74)] if n>4 else [(-.5,.77),(.43,1),(.5,.77)]
    p=[]
    for x0,r in rings:
        for i in range(n):
            q=(i+.5)*2*pi/n
            sy=sin(q);sz=cos(q)
            pp=lambda k:math.copysign(abs(k)**.56,k)
            p.append((x+x0*a,y+pp(sy)*b*r*.5,z+pp(sz)*c*r*.5))
    last=(len(rings)-1)*n
    fs=[[(j*n+i),(j*n+(i+1)%n),((j+1)*n+(i+1)%n),((j+1)*n+i)] for j in range(len(rings)-1) for i in range(n)]
    mesh(p,[*fs,list(reversed(range(n))),list(range(last,last+n))],m)
    for u in [-.29,.27]:
        cube(x+a*u,y+b*.482,z,.055,.035,c*.94,'strap')

def solid_door(x,mode,rng):
    z=4.52;w=2.24;lo=.16;hi=3.84;t=.138
    cube(x,(lo+hi)*.5,z,w-.042,hi-lo,t,'door')
    p=14 if mode=='master' else 7 if mode=='lod0' else 3
    for j in range(p):
        w0=w/p
        cube(x+(j+.5)*w0-w*.5,(lo+hi)*.5,z+.079,w0-.012,hi-lo-.037,.036,rng.choice(('door','door','grey','door','wood')))
    for y in [lo+.119,hi-.15]:
        cube(x,y,z+.12,w+.046,.223,.078,'iron')
    for u in [-1,1]:
        cube(x+u*(w*.5-.055),(lo+hi)*.5,z+.126,.135,hi-lo,.071,'iron')
    d=1 if x>0 else -1
    bar3((x-d*.90,lo+.20,z+.153),(x+d*.97,hi-.22,z+.153),.139,'iron')
    for i in [.29,-.52]:
        bar3((x+i,hi-.03,z+.169),(x+i,hi+.395,z+.174),.104,'rust')
        cylinder(x+i,hi+.27,z+.063,.114,12 if mode!='lod1' else 6,.244,'iron','Z')
        cylinder(x+i,hi+.27,z+.199,.049,9 if mode!='lod1' else 6,.05,'rust','Z')
    for i in range(21 if mode=='master' else 4 if mode=='lod0' else 0):
        r=(i+.5)/(21 if mode=='master' else 4)
        for y in [lo+.11,hi-.14]:
            cylinder(x+(r-.5)*w,y,z+.169,.024,7 if mode=='master' else 5,.027,'rust','Z')
        cylinder(x+d*(-.89+1.84*r),lo+.20+(hi-lo-.42)*r,z+.234,.023,6 if mode=='master' else 5,.019,'rust','Z')
    bar3((x-d*.82,1.38,z+.177),(x-d*.82,1.67,z+.236),.053,'rust')

def louvers(x,z,b,w,h,mode,axis='Z'):
    if axis=='X':
        cube(x,b,z,.094,h,w,'ink')
        for i in range(6 if mode=='master' else 3):
            y=b+(i-.95)*h/(5.8 if mode=='master' else 3.0)
            cube(x+.079,y,z,.067,.07,w,'beam')
    else:
        cube(x,b,z,w,h,.094,'ink')
        for i in range(6 if mode=='master' else 3):
            y=b+(i-.95)*h/(5.8 if mode=='master' else 3.0)
            cube(x,y,z+.079,w,.070,.067,'beam')

def build(mode):
    verts.clear();faces.clear();mids.clear()
    rng=random.Random(589412)
    near=mode!='lod1';master=mode=='master'
    # Loading platform is a single low tread. Roof is +Y and +Z faces the street.
    cube(.01,.028,.235,12.79,.164,9.28,'floor')
    cube(1.80,.012,4.96,4.58,.126,.37,'pale')
    for uz in [-1,1]:masonry(uz*6.245,-.01,.31,8.93,.654,mode,23+uz)
    masonry(0,-4.37,12.59,.315,.664,mode,23)
    for x in [-6.265,6.265]:
        for z in [-4.343,4.313]:
            cube(x,2.189,z,.549,4.39,.56,'rock')
            if master:
              for t in range(11):
                yy=.179+t*.379
                cube(x+math.copysign(.287,x),yy,z,.087,.294,.42,rng.choice(('rock','tan','darkstone')))
                cube(x,yy,z+math.copysign(.29,z),.48,.294,.088,rng.choice(('rock','tan','darkstone')))
    # Side walls carry two end gables and their ventilators. Faces visually split at stone.
    for s in [-1,1]:
        x=s*6.25
        cube(x,2.444,-.035,.176,3.56,8.45,'wood')
        planks(-4.27,4.24,.64,4.24,lambda q,y,w,h,m,r:cube(x+s*.109,y,q,.065,h,w,m),mode,765+s)
        vertices=[(x,roof_h(-4.49)-.141,-4.49),(x,5.924,-.09),(x,roof_h(4.38)-.141,4.38), (x+s*.24,roof_h(-4.49)-.141,-4.49),(x+s*.24,5.924,-.09),(x+s*.24,roof_h(4.38)-.141,4.38)]
        mesh(vertices,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(0,2,5,3)],'olive')
        for aa,bb in [((x+s*.16,roof_h(-4.56)-.15,-4.56),(x+s*.16,5.89,-.10)),((x+s*.16,5.89,-.10),(x+s*.16,roof_h(4.40)-.15,4.40))]:
            bar3(aa,bb,.167,'beam')
        for q in [-2.95,0,2.94]:cube(x+s*.142,2.35,q,.129,3.52,.162,'beam')
        for q in [-1.17,.95]:
            if s==1:louvers(x+.181,q,4.62,1.95,.42,mode,'X')
            else:
                cube(x-.181,4.61,q,.09,.42,1.95,'ink')
                for j in range(6 if master else 3):cube(x-.245,4.45+j*(.064 if master else .122),q,.067,.07,1.95,'beam')
    # Rear and back corners. Continuous recessed lower planks under segmented vents.
    cube(0,2.35,-4.34,12.53,3.38,.265,'wood')
    planks(-6.16,6.16,.66,3.81,lambda q,y,w,h,m,r:cube(q,y,-4.49,w,h,.072,m),mode,99)
    cube(0,4.097,-4.438,12.54,.541,.25,'beam')
    for x in [-5.24,-3.1,-.95,1.21,3.34,5.5]:
        cube(x,3.58,-4.543,1.72,.449,.087,'ink')
        if near:
            for j in range(6 if master else 3):cube(x,3.424+j*(.064 if master else .122),-4.59,1.72,.062,.060,'beam')
    for x in [-6,-4.18,-2.01,.22,2.37,4.51,6.32]:
        cube(x,2.42,-4.53,.14,3.65,.155,'beam')
    # Closed interior runs behind the recessed left sorting table. Doors are open in their rails.
    masonry(-4.59,3.02,3.37,.22,.575,mode,59)
    cube(-4.56,2.31,2.976,3.54,3.55,.21,'wood')
    planks(-6.29,-2.85,.56,3.59,lambda q,y,w,h,m,r:cube(q,y,3.094,w,h,.08,m),mode,564)
    cube(-1.41,2.07,4.23,3.05,4.11,.27,'olive')
    planks(-2.94,.115,.27,3.77,lambda q,y,w,h,m,r:cube(q,y,4.376,w,h,.067,m),mode,121)
    cube(4.935,2.076,4.23,2.63,4.11,.27,'wood')
    planks(3.62,6.25,.25,3.77,lambda q,y,w,h,m,r:cube(q,y,4.382,w,h,.066,m),mode,145)
    masonry(6.00,4.42,.68,.25,.694,mode,87)
    for u in [.18,3.57]:
        cube(u,2.078,4.32,.182,3.977,.35,'beam')
        cube(u,.36,4.32,.264,.51,.37,'rock')
        bar3((u,3.01,4.31),(u+(.68 if u<1 else -.68),3.75,4.31),.140,'wood')
    cube(0,4.129,4.305,12.45,.480,.35,'beam')
    for u in [-1.02,4.788]:solid_door(u,mode,rng)
    cube(1.78,4.103,4.598,9.94,.129,.093,'iron')
    for u in [-3.09,-.76,1.35,4.11,6.39]:
        cube(u,4.104,4.61,.169,.229,.137,'rust')
    # Standing-seam roof and long ridge vent, not the shallow shed’s silhouette.
    for a,b in [(-4.76,-.09),(-.09,4.765)]:
        roof_strip(-6.68,6.68,a,b,'tin',.135)
        n=76 if master else 29 if near else 13
        for i in range(n):
            x=-6.64+(i+.5)*13.28/n
            roof_strip(x-.021,x+.021,a+.016,b-.019,('rust' if i%11==5 else 'tin2'),.032,.024)
    cube(0,6.055,-.09,13.43,.098,.24,'tin2')
    for z in [-4.76,4.766]:cube(0,roof_h(z)-.087,z,13.42,.174,.107,'beam')
    for u in [-6.7,6.7]:
        for v0,v1 in [(-4.76,-.09),(-.09,4.765)]:
            bar3((u,roof_h(v0)-.09,v0),(u,roof_h(v1)-.09,v1),.135,'tin2')
    cube(.773,6.129,-.09,7.04,.387,.72,'wood')
    for x in [-2.602,-1.27,.07,1.43,2.77,4.13]:
        for z in [-.48,.29]:
            if z>0:louvers(x,z,6.189,1.195,.259,mode)
            else:
                cube(x,6.188,z,1.195,.258,.055,'ink')
                if near:
                    for i in range(4):cube(x,6.087+i*.065,z-.032,1.185,.033,.051,'beam')
    for a,b in [(-.76,-.08),(-.08,.62)]:
        monitor(-3.44,4.93,a,b,'tin')
    cube(.756,6.597,-.07,8.355,.085,.155,'tin2')
    # Asymmetric canopied sorting counter, adjacent stacks and walkable side of porch.
    defs=[(-6.53,3.459,3.001),(-2.50,3.459,3.001),(-2.875,3.158,4.784),(-6.336,3.158,4.784)]
    surface(defs,.136,'tin2')
    for j in range(17 if master else 8 if near else 4):
        v=(j+.5)/(17 if master else 8 if near else 4)
        bar3((-6.53+4.03*v,3.47,3.001),(-6.336+3.461*v,3.167,4.784),.032,'tin2')
    cube(-4.62,3.108,4.775,3.53,.145,.16,'beam')
    for u in [-6.19,-3.006]:
        cube(u,1.787,4.66,.199,2.54,.236,'beam')
        cube(u,.357,4.66,.414,.506,.413,'rock')
        bar3((u,2.30,4.66),(u,3.082,3.79),.143,'beam')
        bar3((u,2.36,4.67),(u+(.62 if u<-5 else -.63),3.10,4.67),.127,'beam')
    cube(-5.18,.549,4.129,1.92,.91,.72,'raw')
    cube(-5.18,1.038,4.129,2.05,.117,.876,'beam')
    if near:
        for i in range(12 if master else 7):
            u=-6.097+(i+.5)*1.86/(12 if master else 7)
            cube(u,.548,4.51,.055,.84,.038,'crate2')
    for y in [.43,1.28,2.15]:
        cube(-4.74,y,3.27,2.86,.113,.525,'beam')
        bale(-5.17,y+.173,3.32,1.01,.234,.51,'canvas' if y>1 else 'sack',10 if master else 6 if near else 4)
        cargo_case(-3.87,3.306,.608,.451,.398,y+.053,1 if y==1.28 else 0,mode,rng)
    for u in [-6.11,-3.34]:cube(u,1.37,3.24,.106,2.48,.38,'beam')
    cargo_case(-.62,-3.0,1.05,1.05,.68,.112,2,mode,rng)
    cargo_case(5.02,-1.03,1.05,1.07,.68,.112,1,mode,rng)
    cargo_case(5.24,-2.07,1.05,1.07,.62,.112,2,mode,rng)
    cargo_case(5.12,-1.83,.87,.81,.52,.761,1,mode,rng)
    for i in range(4 if near else 2):
        for j in range(3 if near else 2):
            bale(4.86-(j*.085), .258+j*(.276 if near else .455),-3.56+i*(.283 if near else .435),1.66,.265 if near else .42,.28 if near else .427,'sack' if (i+j)%3 else 'canvas',12 if master else 6 if near else 4)
    # Visible wood joists with occasional hardware under the roof.
    for x in [-5.57,-3.0,-.55,1.93,4.42,6.13]:
        for v0,v1 in [(-4.43,-.08),(-.08,4.50)]:
            bar3((x,roof_h(v0)-.269,v0),(x,roof_h(v1)-.269,v1),.162,'wood')
    for u,v in [(-2.715,.45),(4.05,-3.47)]:
        cube(u,1.992,v,.263,3.76,.221,'beam')
        bar3((u,3.01,v),(u+(.79 if u<0 else -.79),3.89,v),.181,'beam')
        cube(u,.242,v,.339,.26,.337,'rock')
    if master:
        for j in range(43):
            x=-6.24+(j+.5)*12.46/43
            for y in [.789,2.695]:
                cylinder(x,y,-4.56,.022,8,.024,'iron','Z')
            cylinder(x,4.034,4.510,.020,8,.027,'iron','Z')
    me=bpy.data.meshes.new('Western Reserve Depot | rail doors and ridge vent')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Material metres');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k];nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            if k in ('wood','olive','grey','door','raw','crate'):a,b=(y if nx>ny else x),z
            else:a,b=(x,y) if nz>.65 else (y,z) if nx>ny else (x,z)
            q=1.66 if k in ('rock','tan','pale','darkstone','mortar','floor') else 2.33
            uv.data[j].uv=(a/q,b/q)
        if k in ('sack','canvas'):p.use_smooth=True
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_WesternReserveDepot_'+mode,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'weststock-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('weststock.glb' if level=='lod0' else 'weststock-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'weststock.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=350,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((1,-11,5.1),1450,(1,.94,.86),8,(1,1.1,1.8)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(-14,-30,11.9));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=17.7;aim(cam,(-.15,0,3.1))
    s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.adaptive_threshold=.032;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'weststock-render.png');bpy.ops.render.render(write_still=True)
