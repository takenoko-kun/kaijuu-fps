"""Stone-arcade clinic from the dedicated GPT Image design, +Z front, metre scale.
Run: blender -b -t 6 -P tools/town/clinic.py -- OUTPUT_DIR [--render]
Master preserves individual solid furnishings and architectural detail by material.
"""
import bpy, bmesh, math, random, sys, json
from array import array
from pathlib import Path
from mathutils import Vector
from math import pi,sin,cos
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
dest.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
palette={
 'lime':('#bbaf8f',.93,0,'plaster'), 'ashlar':('#c4b89c',.89,0,'stone'),
 'block':('#93866a',.91,0,'stone'), 'repair':('#a19a80',.95,0,'plaster'),
 'edge':('#83735a',.91,0,'stone'), 'stone_floor':('#aa9c83',.95,0,'stone'),
 'zinc':('#495b54',.79,.24,'zinc'), 'roof_patch':('#596258',.86,.20,'zinc'),
 'seam':('#3e4b44',.78,.31,'zinc'), 'wood':('#645744',.93,0,'wood'),
 'shutter':('#66715d',.9,0,'wood'), 'linen':('#c8b88b',.94,0,'fabric'),
 'sign':('#d4c7a4',.95,0,'wood'), 'plaque':('#45625c',.8,.22,'zinc'), 'coil':('#9c8b62',.94,0,'fabric'),
 'glass':('#393f34',.45,.05,'glass'), 'iron':('#49463a',.83,.33,'iron'),
 'bottle':('#6e806b',.38,.14,'glass'), 'amber':('#e5af70',.45,0,'light'),
 'bandage':('#ccbf9e',.97,0,'fabric'),
}
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def material(k):
    h,r,m,kind=palette[k];raw=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    mat=bpy.data.materials.new(k);mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    mat.diffuse_color=(*map(lin,raw),1);bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['Metallic'].default_value=m;bs.inputs['Roughness'].default_value=r
    if kind=='light':
        bs.inputs['Emission Color'].default_value=mat.diffuse_color
        bs.inputs['Emission Strength'].default_value=1.12
    if kind in ('light','glass','iron'):return mat
    S=128;rng=random.Random('frontier clinic '+k)
    im=bpy.data.images.new(k+' | embedded',width=S,height=S,alpha=False);px=array('f')
    for v in range(S):
      for u in range(S):
        a,b=u/S,v/S
        n=.063*sin((a*3+b+sin(b*2*pi)*.23)*2*pi)*cos(b*6*pi)+.04*sin((b*4-a*3)*2*pi)+rng.uniform(-.035,.035)
        if kind=='stone':
            row=int(4*b);col=int(3*a+(row%2)*.5)
            ux=(3*a+(row%2)*.5)%1;vy=(4*b)%1
            n+=.112*sin(row*4.7+col*3.1)-.30*(ux<.035 or vy<.044)
        if kind=='plaster':
            vein=sin(a*28*pi+b*15*pi+3*sin(b*8*pi))*sin(b*12*pi)
            n+=.085*vein-.085*(vein>.83)-.07*(b<.23)*sin(a*8*pi)
        if kind=='wood':
            n+=.13*sin((a*17+sin(b*6*pi)*.25)*2*pi)-.078*((a*16)%1<.14)
        if kind=='fabric':n+=.041*sin(a*2*pi*24)*sin(b*2*pi*21)
        if kind=='zinc':n+=.05*cos(a*2*pi*19)+.081*sin(a*11*pi+b*8*pi)-.035*(b<.17)
        px.extend((*[max(.02,min(.98,x*(1+n))) for x in raw],1))
    im.pixels.foreach_set(px);im.pack()
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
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
def plank(a,b,width,deep,m):
    x1,y1,z=a;x2,y2,_=b
    cube((x1+x2)/2,(y1+y2)/2,z,math.hypot(x2-x1,y2-y1),width,deep,m,math.atan2(y2-y1,x2-x1))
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

