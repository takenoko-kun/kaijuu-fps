"""Expedition outfitter based on the individual GPT Image design.
Blender export: +Z front, Y up, metres, origin at footprint centre.
Geometry LODs are independently simplified; GLBs embed all textures.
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
 'foot':('#a48c72',.96,0,'stone'),'stone':('#baaa91',.96,0,'stone'),
 'wood':('#705039',.95,0,'wood'),'darkwood':('#4b3528',.96,0,'wood'),
 'trim':('#8d6548',.94,0,'wood'),'warmwood':('#906a4a',.95,0,'wood'),
 'roof':('#674b3e',.82,.25,'roof'),'rust':('#785442',.9,.21,'roof'),
 'patina':('#6c6259',.86,.35,'roof'),'iron':('#463a2f',.83,.37,'metal'),
 'olive':('#776b3e',.95,0,'canvas'),'olive2':('#807448',.95,0,'canvas'),
 'pack':('#79754a',.93,0,'canvas'),'pack2':('#948455',.93,0,'canvas'),
 'linen':('#bea887',.93,0,'canvas'),'rope':('#b19363',.91,0,'canvas'),
 'strap':('#5d4932',.92,0,'plain'),'brass':('#ba8b55',.68,.57,'plain'),
 'glass':('#526167',.47,.12,'plain'),'shade':('#33302a',.96,0,'plain'),
 'plaque':('#bd9467',.94,0,'plain')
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
    S=128; rng=random.Random('Pioneer outfitter '+k);px=array('f')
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

def plaque():
    # Dark painted rucksack silhouette, baked into the rectangular wooden sign.
    paths=[[(.30,.28),(.25,.32),(.27,.68),(.32,.74),(.69,.74),(.75,.68),(.75,.32),(.69,.28),(.30,.28)],
      [(.39,.73),(.39,.83),(.44,.87),(.57,.87),(.62,.83),(.62,.73)],
      [(.27,.63),(.34,.56),(.66,.56),(.73,.63)],
      [(.37,.71),(.38,.31)],[(.62,.71),(.61,.32)],[(.38,.45),(.62,.45)],
      [(.43,.31),(.43,.43),(.58,.43),(.58,.31)],
      [(.27,.52),(.21,.51),(.20,.33),(.26,.32)],[(.74,.51),(.80,.51),(.81,.33),(.75,.31)],
      [(.39,.51),(.42,.52)],[(.60,.52),(.62,.51)]]
    S=128;rgba=array('f');im=bpy.data.images.new('Rucksack | hand painted',width=S,height=S,alpha=False);rng=random.Random(23)
    segs=[]
    for ps in paths:
        for (a,b),(c,d) in zip(ps,ps[1:]):segs.append((a,b,c-a,d-b,(c-a)**2+(d-b)**2))
    for j in range(S):
      for i in range(S):
        x,y=(i+.5)/S,(j+.5)/S
        def d2(s):
            a,b,c,d,ll=s; t=min(1,max(0,((x-a)*c+(y-b)*d)/ll))
            return (x-a-t*c)**2+(y-b-t*d)**2
        q=max(0,min(1,(.024-math.sqrt(min(d2(s) for s in segs)))*200))
        grain=.044*sin(y*139+cos(x*7))+.032*sin(y*29*pi)+rng.uniform(-.025,.025)-.07*((y*5)%1<.03)
        rgba.extend((*[max(.02,(1-q)*c*(1+grain)+q*p) for c,p in zip((.74,.58,.40),(.20,.13,.07))],1))
    im.pixels.foreach_set(rgba);im.pack()
    mat=MAT['plaque'];tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    tex.extension='EXTEND';mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
plaque()

def stone_course(x0,x1,z,y,n,dep,seed):
    rng=random.Random(seed);t=(x1-x0)/n
    for j in range(n):
        xx=x0+(j+.5)*t+rng.uniform(-.024,.024)
        cube(xx,y+rng.uniform(-.025,.025),z,t-.025,.265,dep+rng.uniform(-.034,.034),'stone' if j%3!=0 else 'foot')
def sack(x,y,z,w,h,d,key):
    # Five chamfered contour bands; roofline and gussets keep the pack identifiable.
    ring=[(-.72,-1),(.72,-1),(1,-.71),(1,.69),(.72,1),(-.73,1),(-1,.69),(-1,-.71)]
    pts=[(x+i*w*a/2,y+off*h,z+j*d*b/2) for off,a,b in [(-.5,.81,.79),(-.39,1,1),(.32,.96,.93),(.5,.72,.77)] for i,j in ring]
    ff=[tuple(reversed(range(8))),tuple(range(24,32))]+[(8*k+i,8*k+(i+1)%8,8*(k+1)+(i+1)%8,8*(k+1)+i) for k in range(3) for i in range(8)]
    mesh(pts,ff,key)
def coil(x,y,z,R,thickness,k,seg,cross=5):
    p=[(x+(R+thickness*cos(2*pi*j/cross))*cos(2*pi*i/seg),
        y+(R+thickness*cos(2*pi*j/cross))*sin(2*pi*i/seg),
        z+thickness*sin(2*pi*j/cross)) for i in range(seg) for j in range(cross)]
    mesh(p,[(i*cross+j,((i+1)%seg)*cross+j,((i+1)%seg)*cross+(j+1)%cross,i*cross+(j+1)%cross) for i in range(seg) for j in range(cross)],k)
def window(x,y,z,sgn,close):
    cube(x,y,z,1.82,1.91,.17,'darkwood')
    cube(x,y,z+sgn*.098,1.53,1.62,.062,'glass')
    cube(x,y-.92,z+sgn*.18,1.98,.135,.25,'trim')
    for q in (-.25,.25):cube(x+q,y,z+sgn*.149,.055,1.6,.07,'trim')
    for q in (-.31,.29):cube(x,y+q,z+sgn*.146,1.53,.062,.067,'trim')
    if close:
        for v in (-.61,.62):cube(x+v,y+.53,z+sgn*.148,.16,.099,.045,'patina')

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=level=='master';close=level!='lod1'
    rng=random.Random(12106)
    # Windowed left room, separate back storage, a recessed walkthrough entry,
    # and a long open-front shelf rather than a row of generic crates.
    cube(-3.72,3.07,-.23,5.06,4.98,9.39,'wood')
    cube(1.04,2.84,-1.68,4.3,5.31,6.2,'wood')
    cube(4.69,2.84,-.45,3.32,5.32,8.46,'wood')
    cube(-3.72,.32,-.23,5.07,.64,9.39,'foot')
    cube(1.04,.28,-1.68,4.30,.56,6.20,'foot')
    cube(4.68,.29,-.45,3.35,.58,8.52,'foot')
    cube(.25,.050,5.02,12.22,.12,2.83,'foot')
    cube(.92,.101,2.96,3.98,.12,3.11,'darkwood')
    if close:
        for n in range(16 if master else 9):
            x=-5.60+(n+.5)*11.87/(16 if master else 9)
            cube(x,.114,5.04,11.82/(16 if master else 9)-.023,.075,2.67,'trim' if n%3==0 else 'wood')
    # Courses of irregular pale stone visible on the front and the side.
    if close:
        for row in range(2):
            stone_course(-6.29,-1.20,4.47,.132+row*.278,12 if master else 7,.26,row)
    for z in [-4.91,4.48]:
        sg=1 if z>0 else -1
        window(-4.63,2.07,z,sg,close)
        for x in [-6.18,-1.22]:cube(x,3.2,z+sg*.056,.21,5.18,.24,'darkwood')
        cube(-3.73,5.41,z+sg*.067,5.10,.23,.24,'darkwood')
        for x in [-6.17,-1.32]:
            bar3((x,5.42,z+sg*.041),(-3.72,8.13,z+sg*.041),.20,'trim')
            bar3((x*.63-3.72*.37,5.52,z+sg*.049),(-3.72,6.71,z+sg*.049),.16,'darkwood')
        cube(-3.72,6.58,z+sg*.065,.17,2.16,.193,'darkwood')
    for x,z,sg in [(4.77,-4.80,-1)]:
        window(x,2.37,z,sg,close)
        cube(x,4.89,z-.042,3.42,.20,.19,'darkwood')
    if close:
        for i in range(15 if master else 7):
            z=-4.63+.44*i
            cube(-6.274,2.78,z,.031,4.27,.044,'darkwood')
        for i in range(19 if master else 9):
            x=-6.12+i*(4.58/(18 if master else 8))
            cube(x,3.77,4.49,.028,2.48,.034,'warmwood')
    # Intersecting gabled roofs, with weathered standing seams and honest fascias.
    plate([(-6.33,5.30),(-3.72,8.47),(-1.10,5.30)],-5.06,4.59,'wood')
    nx=15 if master else 9 if close else 3
    for a,b in [(-6.67,-3.72),(-3.72,-.74)]:
        def gy(x):return 8.54-abs(x+3.72)*1.135
        for i in range(nx):
            z=-5.19+i*10.10/nx;q=z+10.1/nx
            surface([(a,gy(a),z),(b,gy(b),z),(b,gy(b),q),(a,gy(a),q)],.105,('rust','roof','roof','patina','roof')[i%5])
            if close:bar3((a,gy(a)+.03,z),(b,gy(b)+.024,z),.035,'patina')
        for z in [-5.22,4.94]:bar3((a,gy(a)-.027,z),(b,gy(b)-.027,z),.18,'darkwood')
    cube(-3.72,8.55,-.14,.27,.125,10.29,'rust')
    def ry(z):return 7.34-abs(z+.82)*(.399 if z>-.82 else .397)
    for za,zb in [(-5.21,-.82),(-.82,4.68)]:
        n=21 if master else 11 if close else 4
        for i in range(n):
            a=-1.53+i*8.19/n;b=a+8.19/n
            surface([(a,ry(za),za),(b,ry(za),za),(b,ry(zb),zb),(a,ry(zb),zb)],.128,['roof','rust','roof','roof','patina'][i%5])
            if close:bar3((a,ry(za)+.038,za),(a,ry(zb)+.027,zb),.048,'patina')
        for x in [-1.54,6.67]:bar3((x,ry(za)-.07,za),(x,ry(zb)-.07,zb),.23,'darkwood')
    plate([(6.24,5.13),(6.57,5.13),(6.57,5.26),(6.24,5.35)],-4.84,3.81,'wood')
    # Fill the roof's right and left end gables without covering the canopy.
    def main_end(x,d):
        p=[(q,y,z) for q in (x,x+d) for y,z in ((5.17,-5.02),(7.23,-.82),(5.17,4.53))]
        mesh(p,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'wood')
    main_end(6.20,.13);main_end(-1.52,.14)
    for v in [-5.18,4.69]:cube(2.59,ry(v)-.09,v,8.27,.23,.20,'darkwood')
    cube(2.56,7.35,-.82,8.36,.11,.26,'rust')
    cylinder(.82,7.33,-2.01,.175,8 if close else 6,1.45,'iron')
    cylinder(.82,8.08,-2.01,.256,8 if close else 6,.12,'patina')
    # Shoulder of the front canopy is high; sag and seams read from street level.
    x0,x1=-1.44,6.52;za,zb=4.28,6.60
    N=9 if master else 7 if close else 3
    sag=lambda t:5.16-.94*t-.19*sin(pi*t)
    for i in range(N):
        u=x0+i*(x1-x0)/N;v=x0+(i+1)*(x1-x0)/N
        for j in range(6 if master else 3):
            n=6 if master else 3;t=j/n;s=(j+1)/n
            def point(x,p):return (x,sag(p)-.06*sin(pi*(x-x0)/(x1-x0))*p,za+(zb-za)*p)
            surface([point(u,t),point(v,t),point(v,s),point(u,s)],.037,'olive' if i%3 else 'olive2')
        if close:bar3((u,4.216,zb+.018),(v,4.21,zb+.018),.053,'rope')
        if master:
            for j in range(4):
                t=j/4;s=(j+1)/4
                bar3((u,sag(t)+.026,za+(zb-za)*t),(u,sag(s)+.026,za+(zb-za)*s),.026,'rope')
    for u in [-1.26,2.00,6.32]:
        cube(u,.235,6.36,.61,.46,.57,'stone')
        cube(u,2.20,6.36,.28,3.75,.31,'wood')
        bar3((u,3.13,6.36),(u,4.38,5.43),.19,'darkwood')
    cube(2.54,4.087,6.36,7.91,.24,.24,'darkwood')
    # The door is a truly open recess; a shallow store alcove shows shelves.
    for u in [-1.09,1.82]:
        cube(u,2.02,4.48,.26,3.82,.29,'trim')
    cube(.37,3.78,4.48,3.19,.25,.26,'darkwood')
    cube(.37,2.08,1.50,3.07,3.90,.26,'darkwood')
    for yy in [.68,1.38,2.12,2.87]:cube(.26,yy,1.73,2.65,.11,.37,'wood')
    for j in range(6 if close else 3):
        z=1.85;y=.9+(j%3)*.69
        cube(-.53+j*.27,y,z,.22,.36,.24,'rope' if j%2 else 'darkwood')
    # Expedition goods: distinct rucksacks with straps, bedrolls, and iron-bound cases.
    cube(4.17,1.71,4.00,4.03,3.26,.14,'darkwood')
    for u in [2.18,5.33,6.12]:cube(u,1.75,4.63,.15,3.23,.91,'wood')
    for yy in [.23,1.35,2.29,3.32]:cube(4.16,yy,4.65,4.07,.13,1.22,'trim')
    for i in range(3):
        u=2.77+i*.85;zz=4.82;yy=2.80; m='pack2' if i==1 else 'pack'
        sack(u,yy,zz,.69,.88,.61,m)
        sack(u,2.60,zz+.272,.49,.43,.22,m)
        cube(u,3.045,zz+.311,.61,.125,.098,m)
        for j in [-.16,.16]:
            bar3((u+j,2.46,zz+.347),(u+j,3.109,zz+.341),.044,'strap')
            cube(u+j,2.65,zz+.382,.081,.079,.036,'brass')
        if close:
            for j in [-.31,.31]:sack(u+j,2.63,zz+.11,.16,.4,.29,m)
            for a,b in [((u-.17,3.21,zz+.03),(u-.12,3.33,zz+.03)),((u-.12,3.33,zz+.03),(u+.12,3.33,zz+.03)),((u+.12,3.33,zz+.03),(u+.17,3.21,zz+.03))]:bar3(a,b,.041,'strap')
    for i in range(4):
        u=2.66+i*.62;yy=1.72+(i%2)*.046;zz=4.61;rr=.24+(i%2)*.021
        cylinder(u,yy,zz,rr,10 if close else 6,.78,'linen','Z')
        if close:
            for j in [0,1]:coil(u,yy,zz+.40,.072+j*.092,.021,'rope',12,4)
        for dz in [-.24,.24]:cylinder(u,yy,zz+dz,rr+.012,10 if close else 6,.071,'strap','Z')
    for i in range(3):
        u=2.68+i*1.13;v=4.72;w=.90+i*.019
        cube(u,.69,v,w,.77,.73,'pack' if i%2 else 'warmwood')
        cube(u,1.048,v,w+.051,.14,.78,'darkwood')
        for yy in [.32,.99]:cube(u,yy,v+.015,w+.062,.095,.80,'iron')
        for du in [-.32,.32]:
            cube(u+du,.67,v+.399,.09,.68,.047,'iron')
            if close:cube(u+du,.91,v+.424,.125,.18,.078,'brass')
        cube(u,.72,v+.43,.22,.16,.047,'brass')
    for i in range(2 if close else 1):
        u=5.77+.34*i
        for jj in range(3 if master else 2 if close else 1):
            coil(u,2.76-.08*i,5.15+jj*.065,.178-jj*.028,.027,'rope',14 if close else 8)
        cube(u,3.02,5.14,.1,.13,.12,'iron')
    if master:
        # Bolt heads, imperfect plank ends, pitched roof fasteners and sewed hems.
        for u in [-1.26,2.00,6.32]:
            for y in [.77,1.12,3.12,3.63,3.91]:
                for dx in [-.064,.062]:cylinder(u+dx,y,6.52,.035,9,.035,'iron','Z')
        for i in range(68):
            u=-1.16+(i+.5)*7.60/68
            for j in [0,1]:
                bar3((u,4.226+j*.030,6.612),(u+.027,4.239+j*.030,6.615),.012,'rope')
        for i in range(15):
            u=-6.17+(i+.5)*4.97/15
            for yy in [.82,3.38,5.10]:cylinder(u,yy,4.49,.035,9,.037,'iron','Z')
    # Hanging rucksack sign uses a dedicated baked image, not an arbitrary label.
    cube(-2.75,3.09,4.87,1.54,1.64,.122,'darkwood')
    cube(-2.75,3.09,4.947,1.40,1.51,.044,'plaque')
    cube(-2.75,4.15,4.66,1.90,.115,.57,'iron')
    for u in [-3.24,-2.26]:
        bar3((u,4.14,4.93),(u,3.851,4.92),.043,'iron')
        if close:
            for y in [2.45,3.72]:cylinder(u,y,4.978,.034,6,.025,'brass','Z')
    if master:
        for i in range(35):
            x=rng.uniform(-6.0,-1.351);y=rng.uniform(.65,4.99)
            cube(x,y,4.50,.026,rng.uniform(.09,.28),.025,'darkwood')
        for i in range(30):
            x=rng.uniform(.2,6.59);z=rng.uniform(-5.05,4.38)
            cylinder(x,ry(z)+.038,z,.025,6,.045,'rust')
    me=bpy.data.meshes.new('Outfitter | gables, canvas and visible stocked porch')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Metre projection; dedicated sign UV');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k]
        nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            if k=='plaque':uv.data[j].uv=((x+2.75)/1.40+.5,(z-3.09)/1.51+.5)
            else:
                a,b=(x,y) if nz>.65 or k in ('roof','patina','rust','olive','olive2') else (y,z) if nx>ny else (x,z)
                q=2.35 if k in ('wood','trim','darkwood','warmwood','foot','stone') else 2.95
                uv.data[j].uv=(a/q,b/q)
        if k in ('rope','linen') and p.area<.13:p.use_smooth=True
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_Outfitter_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'outfit-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('outfit.glb' if level=='lod0' else 'outfit-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='AUTO')
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'outfit.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((2,-12,3.5),1210,(1,.94,.81),8,(3,-5,1.5)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(-12,-28,13.4));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=18.6;aim(cam,(.15,-.30,3.82))
    s.render.engine='CYCLES';s.cycles.samples=84;s.cycles.adaptive_threshold=.032;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=980;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'outfit-render.png');bpy.ops.render.render(write_still=True)
