"""West General Store from its own GPT Image sheet.
Run in Blender with output folder and optional --render. Game: metres, Y up, +Z front.
The same architecture is kept across three detail levels. No online texture dependency.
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
 'plaster':('#c7b491',.95,0,'plaster'),'joint':('#857969',.94,0,'plaster'),
 'stone':('#8b8276',.96,0,'stone'),'stone2':('#746d64',.96,0,'stone'),
 'cedar':('#745643',.94,0,'wood'),'frame':('#544033',.92,0,'wood'),
 'counter':('#866147',.90,0,'wood'),'plank':('#a17a59',.93,0,'wood'),
 'inside':('#5a4d3d',.94,0,'wood'),'floor':('#928372',.94,0,'stone'),
 'slate':('#53616e',.91,.08,'roof'),'slate2':('#65717a',.91,.08,'roof'),
 'slate3':('#46525e',.91,.07,'roof'),'ridge':('#747b81',.84,.19,'roof'),
 'marine':('#34566e',.84,.24,'metal'),'marine2':('#456680',.81,.30,'metal'),
 'sign':('#315369',.88,.01,'plain'),'brass':('#9d763d',.58,.56,'metal'),
 'iron':('#493f32',.86,.35,'metal'),'light':('#ffd380',.37,.07,'glow'),
 'cream':('#c9baa3',.39,.02,'clay'),'gray':('#919286',.59,.03,'clay'),
 'ochre':('#ad8461',.55,.02,'clay'),'wick':('#584430',.86,0,'plain'),
 'oil':('#79632f',.44,.08,'plain'),'reed':('#ba9761',.92,0,'canvas'),
 'reed2':('#94734a',.91,0,'canvas'),'bristle':('#b69560',.94,0,'wood')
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
    S=128; rng=random.Random('West General Store '+k);px=array('f')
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


def painted_sign():
    # Durable wayfinding; the symbols are painted directly on blue wooden planks.
    jug=[(.127,.23),(.112,.31),(.119,.48),(.151,.61),(.163,.72),(.151,.76),(.151,.815),
         (.215,.815),(.215,.77),(.204,.72),(.217,.59),(.246,.48),(.249,.33),(.233,.23)]
    broom=[(.425,.31),(.484,.52),(.491,.59),(.518,.565),(.511,.48),(.541,.284),(.523,.23),(.506,.27),
           (.500,.209),(.477,.246),(.463,.202),(.445,.244),(.429,.222),(.407,.264)]
    basket=[(.695,.50),(.856,.50),(.838,.235),(.715,.235)]
    def inside(p,x,y):
        hit=False; a,b=p[-1]
        for c,d in p:
            if (d>y)!=(b>y) and x<(a-c)*(y-d)/(b-d)+c: hit=not hit
            a,b=c,d
        return hit
    def dist_line(x,y,a,b,c,d):
        t=min(1,max(0,((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)))
        return math.hypot((x-a-t*(c-a))*2.7,y-b-t*(d-b))
    w,h=256,96; rng=random.Random(832); rgba=array('f')
    im=bpy.data.images.new('West shop | jug, brush and basket paint',width=w,height=h,alpha=False)
    for j in range(h):
      for i in range(w):
        x,y=(i+.5)/w,(j+.5)/h
        jugp=inside(jug,x,y) or (x>.213 and abs(math.hypot((x-.218)*3.2,(y-.635)*1.20)-.119)<.028)
        brooms=inside(broom,x,y) or dist_line(x,y,.505,.495,.540,.799)<.036
        baskets=inside(basket,x,y) or (.687<x<.867 and .473<y<.546) or (y>.535 and abs(math.hypot((x-.775)*3.3,(y-.515)*1.03)-.208)<.022)
        baskets=baskets and not(.247<y<.487 and ((y*17)%1<.17 or ((x*49+.5*int(y*17))%1<.11)))
        plank=(y*5)%1
        n=.06*sin(250*y+sin(22*x)*2)+.085*cos(12*y+3*x)+rng.uniform(-.035,.035)-.18*(plank<.036)
        freckles=rng.random()<.022 or (min(y,1-y)<.043 and sin(180*x)>0.92)
        base=(.204,.324,.417)
        color=(.83,.742,.571) if (jugp or brooms or baskets) and not freckles else (.403,.338,.264) if freckles else base
        rgba.extend((*[max(.02,min(.95,c*(1+n))) for c in color],1))
    im.pixels.foreach_set(rgba);im.pack();mat=MAT['sign'];n=mat.node_tree.nodes.new('ShaderNodeTexImage')
    n.image=im;n.extension='EXTEND';mat.node_tree.links.new(n.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
painted_sign()

def pottery(x,y,z,r,h,m,n,jug=False):
    profiles=[(0,.72),(.12,.94),(.36,1),(.63,.93),(.81,.63),(.93,.56),(1,.65)] if jug else [(0,.70),(.14,.92),(.48,1),(.76,.96),(.92,.79),(1,.83)]
    p=[(x+r*s*cos(2*pi*i/n),y+h*t,z+r*s*sin(2*pi*i/n)) for t,s in profiles for i in range(n)]
    f=[tuple(reversed(range(n))),tuple((len(profiles)-1)*n+i for i in range(n))]+[
      (k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(profiles)-1) for i in range(n)]
    mesh(p,f,m)
    cylinder(x,y+h*.994,z,r*.48,n,.027,'wick')
    if jug:
        q=[(x+r*.53,y+h*.82,z),(x+r*1.03,y+h*.89,z),(x+r*1.24,y+h*.78,z),
           (x+r*1.27,y+h*.58,z),(x+r*.97,y+h*.40,z)]
        for a,b in zip(q,q[1:]):bar3(a,b,r*.128,m)

def reed_basket(x,y,z,r,h,m,n,high=False):
    ds=(.80,1,1.04,1.00)
    t=(0,.6,.91,1)
    p=[(x+r*ds[j]*cos(2*pi*i/n),y+h*t[j],z+r*.75*ds[j]*sin(2*pi*i/n)) for j in range(4) for i in range(n)]
    f=[tuple(reversed(range(n)))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]
    mesh(p,f,m)
    for i in range(n):
        j=(i+1)%n
        bar3(p[3*n+i],p[3*n+j],.043,'reed2')
        if high:bar3(p[i],p[2*n+i],.022,'reed2')
    for zz in [z-.14,z+.14] if high else [z]:
        q=[(x+.94*r*cos(pi*i/8),y+h+.63*r*sin(pi*i/8),zz) for i in range(9)]
        for a,b in zip(q,q[1:]):bar3(a,b,.037,'reed')
    cylinder(x,y+.035,z,r*.68,n,.045,'reed2')

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=level=='master';close=level!='lod1';rng=random.Random(129031)
    def wall(x0,x1,z0,z1,top=4.67):
        cube((x0+x1)/2,.49,(z0+z1)/2,x1-x0,.99,z1-z0,'stone')
        cube((x0+x1)/2,(top+.94)/2,(z0+z1)/2,x1-x0,top-.94,z1-z0,'plaster')
    # Continuous load-bearing walls, a separate left display and an unobstructed right entrance.
    wall(-6.98,-6.53,-5.96,5.81);wall(6.53,6.98,-5.96,5.81)
    wall(-6.53,6.53,-5.95,-5.46)
    wall(-6.53,-5.80,5.26,5.82)
    wall(1.25,2.27,5.22,5.82)
    wall(5.19,6.53,5.22,5.82)
    cube(-.22,4.21,5.50,12.65,.91,.54,'plaster')
    cube(-.12,.020,.23,13.20,.106,11.60,'floor')
    cube(3.74,.055,5.63,2.92,.11,1.16,'floor')
    cube(4.46,1.83,1.38,4.12,3.60,.25,'plaster')
    cube(1.72,1.85,3.18,.24,3.63,3.91,'inside')
    for x in [-6.54,-5.78,1.29,2.28,5.18,6.54]:
        if x in [2.28,5.18]:cube(x,1.88,5.75,.18,3.57,.25,'frame')
        else:
            cube(x,2.78,5.76,.32,3.86,.32,'frame')
            cube(x,.49,5.75,.51,.98,.46,'stone2')
    for x in [-6.87,6.87]:
        cube(x,2.73,-5.74,.31,3.93,.33,'frame')
        cube(x,2.73,5.47,.32,3.93,.34,'cedar')
        cube(x,4.42,-.29,.235,.20,11.85,'frame')
        for zz in [-3.00,.99]:
            cube(x+math.copysign(.14,x),2.68,zz,.24,1.68,1.34,'frame')
            cube(x+math.copysign(.27,x),2.68,zz,.13,1.52,1.20,'cedar')
            for yy in [2.05,3.18]:cube(x+math.copysign(.36,x),yy,zz,.085,.091,1.28,'iron')
            if close:
                for j in range(6 if master else 4):cube(x+math.copysign(.36,x),2.68,zz-.48+.245*j,.033,1.52,.024,'plank')
                for yy in [2.20,3.08]:cube(x+math.copysign(.41,x),yy,zz+.49,.041,.095,.17,'brass')
    cube(3.72,3.62,5.75,3.21,.22,.29,'frame')
    cube(-.19,4.58,5.81,13.07,.29,.36,'frame')
    cube(-.04,4.43,-5.88,13.65,.24,.27,'cedar')
    if close:
        for i in range(16 if master else 10):
            u=-6.61+i*(13.22/(15 if master else 9))
            if not(2.27<u<5.19) and not(-5.80<u<1.25):
                cube(u,.28,5.87,.53,.32,.12,'stone2')
        for x in [-6.99,6.99]:
            for i in range(14 if master else 8):
                z=-5.66+i*11.3/(13 if master else 7)
                cube(x,.31 if i%2 else .60,z,.105,.26,.67,'stone2')
    # One broad gable. The front and back climb to the same longitudinal ridge.
    peak,rz=7.02,-.57
    def ry(z):return peak-(z-rz)*.369 if z>=rz else peak+(z-rz)*.405
    for x in [-6.98,6.98]:
        a=x-math.copysign(.18,x);b=x+math.copysign(.035,x)
        pts=[(u,y,z) for u in (a,b) for y,z in ((4.59,-6.10),(6.99,rz),(4.59,6.10))]
        mesh(pts,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'plaster')
        zz=6.11
        for t in [-6.10,zz]:bar3((x,ry(t)-.12,t),(x,peak-.13,rz),.18,'cedar')
        bar3((x,4.69,zz),(x,4.69,-6.07),.22,'frame')
        bar3((x,4.68,rz),(x,peak-.15,rz),.22,'frame')
        if close:
            for z in [-3.85,3.27]:bar3((x,4.74,z),(x,5.95,rz),.134,'cedar')
    for zs,ze in [(-6.32,rz),(rz,6.32)]:
        surface([(-7.35,ry(zs),zs),(7.35,ry(zs),zs),(7.35,ry(ze),ze),(-7.35,ry(ze),ze)],.15,'slate3')
        rows=13 if master else 7 if close else 3
        cols=24 if master else 10 if close else 3
        for j in range(rows):
            za=zs+j*(ze-zs)/rows;zb=za+(ze-zs)*.976/rows
            for i in range(cols):
                q=14.65/cols
                xa=max(-7.31,-7.30+i*q-(j%2)*q*.46)
                xb=min(7.31,-7.30+(i+1)*q+(0 if i==cols-1 else -(j%2)*q*.46)-.025)
                if xb-xa<.12:continue
                offset=.038+rng.uniform(-.011,.013)
                surface([(xa,ry(za)+offset,za),(xb,ry(za)+offset,za),(xb,ry(zb)+offset,zb),(xa,ry(zb)+offset,zb)],
                        .042,['slate','slate','slate2','slate3'][rng.randrange(4)])
        for x in [-7.37,7.37]:
            bar3((x,ry(zs)-.115,zs),(x,ry(ze)-.115,ze),.20,'frame')
    cube(0,peak+.085,rz,14.91,.126,.38,'ridge')
    for z in [-6.31,6.31]:cube(0,ry(z)-.13,z,14.94,.22,.20,'frame')
    if close:
        for i in range(15 if master else 9):
            x=-6.84+13.68*i/(14 if master else 8)
            for z in [-6.18,6.18]:cube(x,ry(z)-.205,z,.162,.14,.41,'cedar')
    # Chimney, full stone flue and small raised iron weather cap.
    cube(-4.85,7.00,-1.83,1.22,2.74,1.15,'stone')
    cube(-4.85,8.39,-1.83,1.43,.18,1.38,'stone2')
    cube(-4.85,8.51,-1.83,1.04,.06,.96,'iron')
    cube(-4.85,8.95,-1.83,1.03,.10,.92,'iron')
    for sx in [-.34,.34]:
        for sz in [-.31,.31]:cube(-4.85+sx,8.73,-1.83+sz,.068,.37,.068,'iron')
    if close:
        for j in range(7 if master else 5):
            y=6.61+j*(1.68/(6 if master else 4))
            for i in range(3):
                cube(-5.22+i*.38,y,-1.23,.36,.23,.092,'stone2' if (i+j)%3==0 else 'stone')
    # One rigid marine corrugated awning, braced under the eaves; blue thematic sign.
    xa,xb,za,zb=-6.54,5.86,5.55,6.83
    aw=lambda z:3.89-(z-za)*.262
    surface([(xa,aw(za),za),(xb,aw(za),za),(xb,aw(zb),zb),(xa,aw(zb),zb)],.072,'marine')
    if close:
        n=78 if master else 38
        for i in range(n):
            x=xa+(i+.5)*(xb-xa)/n
            bar3((x,aw(za)+.019,za),(x,aw(zb)+.019,zb),.058 if master else .075,
                 'marine2' if i%4 else 'marine')
    cube(-.34,aw(zb)-.01,zb,12.45,.091,.086,'marine2')
    for x in [-6.32,1.33,5.68]:
        bar3((x,3.02,5.68),(x,aw(zb)-.063,zb-.085),.165,'cedar')
        bar3((x,3.83,5.65),(x,aw(zb)-.061,zb-.063),.183,'frame')
    # The placard is in front of (not intersecting) the roof fascia.
    for x in [-3.15,4.77]:
        bar3((x,4.18,5.79),(x,4.18,6.47),.137,'frame')
        bar3((x,4.65,5.82),(x,4.65,6.49),.146,'frame')
    cube(.84,4.36,6.525,8.52,1.22,.185,'frame')
    cube(.84,4.36,6.635,8.22,1.04,.048,'sign')
    for x in [-3.22,4.90]:
        for y in [3.94,4.79]:cylinder(x,y,6.662,.045,7 if close else 5,.027,'brass','Z')
    # Front counter and the bays behind it; all dense visual props stay left of the door.
    cube(-2.27,.62,5.31,6.96,1.21,.75,'frame')
    cube(-2.27,1.22,5.36,7.06,.15,.88,'counter')
    cube(-2.27,.16,5.74,6.96,.19,.19,'cedar')
    for j in range(19 if master else 12 if close else 5):
        n=19 if master else 12 if close else 5
        xx=-5.62+j*(6.7/(n-1))
        cube(xx,.66,5.702,6.61/n,.92,.078,'plank' if j%4==2 else 'counter')
    cube(-2.31,1.78,3.14,6.97,3.54,.23,'inside')
    for x in [-5.79,-3.52,-1.16,1.21]:
        cube(x,1.78,3.63,.16,3.54,.88,'frame')
    for y in [.23,1.28,2.10,2.99,3.53]:cube(-2.28,y,3.62,7.08,.115,.89,'counter')
    for i,(x,z,h,r,k) in enumerate([
        (-5.25,5.31,.52,.24,'ochre'),(-4.67,5.31,.66,.30,'cream'),(-3.99,5.31,.58,.27,'gray'),
        (-3.35,5.39,.39,.19,'ochre'),(-2.78,5.38,.34,.13,'oil'),(-2.46,5.37,.43,.134,'oil'),
        (-2.14,5.37,.39,.12,'oil'),(-5.38,3.78,.41,.18,'gray'),(-4.85,3.80,.49,.19,'cream'),
        (-4.33,3.82,.53,.19,'ochre'),(-.81,3.80,.52,.22,'ochre'),(.04,3.76,.41,.18,'gray')]):
        if not close and i not in [0,1,2,4,7,8,10]:continue
        y=1.295 if z>5 else 2.16
        pottery(x,y,z,r,h,k,12 if master else 8 if close else 6,jug=i in [0,3,10])
    for x,y,z,r,h in [(.05,1.294,5.28,.54,.36),(-1.88,3.055,3.73,.49,.33),(-2.83,3.055,3.71,.48,.32)]:
        reed_basket(x,y,z,r,h,'reed',12 if master else 8 if close else 6,master)
    pottery(-1.38,1.295,5.32,.20,.32,'ochre',10 if close else 6)
    for i in range(7 if close else 3):
        x=-1.51+i*.041;z=5.30+.105*sin(i);xx=x+(i-3)*.060;top=1.72+.082*(i%3)
        bar3((x,1.45,z),(xx,top,z+.034),.025,'reed2')
        bar3((xx,top-.032,z+.032),(xx+(i-3)*.023,top+.024,z+.037),.082,'bristle')
    if master:
        for i in range(19):
            xx=-5.55+i*.345
            for y in [.44,.96]:cylinder(xx,y,5.76,.027,7,.031,'iron','Z')
        for i in range(18):
            x=-5.60+i*.36
            cube(x,3.42,5.927,.023,rng.uniform(.075,.36),.017,'cedar')
    # The one lamp, recognizable without making the storefront an equipment stall.
    cube(5.82,2.92,5.89,.34,.39,.12,'iron')
    bar3((5.82,3.27,5.91),(5.82,3.28,6.23),.047,'brass')
    bar3((5.82,3.28,6.23),(5.82,3.09,6.23),.047,'brass')
    cube(5.82,2.90,6.23,.32,.11,.28,'iron')
    cube(5.82,2.51,6.23,.235,.085,.226,'brass')
    cube(5.82,2.69,6.23,.19,.30,.18,'light')
    for dx in [-.113,.113]:
        for dz in [-.11,.11]:
            bar3((5.82+dx,2.53,6.23+dz),(5.82+dx*1.26,2.88,6.23+dz*1.26),.035,'brass')
    me=bpy.data.meshes.new('West General Store | stone, slate and shaded trade bay')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Metres and painted signs'); ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k];nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            if k=='sign':uv.data[j].uv=((x-.84)/8.22+.5,(z-4.36)/1.04+.5)
            else:
                a,b=(x,y) if nz>.65 or k.startswith('slate') else (y,z) if nx>ny else (x,z)
                q=2.78 if k=='plaster' else 1.57 if k.startswith('stone') else 2.26
                uv.data[j].uv=(a/q,b/q)
        if k in ['gray','cream','ochre','oil'] and p.area<.08:p.use_smooth=True
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_WestGeneralStore_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'storewest-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('storewest.glb' if level=='lod0' else 'storewest-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'storewest.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((2,-13,5.3),530,(1,.94,.81),8,(3,-5,1.5)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(15,-29,10.5));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=20.5;aim(cam,(.19,-.42,4.17))
    s.render.engine='CYCLES';s.cycles.samples=80;s.cycles.adaptive_threshold=.032;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=980;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'storewest-render.png');bpy.ops.render.render(write_still=True)