def window(x,y,z,w,h,side,close):
    def c(u,v,a,b,ht,dep,m):
        if side=='front':cube(x+u,y+a,z+v,b,ht,dep,m)
        if side=='back':cube(x+u,y+a,z-v,b,ht,dep,m)
        if side=='right':cube(x+v,y+a,z+u,dep,ht,b,m)
        if side=='left':cube(x-v,y+a,z+u,dep,ht,b,m)
    c(0,.06,0,w+.29,h+.28,.15,'ashlar')
    c(0,.159,0,w,h,.073,'wood')
    c(0,.202,.016,w-.171,h-.188,.05,'glass')
    c(0,.272,-h*.5,w+.47,.14,.39,'edge')
    c(0,.240,0,.09,h,.062,'wood')
    c(0,.239,.26,w,.085,.068,'wood')
    if close:
        for u in (-w*.23,w*.23):c(u,.238,0,.047,h,.071,'wood')
        for s in (-1,1):
            c(s*(w*.63+.03),.149,.024,w*.29,h+.02,.14,'shutter')
            for v in (-h*.28,h*.25):c(s*(w*.63+.03),.24,v,w*.27,.066,.057,'wood')

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    close=level!='lod1'; master=level=='master'
    # Floor, main masonry rooms and an actually open 2.6 m vestibule behind the central arch.
    cube(0,.02,0,23.0,.08,15.96,'stone_floor')
    cube(0,2.30,-2.23,23,4.54,11.54,'lime')
    for a,b in [(-11.5,-.37),(2.82,11.5)]:cube((a+b)/2,2.29,4.77,b-a,4.56,2.46,'lime')
    cube(0,6.696,-.105,23.035,4.431,15.81,'lime')
    # Slightly taller string course seals the wall junction without coplanar faces.
    for x in (-11.52,11.52):cube(x,4.51,-.96,.15,.21,14.02,'edge')
    cube(0,4.51,-8.03,23.2,.21,.15,'edge')
    for x in (-11.45,11.45):cube(x,.37,-.98,.28,.69,14.03,'block')
    cube(0,.34,-8.023,23.2,.64,.22,'block')
    for x,w in [(-5.94,11.18),(7.15,8.66)]:cube(x,.37,6.06,w,.65,.29,'block')
    # Arcade reads as a separate shadowed storey, balcony spanning three arches.
    cube(-2.67,.082,7.145,16.9,.116,2.33,'stone_floor')
    cube(-2.67,4.61,7.11,16.97,.37,2.61,'ashlar')
    cube(-2.67,4.41,8.48,17.05,.20,.24,'edge')
    spring,r,front=2.43,2.18,8.28
    for center in (-8.03,-3.40,1.23):
      steps=18 if master else 10 if close else 6
      # Single low-cost solid arch core; no disconnected open seams.
      angles=[j*pi/steps for j in range(steps+1)]
      core=[(center+rad*cos(a),spring+rad*sin(a),z) for z in (front-.47,front+.073)
         for rad in (r+.035,r+.32) for a in angles]
      k=len(angles)
      ff=[]
      for j in range(steps):
        a,b,c,d=j,j+1,j+k+1,j+k
        ff.extend([(a,b,c,d),(a+2*k,d+2*k,c+2*k,b+2*k),(a,a+2*k,b+2*k,b),(d,c,c+2*k,d+2*k)])
      for a,b in [(0,k),(k-1,2*k-1)]:ff.append((a,b,b+2*k,a+2*k))
      mesh(core,ff,'block')
      for j in range(steps):
        low=(j+.035)*pi/steps;high=(j+1-.035)*pi/steps
        outer=r+(.38 if j!=steps//2 else .51)
        p=[(center+r*cos(low),spring+r*sin(low)),(center+outer*cos(low),spring+outer*sin(low)),
           (center+outer*cos(high),spring+outer*sin(high)),(center+r*cos(high),spring+r*sin(high))]
        plate(p,front-.49,front+.20,'ashlar' if j%5 else 'block')
      # Spandrels close the gap between voussoirs and balcony slab. At centre leave arch visibly open.
      outer=r+.38
      for j in range(steps):
        x0=center+outer*cos((j+1)*pi/steps);x1=center+outer*cos(j*pi/steps)
        y0=spring+outer*sin((j+1)*pi/steps);y1=spring+outer*sin(j*pi/steps)
        if max(y0,y1)<4.78:
            plate([(x0,y0),(x1,y1),(x1,4.80),(x0,4.80)],front-.41,front-.19,'lime')
    for x in (-10.60,-5.72,-1.08,3.80):
        cube(x,1.26,8.15,.59,2.28,.90,'ashlar')
        cube(x,.16,8.19,.80,.30,1.02,'block')
        cube(x,2.39,8.16,.77,.19,1.01,'edge')
        if close:
          for j in range(4 if not master else 8):
            cube(x+(j%2-.5)*.066,.44+(j+.5)*1.79/(4 if not master else 8),8.608,.55,.018,.025,'edge')
    # Broad central step and threshold; small heights without invisible blockers.
    cube(1.23,.04,8.70,3.45,.10,.77,'ashlar')
    cube(1.23,.082,8.47,3.22,.14,.70,'ashlar')
    cube(1.23,.119,8.21,3.04,.18,.67,'ashlar')
    cube(1.23,.099,5.75,3.15,.16,.85,'stone_floor')
    for x in (-.40,2.85):cube(x,1.70,5.96,.28,3.4,.31,'wood')
    cube(1.23,3.31,5.96,3.47,.26,.29,'wood')
    # Shutters, rails, and roof carried by corbels. The rear stair tower breaks the roofline.
    for x in (-7.0,-.04,7.13):window(x,6.24,7.83,2.12,2.42,'front',close)
    for x in (-7.99,-3.42,7.62):window(x,2.16,6.02,1.52,1.73,'front',close)
    for x in (-7.5,0,6.9):window(x,6.41,-8.02,1.39,1.63,'back',master)
    for s in (-1,1):
      for z in (-5.48,-.56,4.39):
        window(s*11.5,2.51,z,1.31,1.59,'right' if s>0 else 'left',master)
        window(s*11.5,6.40,z,1.35,1.83,'right' if s>0 else 'left',master)
    for y in (4.82,5.97):cube(-2.67,y,8.39,16.89,.148,.18,'wood')
    for x in (-10.89,-6.71,-2.61,1.49,5.65):cube(x,5.36,8.39,.22,1.31,.27,'wood')
    for i in range(39 if master else 26 if close else 13):
        t=(i+.47)/(39 if master else 26 if close else 13)
        cube(-11.06+16.71*t,5.41,8.405,.09,1.05,.10,'wood')
    y=8.87; peak=11.64;x=11.98;zz=8.38;sx=5.68
    facets=[
      [(-x,y,zz),(x,y,zz),(sx,peak,0),(-sx,peak,0)],
      [(x,y,-zz),(-x,y,-zz),(-sx,peak,0),(sx,peak,0)],
      [(x,y,zz),(x,y,-zz),(sx,peak,0)],
      [(-x,y,-zz),(-x,y,zz),(-sx,peak,0)]
    ]
    for i,f in enumerate(facets):
        surface(f,.16,'zinc' if i%3 else 'roof_patch')
        for j in range(29 if master else (12 if i<2 else 8) if close else 4):
            t=(j+.5)/(29 if master else (12 if i<2 else 8) if close else 4)
            a=tuple((1-t)*a+t*b for a,b in zip(f[0],f[1]))
            c=tuple((1-t)*a+t*b for a,b in zip(f[-1],f[2]))
            bar3((a[0],a[1]+.035,a[2]),(c[0],c[1]+.036,c[2]),.064 if close else .095,'seam')
        bar3(f[0],f[1],.20,'seam')
    for u in (-1,1):
      for v in (-1,1):bar3((u*x,y,v*zz),(u*sx,peak,0),.14,'seam')
    cube(0,peak+.016,0,sx*2+.13,.16,.24,'seam')
    for z in (-8.09,8.05):
        for i in range(15 if master else 9 if close else 5):
            cube(-10.68+21.36*i/(14 if master else 8 if close else 4),8.67,z,.20,.49,.55,'wood')
    for xx,zz2 in [(-11.58,7.97),(11.64,7.79),(11.64,-7.71)]:
        cylinder(xx,4.42,zz2,.081,10 if close else 6,8.75,'seam')
        if close:
          for yy in (.8,4.36,7.6):cylinder(xx,yy,zz2,.116,8,.065,'iron')
    cube(7.96,9.21,-5.66,3.47,6.32,3.36,'lime')
    cube(7.96,12.48,-5.66,3.76,.25,3.65,'ashlar')
    cube(7.96,12.653,-5.66,3.45,.11,3.26,'edge')
    for a in (6.29,9.63):cube(a,12.79,-5.66,.19,.36,3.49,'ashlar')
    for z in (-7.34,-3.98):cube(7.96,12.79,z,3.53,.36,.20,'ashlar')
    window(7.96,11.41,-3.97,1.02,.83,'front',False)
    for j in range(5 if close else 3):cube(7.96,11.10+j*(.145 if close else .246),-3.70,1.06,.071,.087,'wood')
    cylinder(-2.95,11.55,-.38,.34,10 if close else 6,.62,'seam')
    cylinder(-2.95,11.89,-.38,.51,12 if close else 6,.10,'seam')
    # Worn teal enamel and an ivory bandage roll, not a real-world emblem.
    cube(1.23,4.95,8.687,3.76,1.36,.148,'plaque')
    for x in (-.55,3.00):cube(x,4.95,8.771,.067,1.32,.052,'edge')
    for y in (4.31,5.60):cube(1.23,y,8.771,3.62,.058,.052,'edge')
    plate([(.63,5.25),(.80,5.37),(2.32,4.78),(2.17,4.43),(.62,4.99)],8.793,8.845,'bandage')
    cylinder(.65,5.12,8.86,.34,15 if close else 8,.17,'bandage',axis='Z')
    for radius in (.173,.263) if close else (.185,):
        cylinder(.65,5.12,8.953,radius,14 if close else 8,.029,'coil',axis='Z',inside=radius-.037)
    for x in (-.44,2.88):
        for y in (4.43,5.47):
            cylinder(x,y,8.803,.050,8 if close else 5,.021,'iron',axis='Z')
    for x in (-.19,2.65):cube(x,5.06,8.598,.16,1.72,.14,'iron')
    for x in (-.93,3.77):
        cube(x,2.97,8.56,.13,.46,.14,'iron')
        cube(x,2.97,8.81,.125,.115,.48,'iron')
        cylinder(x,2.68,8.99,.188,8 if close else 6,.34,'amber')
        for yy in (2.488,2.854):cylinder(x,yy,8.99,.231,8 if close else 6,.091,'iron')
        if close:
          for k in range(4):
            a=k*pi/2;bar3((x+.15*cos(a),2.52,8.99+.15*sin(a)),(x+.145*cos(a),2.87,8.99+.145*sin(a)),.046,'iron')
    # Canvas waiting shelter, its slack changes from the wall to the outer oak posts.
    xs=[4.87+(11.12-4.87)*j/(15 if close else 6) for j in range(16 if close else 7)]
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        ya=3.82-.48*sin(pi*i/(len(xs)-1));yb=3.82-.48*sin(pi*(i+1)/(len(xs)-1))
        surface([(a,4.08,6.25),(b,4.08,6.25),(b,yb-.09,7.72),(a,ya-.09,7.72)],.045,'linen')
        surface([(a,ya-.09,7.72),(b,yb-.09,7.72),(b,yb,9.08),(a,ya,9.08)],.04,'linen')
        bar3((a,ya-.04,9.09),(b,yb-.04,9.09),.068,'bandage')
    for x in (4.90,11.10):
        cube(x,1.94,8.98,.18,3.88,.18,'wood')
        bar3((x,3.08,8.98),(x,3.84,8.13),.12,'wood')
    def bench(x,z,w):
        for a in (x-w*.35,x+w*.35):
            cube(a,.36,z,.16,.71,.66,'wood')
            cube(a,.63,z-.28,.14,1.23,.16,'wood')
        for i in range(4 if close else 2):cube(x,.55,z-.25+i*(.158 if close else .31),w,.084,.133 if close else .29,'wood')
        for y in (.88,1.14):cube(x,y,z-.33,w,.17,.115,'wood')
    bench(-8.08,6.72,2.98);bench(8.18,6.87,3.32)
    # Medical crates and supplies behind recessed porch, not in the walkable door.
    for x,z,w in [(-4.35,6.72,1.05),(-3.3,6.68,.91),(2.12,4.27,.60)]:
        h=.56+w*.49;cube(x,h/2,z,w,h,.83,'wood')
        for y in (.17,h-.16):cube(x,y,z+.431,w+.045,.138,.096,'shutter')
        bar3((x-w*.42,.26,z+.478),(x+w*.42,h-.22,z+.478),.12,'sign')
    cube(1.16,1.28,3.63,3.47,.19,.48,'wood')
    for i in range(8 if close else 4):
        x=-.12+i*(.34 if close else .68);z=3.78+(i%2)*.06;r=.081+(i%3)*.024
        cylinder(x,1.48,z,r,8 if close else 5,.28,'bottle')
        cylinder(x,1.64,z,r*.53,7 if close else 5,.10,'bottle')
        cylinder(x,1.707,z,r*.60,7 if close else 5,.061,'wood')
    if close:
      # Real small exposed masonry repairs, no outline overlay or huge repeated brick panels.
      rng=random.Random(73)
      for side in ('front','back','left','right'):
        for patch in range(14 if master else 4):
          u=rng.uniform(-8.5,9.3) if side in ('front','back') else rng.uniform(-6.7,5.2)
          y0=rng.uniform(.7,7.85)
          for j in range(11 if master else 3):
            w=rng.uniform(.27,.79);yy=y0+(j%3)*.23;xx=u+rng.uniform(-.55,.55)
            if side=='front' and (yy<5.15 or abs(yy-6.23)<=1.29 and min(abs(xx-a) for a in (-7.0,-.04,7.13))<1.64):continue
            if side=='front':cube(xx,yy,7.823,w,.184,.048,'repair' if j%2 else 'ashlar')
            if side=='back':cube(xx,yy,-8.036,w,.184,.048,'repair' if j%2 else 'ashlar')
            if side in ('left','right'):cube((-1 if side=='left' else 1)*11.515,yy,xx,.059,.184,w,'repair' if j%2 else 'ashlar')
      if master:
        # Rivets, hewn foundation returns, rope knots and apron edge trim.
        for s in (-1,1):
          for j in range(54):
            z=-7.63+j*.285
            cylinder(s*11.981,8.87,z,.045,8,.045,'iron',axis='X')
          for j in range(45):
            z=-7.59+j*.335
            cube(s*11.632,.45,z,.062,.223,.26,'ashlar')
        for i in range(42):
            x=-11.34+.54*i
            cylinder(x,8.87,8.418,.042,8,.036,'iron',axis='Z')
        for x in (-10.60,-5.72,-1.08,3.80):
          for j in range(27):
            y=.34+j*.075
            cube(x+.245*sin(j*8.21),y,8.616,.14,.027,.026,'repair')
    me=bpy.data.meshes.new('Clinic | individually modelled masonry')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='UV metre projection');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
      k=mids[i];p.material_index=ids[k]
      nx,ny,nz=map(abs,p.normal)
      for j in p.loop_indices:
        x,y,z=me.vertices[me.loops[j].vertex_index].co
        a,b=(x,y) if nz>.46 else (y,z) if nx>ny else (x,z)
        s=2.16 if k in ('ashlar','block','stone_floor','edge') else 3.28 if k in ('zinc','roof_patch') else 2.72
        uv.data[j].uv=(a/s,b/s)
    me.calc_loop_triangles()
    ob=bpy.data.objects.new('Pioneer_Clinic_'+level,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob)
    print(level,n,flush=True);summary[level]=n
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'clinic-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('clinic.glb' if level=='lod0' else 'clinic-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='AUTO')
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')

if '--render' in sys.argv:
    def aim(ob,point):ob.rotation_euler=(Vector(point)-ob.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'clinic.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.049))
    m=bpy.data.materials.new('warm stone study floor');m.diffuse_color=(.24,.225,.189,1)
    bpy.context.object.data.materials.append(m)
    for pos,power,c,size,target in [
       ((-15,-23,30),17600,(1,.89,.76),20,(0,0,4)),
       ((21,-9,16),9600,(.76,.86,1),19,(0,0,4)),
       ((9,18,22),11400,(1,.86,.66),12,(0,0,6)),
       ((1.22,-6.45,3.02),210,(1,.67,.38),1.7,(1.23,-3.8,1.2))]:
        bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object
        o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,target)
    s.world=bpy.data.worlds.new('Mild daylight');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.48,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.63
    bpy.ops.object.camera_add(location=(16,-40,15));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=34.8;aim(cam,(.28,-.08,5.28))
    s.render.engine='CYCLES';s.cycles.samples=38;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.render.resolution_x=1220;s.render.resolution_y=790;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'clinic-render.png');bpy.ops.render.render(write_still=True)
