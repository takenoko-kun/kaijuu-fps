"""East Edge Family House, based on its individual GPT Image reference.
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
 'mortar':('#918477',.96,0,'stone'),'field':('#81786d',.97,0,'stone'),
 'quartz':('#b0a396',.97,0,'stone'),'flint':('#746f65',.98,0,'stone'),
 'tread':('#a69983',.95,0,'stone'),'grout':('#716050',.98,0,'stone'),
 'blue':('#657783',.96,0,'wood'),'paleBlue':('#7b878b',.96,0,'wood'),
 'shadeBlue':('#515f68',.96,0,'wood'),'door':('#425d70',.95,0,'wood'),
 'rough':('#8b6b4c',.95,0,'wood'),'frame':('#665343',.95,0,'wood'),
 'rim':('#ac845b',.95,0,'wood'),'dark':('#473c33',.95,0,'wood'),
 'slate':('#4f5157',.96,0,'roof'),'slateL':('#616169',.96,0,'roof'),
 'slateM':('#545c63',.96,0,'roof'),'slateS':('#51515b',.96,0,'roof'),
 'tin':('#726b65',.83,.28,'metal'),'copper':('#997458',.72,.47,'metal'),
 'iron':('#544c44',.86,.37,'metal'),'amber':('#ae7649',.56,.03,'plain'),
 'warm':('#db9653',.71,0,'glow'),'dim':('#766050',.76,.09,'plain'),
 'ochre':('#a56b41',.97,0,'canvas'),'stitch':('#8e6043',.96,0,'canvas'),
 'wool':('#aaa090',.99,0,'weave'),'log':('#b68c62',.98,0,'wood'),
 'clay':('#9b725b',.96,0,'clay'),'soil':('#635545',.98,0,'soil'),
 'frond':('#66844d',.98,0,'canvas'),'frondS':('#475f4a',.98,0,'canvas')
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
    S=128; rng=random.Random('Pioneer East Edge Family House '+k);px=array('f')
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

def side(profile,x0,x1,mat):
    n=len(profile)
    mesh([(x,y,z) for x in (x0,x1) for z,y in profile],
         [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)

def fieldstones(a,b,rowY,span,mode,axis,seed):
    rng=random.Random(seed)
    h=.332
    u=a
    while u<b-.16:
        w=min(b-u,rng.uniform(.38,.94 if mode=='master' else 1.26))
        if w<.19:break
        x0=u+.026;x1=u+w-.025;u+=w
        y0=rowY+rng.uniform(-.025,.026);y1=y0+h-rng.uniform(.045,.095)
        r=min((x1-x0)*.24,.107);q=h*rng.uniform(.12,.23)
        p=[(x0+r,y0),(x1-r*.71,y0+q*.13),(x1,y0+q),(x1-r*.29,y1-q*.69),
           (x1-r*1.26,y1),(x0+r*.84,y1-q*.31),(x0,y1-q*1.29),(x0+r*.22,y0+q*.75)]
        mat=rng.choice(('field','field','field','quartz','quartz','flint'))
        d=rng.uniform(.038,.106)
        if mode=='master':
            if axis=='x':plate(p,span-.046,span+d,mat)
            else:side(p,span-.06,span+d,mat)
        else:
            # Fieldstone perimeter joins the mortar plane; buried back faces removed.
            s=[(x,y,span+.008) if axis=='x' else (span+.008,y,x) for x,y in p]
            center=((x0+x1)*.5,(y0+y1)*.5)
            s.append((*center,span+d) if axis=='x' else (span+d,center[1],center[0]))
            mesh(s,[(i,(i+1)%8,8) for i in range(8)],mat)

def front_window(x,y,z,w,h,mode,turn=False,sign=1,lights=True):
    def box(u,v,d,sx,sy,sz,m):
        if turn:cube(z+sign*d,v,x+u,sz,sy,sx,m)
        else:cube(x+u,v,z+sign*d,sx,sy,sz,m)
    box(0,y,.014,w+.20,h+.19,.185,'frame')
    box(0,y,.114,w-.17,h-.16,.045,'dim')
    n=3 if w>1.55 else 2
    if lights:
        for i in range(n):
            d=(i+.5-n/2)*(w-.22)/n
            for j,c in enumerate(('amber','warm','dim')):
                box(d,y+(j-1)*(h-.16)/3,.142,(w-.23)/n-.052,(h-.17)/3-.042,.014,c if (i+j)%4!=0 else 'amber')
    for i in range(n+1):
        u=(i-n/2)*(w-.16)/n
        box(u,y,.180,.058,h-.06,.057,'rim')
    for j in (-.5,-.165,.165,.5):box(0,y+j*(h-.13),.179,w-.13,.051,.06,'rough')
    box(0,y-h*.53,.172,w+.24,.13,.31,'rim')
    box(0,y+h*.53,.121,w+.27,.12,.26,'frame')
    if mode!='far':
        for u in (-w*.42,w*.41):
            box(u,y,.163,.105,h-.16,.045,'rough')

def roof(z0,y0,z1,y1,mode,shade,seed):
    rng=random.Random(seed)
    rows=22 if mode=='master' else 9 if mode=='lod0' else 2
    cols=31 if mode=='master' else 16 if mode=='lod0' else 3
    for j in range(rows):
        a=j/rows;b=(j+1.015)/rows
        za=z0+(z1-z0)*a;zb=z0+(z1-z0)*b
        ya=y0+(y1-y0)*a;yb=y0+(y1-y0)*b
        for i in range(cols+1):
            left=-4.32;right=6.38;step=(right-left)/cols
            x0=max(left,left+(i-(j%2)*.48)*step);x1=min(right,left+(i+1-(j%2)*.48)*step)-.012
            if x1-x0<.055:continue
            lift=rng.uniform(-.012,.024)
            pts=[(x0,ya+lift,za),(x1,ya+lift,za),(x1,yb+lift+.015,zb),(x0,yb+lift+.015,zb)]
            k=rng.choice(shade)
            if mode=='master':surface(pts,.118,k)
            else:mesh(pts,[(0,1,2,3)],k)  # underlying continuous weatherproof sheathing retained

def tapered_pot(x,y,z,r,h,n,material):
    bands=[(.0,.66),(.12,.80),(.44,1),(.78,.91),(.88,.74),(1,.82),(.94,.71)]
    verts=[(x+cos(2*pi*i/n)*r*q,y+v*h,z+sin(2*pi*i/n)*r*q) for v,q in bands for i in range(n)]
    mesh(verts,[tuple(range(n-1,-1,-1))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(bands)-1) for i in range(n)],material)
    cylinder(x,y+h*.925,z,r*.72,n,.028,'soil')
def plant(x,y,z,r,mode,seed):
    rng=random.Random(seed)
    for i in range(25 if mode=='master' else 12 if mode=='lod0' else 4):
        a=rng.uniform(0,2*pi);d=rng.uniform(.15,r);v=rng.uniform(.17,.51)*r*2.2
        nx,nz=cos(a),sin(a);ww=rng.uniform(.036,.083)
        p0=(x,y,z);p1=(x+nx*d*.64,y+v*.69,z+nz*d*.64)
        mesh([p0,(p1[0]-nz*ww,p1[1]-.025,p1[2]+nx*ww),
              (x+nx*d,y+v,z+nz*d),p1,(p1[0]+nz*ww,p1[1]-.022,p1[2]-nx*ww)],[(0,1,3),(1,2,3),(0,3,4),(2,4,3)],
              'frond' if i%2 else 'frondS')

def jacket(x,y,z,mode):
    # Hanging work jacket. Narrow shoulders widen at the sleeves, folds droop.
    n=11 if mode=='master' else 7 if mode=='lod0' else 3
    levels=[(0,.21),(-.20,.37),(-.51,.31),(-.83,.34),(-1.02,.41)]
    verts=[]
    for j,(dy,half) in enumerate(levels):
        for i in range(n+1):
            t=i/n
            verts.append((x+(t*2-1)*half+.025*sin(j),y+dy+.034*sin(8*t+2*j),
                         z+.055+.115*sin(t*pi)+.041*sin((t*5+j*.076)*2*pi)))
    mesh(verts,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(len(levels)-1) for i in range(n)],'ochre')
    for sg in (-1,1):
        plate([(x+sg*.25,y-.22),(x+sg*.34,y-.22),(x+sg*.58,y-.93),(x+sg*.35,y-.97),(x+sg*.19,y-.54)],z+.051,z+.179,'stitch')
    if mode!='far':bar3((x-.08,y-.06,z+.201),(x+.015,y-.99,z+.202),.024,'stitch')

def build(mode):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    detail=mode!='far'
    master=mode=='master'
    seal=-3.98
    # The roof's ridge is off-centre. The long street face shelters the
    # complete stone porch; the rear slope is shorter, visibly steeper.
    cube(1.05,.58,-1.315,10.05,1.22,8.47,'mortar')
    side([(-5.55,1.175),(2.92,1.175),(2.92,4.36),(-3.72,7.02),(-5.55,4.91)],seal,6.075,'blue')
    cube(-5.115,.54,-1.30,2.355,1.126,6.48,'mortar')
    side([(-4.54,1.060),(1.94,1.060),(1.94,3.21),(-4.54,4.48)],-6.29,-3.95,'shadeBlue')
    # Stone treads and an uninterrupted floor under the front roofline.
    treads=[(.983,6.032,10.22,.47,.101),(.983,5.577,10.27,.493,.184),(.983,5.133,10.32,.446,.264),(.981,3.92,10.39,2.02,.344)]
    # The full-width approach and porch share edges; floor comes up to wall.
    for i,(u,v,w,d,top) in enumerate(treads):
        cube(u,top*.5-.011,v,w,top+.022,d,'tread')
        if detail:
            r=random.Random(1338+i)
            z0=v-d*.5; rows=4 if i==3 and master else 2 if i==3 else 1
            cols=17 if master else 9
            ww=w/cols
            for j in range(rows):
                for k in range(cols):
                    tx=u-w*.5+ww*(k+.5)
                    tz=z0+d/rows*(j+.5)
                    cube(tx,top-.031+r.uniform(-.012,.007),tz,ww-r.uniform(.014,.036),.069,d/rows-.019,r.choice(('tread','tread','tread','grout','quartz')))
    if detail:
        for j in range(4):
            fieldstones(-3.97,6.06,j*.273+(.055 if j%2==0 else .024),2.926,mode,'x',723+j)
            fieldstones(-5.55,2.924,j*.273+.031,6.063,mode,'z',225+j)
        if master:
            for j in range(4):fieldstones(-6.28,-4.01,j*.251+.032,1.946,mode,'x',152+j)
    # Real board-and-batten siding with full boards beneath window details.
    for s in (-1,1):
        xx=seal if s<0 else 6.075
        n=41 if master else 20 if detail else 6
        for i in range(n):
            z=-5.50+i*8.35/(n-1)
            top=4.91+(z+5.55)*(7.02-4.91)/1.83 if z<-3.72 else 7.02-(z+3.72)*(7.02-4.36)/6.64
            cube(xx+s*.027,(top+1.24)*.5,z,.091,top-1.24,.052 if detail else .08,'paleBlue' if i%4==0 else 'shadeBlue')
        cube(xx+s*.052,1.191,-1.305,.133,.137,8.51,'frame')
    for z,sg,yTop in [(2.927,1,4.32),(-5.55,-1,4.76)]:
        n=38 if master else 18 if detail else 4
        for i in range(n):
            x=-3.9+i*9.87/(n-1)
            cube(x,(yTop+1.24)*.5,z+sg*.018,.066,yTop-1.24,.077,'paleBlue' if i%5==0 else 'shadeBlue')
        cube(1.05,1.196,z+sg*.046,10.08,.135,.131,'frame')
    for x in (-3.91,6.01):
        for z in (-5.49,2.89):
            top=4.47 if z>0 else 4.87
            cube(x,1.23+(top-1.23)*.5,z,.185,top-1.23,.185,'frame')
    for x,y,z,w,h,rot,sgn in [
        (-1.784,2.295,3.010,2.43,1.26,False,1),(4.71,2.232,3.009,1.48,1.36,False,1),
        (.81,2.375,6.087,1.25,1.39,True,1),(-2.423,4.53,6.084,1.60,1.45,True,1),
        (-3.86,2.288,6.087,1.18,1.36,True,1),(-5.271,2.232,1.95,1.04,1.11,False,1),
        (3.24,2.365,-5.55,1.57,1.18,False,-1)]:
        front_window(x,y,z,w,h,mode,rot,sgn)
    # A closed recessed blue door, with a contrasting top rail and wrought latch.
    dx=1.54
    cube(dx,1.71,3.055,1.75,2.72,.205,'frame')
    cube(dx,1.67,3.183,1.442,2.542,.086,'door')
    for rail in (-.73,.62):
        cube(dx,1.67+rail,3.232,1.32,.095,.075,'shadeBlue')
    if detail:
        for i in range(6):
            cube(dx+(i-2.5)*.213,1.68,3.236,.025,2.40,.039,'shadeBlue')
    cube(dx,3.036,3.224,1.84,.192,.295,'rough')
    cube(dx,.389,3.283,1.57,.11,.303,'frame')
    cube(dx+.504,1.57,3.264,.12,.21,.049,'iron')
    cylinder(dx+.499,1.58,3.331,.049,10,.087,'copper','Z')
    # Porch structure; stone piers visibly meet the tread, braced posts meet fascia.
    for x in (-3.965,-.84,3.061,5.984):
        cube(x,.556,4.720,.475,.429,.518,'mortar')
        cube(x,.746,4.720,.520,.111,.552,'quartz')
        cube(x,2.029,4.720,.235,2.569,.235,'rough')
        for sg in (-1,1):
            if x+sg*.48 < -4.05 or x+sg*.48 > 6.06:continue
            bar3((x,.96+1.59,4.72),(x+sg*.63,3.226,4.72),.141,'rough')
    cube(1.017,3.348,4.72,10.24,.229,.274,'frame')
    for x in [-4.14+i*10.14/(13 if detail else 5) for i in range(14 if detail else 6)]:
        bar3((x,3.28,5.42),(x,4.39,2.76),.106,'frame')
    def rafter(x,a,b,ya,yb,k):bar3((x,ya,a),(x,yb,b),.163,k)
    for x in (-4.315,6.365):
        rafter(x,5.39,-3.73,3.304,7.038,'rough')
        rafter(x,-3.73,-5.91,7.04,4.746,'frame')
    side([(5.41,3.35),(-3.73,7.09),(-5.93,4.79),(-5.93,4.655),(-3.73,6.958),(5.41,3.217)],-4.32,6.38,'frame')
    roof(5.43,3.40,-3.73,7.15,mode,['slate','slate','slateL','slateM','slateS'],802)
    roof(-5.94,4.82,-3.73,7.15,mode,['slate','slate','slateS','slateM'],821)
    cube(1.029,7.194,-3.73,10.76,.109,.205,'slateM')
    cube(1.023,3.321,5.44,10.77,.150,.127,'tin')
    # Distinct small left annex: worn standing-seam tin and working downspout.
    for i in range(10 if detail else 4):
        x=-6.55+i*(2.66/(10 if detail else 4));x1=x+(2.66/(10 if detail else 4))-.021
        surface([(x,3.190,2.205),(x1,3.190,2.205),(x1,4.613,-4.688),(x,4.613,-4.688)],.123,'tin' if i%4 else 'copper')
        if detail:bar3((x,3.212,2.209),(x,4.642,-4.691),.034,'iron')
    cube(-5.225,3.13,2.205,2.75,.182,.15,'rough')
    for a,b in [((-5.941,3.102,2.265),(-5.941,2.88,2.37)),
                ((-5.941,2.88,2.37),(-5.941,2.746,2.439)),
                ((-5.941,2.746,2.439),(-5.941,1.240,2.439)),
                ((-5.941,1.240,2.439),(-5.835,1.16,2.514))]:
        bar3(a,b,.101,'iron')
    # Embedded chimney and low, weathered copper hood.
    cube(4.48,7.20,-2.19,.93,2.20,.94,'mortar')
    if detail:
        for j in range(5):
            fieldstones(4.012,4.953,6.81+j*.294,-1.717,mode,'x',702+j)
            fieldstones(-2.649,-1.722,6.82+j*.293,4.938,mode,'z',435+j)
    cube(4.48,8.206,-2.19,1.132,.125,1.093,'field')
    p=[(-.53,-.50),(.53,-.50),(.53,.50),(-.53,.50)]
    mesh([(4.48+a*k,y,-2.19+b*k) for k,y in [(1,8.269),(.64,8.605)] for a,b in p],
         [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'copper')
    cube(4.48,8.654,-2.19,.85,.089,.82,'copper')
    # Furnish the covered sides, leaving a broad open approach to the door.
    bx,bz=4.737,3.566
    for u in (-.72,.72):
        cube(bx+u,.605,bz,.199,.523,.525,'frame')
    for j in range(3):cube(bx,.875,bz+(j-1)*.181,2.32,.115,.171,'rough')
    cube(bx,1.145,bz-.268,2.32,.241,.137,'rim')
    if detail:
        for i in range(9 if master else 5):
            a=4.73+i*(.42/(9 if master else 5))
            surface([(a,.941,3.47),(a+.071,.941,3.47),(a+.068,.930,3.822),(a,.93,3.822)],.028,'wool')
            plate([(a,.94),(a+.07,.94),(a+.063,.65),(a,.666+.02*cos(i))],3.819,3.854,'wool')
    cube(3.006,2.493,3.083,.802,.129,.119,'frame')
    for x in (2.754,3.174,3.340):cylinder(x,2.505,3.182,.037,7,.118,'rough','Z')
    jacket(3.23,2.528,3.187,mode)
    # Barrel, split wood, and two planted pots. Cookhouse side stays unoccupied.
    cylinder(-5.81,.511,2.56,.414,14 if detail else 8,.955,'frame')
    cylinder(-5.81,.545,2.56,.471,14 if detail else 8,.684,'rough')
    for y in (.153,.408,.751,.929):
        cylinder(-5.81,y,2.56,.475 if y in (.408,.751) else .429,14 if detail else 8,.058,'iron',inside=.404)
    cylinder(-5.81,1.006,2.56,.406,14 if detail else 8,.055,'frame')
    cube(-2.63,.441,3.657,1.75,.164,.640,'rough')
    for j in range(4 if detail else 2):
        for i in range(6-j if detail else 3-j):
            r=.128 if detail else .173
            x=-3.301+i*(.251 if detail else .42)+j*.119
            y=.533+r+j*(.218 if detail else .309)
            cylinder(x,y,3.681,r,7,.49,'frame','Z')
            cylinder(x,y,3.932,r*.91,7,.026,'log','Z')
    for x,z,h,r in [(-.238,3.769,.593,.282),(-.721,3.644,.414,.229)]:
        tapered_pot(x,.347,z,r,h,18 if master else 12 if detail else 7,'clay')
        plant(x,.347+h*.97,z,r*1.65,mode,int(abs(x)*100))
    me=bpy.data.meshes.new('East Edge House geometry '+mode)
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
            a,b=(x,y) if nz>.65 or k.startswith('slate') else (y,z) if nx>ny else (x,z)
            q=2.65 if k in ('field','quartz','flint','mortar','tread','grout') else 2.75
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    ob=bpy.data.objects.new('Pioneer_East_Edge_House_'+mode,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'eastrow-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('eastrow.glb' if level=='lod0' else 'eastrow-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'eastrow.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=350,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((3,-10,4.4),1200,(1,.94,.84),9,(0,1.2,1.65)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(13.6,-27.5,11.0));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=19.75;aim(cam,(.02,-.20,3.72))
    s.render.engine='CYCLES';s.cycles.samples=72;s.cycles.adaptive_threshold=.020;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'eastrow-render.png');bpy.ops.render.render(write_still=True)
