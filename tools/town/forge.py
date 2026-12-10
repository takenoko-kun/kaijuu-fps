"""COLOSSUS HUNTER smithy: open work court, stepped timber shed and massive chimney.
Run: blender -b -t 6 -P tools/town/forge.py -- OUTPUT_DIR [--render]
All dimensions are metres; game +Z front and Y up.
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
 'sandstone':('#a18a6c',.93,0,'stone'),'rough':('#8c7964',.93,0,'stone'),
 'pillar':('#87705b',.91,0,'stone'),'soot':('#534638',.93,0,'stone'),
 'char':('#39322d',.94,0,'stone'),'apron':('#92856e',.95,0,'stone'),
 'brick':('#885941',.89,0,'brick'),'beam':('#62503b',.91,0,'wood'),
 'board':('#74624d',.93,0,'wood'),'log':('#ae8050',.93,0,'ends'),
 'edge':('#806246',.9,0,'wood'),'roof':('#8b5843',.83,.26,'zinc'),
 'tin':('#716f65',.83,.29,'zinc'),'iron':('#62605a',.7,.44,'metal'),
 'glass':('#33372f',.4,.04,'plain'),'orange':('#cb5d2a',.52,0,'glow'),
 'amber':('#f5af4d',.49,0,'glow'),'warm':('#e9be7d',.49,0,'glow')
}
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def material(k):
    h,r,m,kind=palette[k];raw=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    mat=bpy.data.materials.new(k);mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF');mat.diffuse_color=(*map(lin,raw),1)
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['Metallic'].default_value=m;bs.inputs['Roughness'].default_value=r
    if kind=='glow':
        bs.inputs['Emission Color'].default_value=mat.diffuse_color
        bs.inputs['Emission Strength'].default_value=1.05 if k=='orange' else 2.15
        return mat
    if kind=='plain':return mat
    S=128; rng=random.Random('Pioneer smithy '+k);px=array('f')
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
            n+=.175*sin(2*pi*(a*13+sin(b*7.1)*.31))-.13*((a*18)%1<.079)
        if kind=='ends':
            dx=a-.49;dy=b-.51;rr=math.hypot(dx,dy)
            n+=.12*sin(86*rr+sin(a*3*pi)*.28)-.18*(rr>.43)
        if kind=='zinc':
            n+=.128*cos(a*2*pi*12)-.15*((a*12)%1<.12)+.08*sin(b*6*pi)*sin(a*7*pi+1)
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

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=level=='master';close=level!='lod1'
    # Overall roof profile rises to the chimney instead of using a repeated house gable.
    cube(0,.015,.46,23.05,.105,16.2,'apron')
    cube(-8.765,1.45,-2.08,5.23,2.90,8.60,'rough')
    for xa,xb in [(-6.1,-1.55),(2.15,10.95)]:
        cube((xa+xb)/2,2.33,-2.08,xb-xa,4.66,8.60,'rough')
    cube(.30,2.35,-6.91,3.83,4.70,.42,'rough')
    # Open central entrance leads into the room to a rear wall; no teleporter or new service.
    for x in (-1.62,2.24):
        cube(x,2.18,2.21,.30,4.36,.42,'beam')
    cube(.28,4.36,2.26,4.10,.34,.44,'beam')
    xx0,xx1=-6.04,10.978;z0,z1=-7.32,2.48;lo,hi=4.58,10.26
    plate([(xx0,4.51),(xx1,4.51),(xx1,hi-.18),(xx0,lo)],z0,z1,'sandstone')
    cube(10.974,4.53,-1.95,.16,.20,8.47,'rough')
    roof0,roof1=-6.61,11.41
    def rh(x):return lo+.36+(hi-lo)*(x-xx0)/(xx1-xx0)
    rng=random.Random(8260)
    N=38 if master else 18 if close else 8
    for i in range(N):
        a=roof0+(roof1-roof0)*i/N;b=roof0+(roof1-roof0)*(i+1)/N
        zf=3.02+rng.choice([-.02,0,.03]) if close else 3.01
        zk=-7.61+rng.choice([-.04,0,.024]) if close else -7.61
        surface([(a,rh(a),zk),(b,rh(b),zk),(b,rh(b),zf),(a,rh(a),zf)],.13,'tin' if i%9 in (1,7) else 'roof')
        if close or i%2==0:bar3((b,rh(b)+.025,zk),(b,rh(b)+.025,zf),.071,'iron')
    for z in (3.01,-7.61):
        bar3((roof0,rh(roof0)-.15,z),(roof1,rh(roof1)-.15,z),.31,'beam')
        for j in range(15 if master else 8 if close else 4):
            x=-5.95+j*(16.56/(14 if master else 7 if close else 3))
            cube(x,rh(x)-.33,z-math.copysign(.16,z),.21,.36,.54,'beam')
    # Recessed multi-pane casement in the high sloped masonry front.
    cube(5.69,6.84,2.53,1.89,2.39,.17,'rough')
    cube(5.69,6.84,2.631,1.54,2.04,.135,'beam')
    cube(5.69,6.90,2.714,1.29,1.87,.081,'glass')
    for x in (5.04,5.69,6.34):cube(x,6.9,2.772,.105,1.91,.092,'board')
    for y in (6.02,6.58,7.15,7.79):cube(5.69,y,2.774,1.35,.087,.081,'board')
    cube(5.69,5.82,2.79,1.94,.12,.42,'pillar')
    # Tapered soot-streaked square stack with actual lip and hollow throat.
    cx,cz=9.14,2.26
    def dim(y):return 3.45-.106*max(0,y-1.75)
    N=22 if master else 14 if close else 7
    for j in range(N):
        a=3.80+8.55*j/N;b=3.80+8.55*(j+1)/N
        da=dim(a)/2;db=dim(b)/2
        verts2=[(cx+dx*rr,y,cz+dz*rr) for y,rr in [(a,da),(b-.007,db)]
            for dx,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        key='soot' if j/N>.16 else 'pillar'
        mesh(verts2,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],key)
    for q in (-1,1):
        cube(cx+q*1.16,12.55,cz,.54,.42,2.83,'sandstone')
        cube(cx,12.55,cz+q*1.16,1.86,.42,.55,'sandstone')
    cube(cx,12.10,cz,1.85,.075,1.89,'char')
    # Localised darker weathering along the vertical face, not painted bands.
    for j in range(20 if master else 9 if close else 4):
        y=5.85+j*5.3/(19 if master else 8 if close else 3)
        d=dim(y)
        cube(cx-.38+.145*sin(j*2.23),y,cz+d*.5+.021,.47+.17*sin(j*1.4),.36,.077,'char')
    for yy,zz in [(3.05,-3.38),(6.34,-3.40)]:
        cube(10.976,yy,zz,.14,1.63,1.44,'pillar')
        cube(11.062,yy,zz,.093,1.35,1.16,'beam')
        cube(11.123,yy,zz,.048,1.20,.96,'glass')
        for d in (-.32,0,.32):cube(11.162,yy,zz+d,.093,1.25,.065,'iron')
        cube(11.158,yy+.16,zz,.095,.08,1.02,'beam')
        cube(11.17,yy-.69,zz,.39,.14,1.51,'sandstone')
    # Low broad canopy, exposed solid hardwood posts on chunky stone feet.
    PX=[-6.28,-1.85,3.12,10.65]
    for x in PX:
        cube(x,.25,7.16,.94,.48,1.01,'pillar')
        cube(x,.515,7.16,.81,.12,.88,'sandstone')
        cube(x,1.98,7.16,.53,3.03,.63,'beam')
        for side in (-1,1):
            if (x==PX[0] and side<0) or (x==PX[-1] and side>0):continue
            bar3((x,2.25,7.12),(x+side*1.20,3.42,7.12),.24,'beam')
        if close:
            for yy in (2.3,3.22):
                cylinder(x,yy,7.49,.071,8,.06,'iron',axis='Z')
    cube(2.12,3.54,7.26,17.50,.37,.62,'beam')
    for x in (-5.85,-1.8,3.05,9.93):
        bar3((x,3.66,7.68),(x,4.94,2.48),.29,'beam')
    N=32 if master else 17 if close else 7
    for j in range(N):
        a=-6.84+j*18.25/N;b=-6.84+(j+1)*18.25/N
        surface([(a,4.90,2.22),(b,4.90,2.22),(b,3.79,7.86),(a,3.79,7.86)],.11,
          'tin' if j%7 in (1,2) else 'roof')
        if close:
          bar3((a,4.91,2.21),(a,3.81,7.88),.067,'iron')
          x=(a+b)/2;cube(x,3.63,7.62,.135,.21,.49,'edge')
    cube(2.29,3.72,7.885,18.28,.14,.19,'iron')
    # Firewood stores on the left form their own uneven, lower wood-and-tin silhouette.
    l0,l1=-11.46,-6.38
    for j in range(15 if close else 7):
        N=15 if close else 7;z=-1.90+(j+.5)*9.16/N
        cube(l0,1.465,z,.20,2.92,9.16/N-.02,'board' if j%3 else 'beam')
    cube(-8.93,1.51,-1.96,5.10,3.02,.22,'board')
    for y in (.57,2.36):cube(l0-.13,y,2.67,.14,.25,9.03,'beam')
    for x in (l0+.22,l1-.22):
        cube(x,1.63,7.19,.29,3.24,.32,'beam')
        cube(x,.19,7.27,.48,.32,.55,'pillar')
    cube(-8.94,2.92,7.23,5.16,.22,.22,'board')
    for j in range(14 if master else 8 if close else 3):
        N=14 if master else 8 if close else 3
        a=-6.89+j*14.89/N;b=-6.89+(j+1)*14.89/N
        surface([(l0-.31,2.98,a),(l1+.43,4.65,a),(l1+.43,4.65,b),(l0-.31,2.98,b)],.10,'tin' if j%3 else 'roof')
    bar3((l0-.32,2.97,-6.87),(l0-.32,2.97,8.01),.185,'beam')
    cube(-8.94,.68,6.14,4.18,.15,1.57,'beam')
    cube(-8.94,1.65,6.14,4.18,.12,1.57,'beam')
    for y,count in ((.94,8),(1.31,7),(1.93,8),(2.30,7)):
        if not close and y in (.94,1.93):continue
        for j in range(count if close else 4):
            x=-10.69+j*3.51/((count if close else 4)-1)+rng.uniform(-.08,.08)
            r=rng.uniform(.168,.216)
            cylinder(x,y+rng.uniform(-.09,.09),6.21,r,11 if master else 7 if close else 5,1.39,'edge',axis='Z')
            cylinder(x,y,6.919,r*.88,10 if master else 6 if close else 5,.046,'log',axis='Z')
    # The anvil is a bent-front/readable silhouette, no decorative clutter in the door.
    x,z=-4.37,5.59
    cylinder(x,.53,z,.66,16 if close else 8,1.04,'edge')
    cylinder(x,1.058,z,.653,16 if close else 8,.068,'log')
    for y in (.34,.85):
        cylinder(x,y,z,.676,16 if close else 8,.085,'iron',inside=.62)
    def at(p):return [(x+a,b) for a,b in p]
    plate(at([(-.77,1.09),(.54,1.09),(.57,1.29),(.19,1.41),(.12,1.71),(.52,1.82),(.69,2.07),(-.70,2.07),(-.68,1.83),(-.40,1.72),(-.34,1.36),(-.72,1.23)]),z-.35,z+.35,'iron')
    mesh([(x+a,y,z+c) for a,y,c in [( .66,1.83,-.34),(.66,2.07,-.34),(.66,2.07,.34),(.66,1.83,.34),(1.39,2.017,-.027),(1.39,2.017,.031)]],
      [(0,1,2,3),(1,4,5,2),(3,2,5),(0,4,1),(0,3,5,4)],'iron')
    cube(x-.25,2.085,z,1.39,.078,.76,'iron')
    # Large recessed amber hearth under its own stone arch (pure scenery).
    hx,front=7.90,5.68
    cube(hx,.57,4.38,4.68,1.12,2.23,'pillar')
    cube(hx,1.13,4.56,4.92,.17,2.37,'sandstone')
    for q in (-1,1):
        cube(hx+q*1.67,2.15,4.34,.77,2.18,2.14,'soot')
    cube(hx,2.18,3.38,3.44,2.10,.19,'char')
    R,ys=1.325,2.02;N=19 if master else 12 if close else 7
    for j in range(N):
        a=j*pi/N;b=(j+1)*pi/N
        p=[(hx+r*cos(u),ys+r*sin(u)) for r,u in ((R,a),(R+.36,a),(R+.36,b),(R,b))]
        plate(p,front-.51,front+.245,'brick' if j%3 else 'soot')
    cube(hx,4.05,4.46,4.74,.53,1.99,'soot')
    cube(hx,1.247,4.92,2.52,.14,.53,'char')
    for j in range(25 if master else 14 if close else 6):
        t=rng.uniform(-1.04,1.04);z=4.82+rng.uniform(-.37,.24)
        h=rng.uniform(.08,.36);r=rng.uniform(.075,.18)
        cube(hx+t,1.23+h/2,z,r*1.25,h,r,'amber' if j%3 else 'orange',rng.uniform(-.3,.3))
    for x in (-5.10,3.68):
        cube(x,.80,2.49,1.92,.145,.64,'board')
        for q in (-1,1):cube(x+q*.78,.40,2.49,.125,.80,.41,'beam')
        if close:
          for j in range(4):
            xj=x-.72+.38*j
            cube(xj,.91,2.49,.27,.13,.24,'iron')
    if close:
      # Local patches and dressed corner stones add relief, not an overall generic wall box.
      for j in range(124 if master else 34):
        x=rng.uniform(-5.61,8.4); y=rng.uniform(4.63,rh(x)-.30)
        if abs(x-5.7)<1.07 and abs(y-6.8)<1.22 or y>rh(x)-.60:continue
        if y>4.75:cube(x,y,2.493,rng.uniform(.29,.83),rng.uniform(.16,.29),.057,'pillar' if j%3 else 'rough')
      for side in (-1,1):
        for j in range(80 if master else 15):
          zz=rng.uniform(-6.60,1.84);y=rng.uniform(.37,7.78 if side>0 else 2.66)
          xx=10.98
          if side<0:xx=-11.395
          cube(xx,y,zz,.075,rng.uniform(.12,.31),rng.uniform(.32,.91),'sandstone' if j%3 else 'pillar')
      for j in range(48 if master else 13):
        y=rng.uniform(5,12.14);x=cx+rng.uniform(-.9,.86)
        if master or j%2:
          cube(x,y,cz+dim(y)/2,.42,.25,.065,'char' if j%3 else 'soot')
      # Use a longer paving apron as part of the foundation, not a hovering diorama.
      for j in range(55 if master else 20):
        x=rng.uniform(-11.13,10.93);zz=rng.uniform(7.28,8.45)
        cube(x,.059,zz,rng.uniform(.39,1.10),.09,rng.uniform(.27,.56),'pillar' if j%5==0 else 'apron',rng.uniform(-.14,.14))
    if master:
      for j in range(62):
        x=-6.25+j*.27
        cylinder(x,3.65,7.56,.039,9,.048,'iron',axis='Z')
      for j in range(52):
        z=-6.96+j*.19;x=8.31+(j%3)*.19
        cylinder(x,rh(x)+.048,z,.034,9,.039,'iron')
      for s in (-1,1):
        for j in range(38):
          y=rng.uniform(4.1,11.95);w=dim(y)
          cube(cx+s*w*.5,y,cz+.22*sin(j*2.69),.053,.107,.39,'soot')
    me=bpy.data.meshes.new('Forge | structural parts')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='UV metre projection');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
      k=mids[i];p.material_index=ids[k]
      nx,ny,nz=map(abs,p.normal)
      for j in p.loop_indices:
        x,y,z=me.vertices[me.loops[j].vertex_index].co
        a,b=(x,y) if nz>.63 else (y,z) if nx>ny else (x,z)
        s=3.11 if k in ('roof','tin') else 2.64 if k in ('beam','board','edge') else 2.16
        uv.data[j].uv=(a/s,b/s)
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_Forge_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)
def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n
    print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'forge-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('forge.glb' if level=='lod0' else 'forge-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='AUTO')
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'forge.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=210,location=(0,0,-.045))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.23,.212,.181,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,target in [
      ((-17,-23,32),17500,(1,.89,.76),21,(0,0,4.4)),
      ((19,-19,19),11400,(.78,.87,1),14,(0,0,4)),
      ((-5,-15,4),1820,(1,.88,.73),7,(-1,-4,1.9)),
      ((4,16,16),12900,(1,.85,.72),12,(0,0,6)),
      ((7.9,-5.18,1.79),205,(1,.48,.2),1.22,(7.9,-3.39,2))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,target)
    s.world=bpy.data.worlds.new('Overcast upland');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.42,.46,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.62
    bpy.ops.object.camera_add(location=(12,-43,13));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=33.4;aim(cam,(.35,-.35,5.18))
    s.render.engine='CYCLES';s.cycles.samples=38;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.render.resolution_x=1250;s.render.resolution_y=840;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'forge-render.png');bpy.ops.render.render(write_still=True)
