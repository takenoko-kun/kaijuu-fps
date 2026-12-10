"""COLOSSUS HUNTER Pioneer Town: vehicle repair workshop, an authored open-bay depot.
Run: blender -b -t 6 -P tools/town/repair.py -- OUTPUT_DIR [--render]
Conventions: game GLB +Z front via Blender -Y; m, ground center at (0,0,0).
"""
import bpy, math, random, sys, json
from array import array
from pathlib import Path
from mathutils import Vector
from math import pi,sin,cos
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve();dest.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

# Surface textures are shared tileable meters-scale plates, masonry, and roof seams.
# Geometry counts intentionally change between master and game, never just polygon quota.
palette={
 'teal':('#567579',.63,.39,'rib'), 'steel':('#454746',.66,.45,'metal'),
 'rust':('#845442',.86,.23,'rib'), 'tin':('#887f70',.58,.51,'rib'),
 'patch':('#817d6c',.70,.45,'rib'), 'green':('#55664e',.91,.16,'rib'),
 'plaster':('#aa997a',.83,0,'plaster'), 'slab':('#67685d',.86,0,'plaster'),
 'stone':('#797469',.87,0,'stone'), 'wood':('#64513b',.81,0,'wood'),
 'shutter':('#8b4537',.68,.35,'shutter'), 'black':('#292b26',.85,0,'metal'),
 'glass':('#435a5a',.30,.04,'glass'), 'oldglass':('#899794',.39,.1,'glass'),
 'gold':('#d4a239',.54,.2,'paint'), 'navy':('#4b6269',.67,.39,'paint'),
 'light':('#f4c78f',.40,0,'light'), 'rubber':('#252724',.89,0,'rubber'),
 'sawdust':('#a58458',.78,0,'wood'),
}
def lin(x):
    a=int(x,16)/255
    return a/12.92 if a<.04045 else ((a+.055)/1.055)**2.4
def color(h):return [lin(h[i:i+2]) for i in (1,3,5)]
def material(key):
    h,rough,metal,kind=palette[key];m=bpy.data.materials.new(key);m.use_nodes=True
    d=m.node_tree.nodes.get("Principled BSDF")
    m.diffuse_color=(*color(h),1);d.inputs['Base Color'].default_value=m.diffuse_color
    d.inputs['Roughness'].default_value=rough;d.inputs['Metallic'].default_value=metal
    if kind=='light':
        d.inputs['Emission Color'].default_value=(*color(h),1);d.inputs['Emission Strength'].default_value=.58
    if kind in ('paint','rubber','light','glass'):return m
    # Generate real embedded texture rather than high-count corrugated strips.
    S=128; im=bpy.data.images.new('plate-'+key,width=S,height=S,alpha=False)
    raw=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    r=random.Random(201+len(key));px=array('f')
    for v in range(S):
      for u in range(S):
        a,b=u/S,v/S
        n=sin(a*2*pi*3+sin(b*2*pi*2)*2)*sin(b*2*pi*4+cos(a*2*pi*5)*3)*.09+r.uniform(-.055,.055)
        if kind=='rib':
            n+=.155*cos(a*2*pi*8)-.11*(.15<(a*8)%1<.24)
        elif kind=='shutter':
            n+=.12*cos(b*2*pi*13)-.17*(.06<(b*13)%1<.16)
        elif kind=='wood':
            n+=.16*sin(a*2*pi*15+sin(b*2*pi)*.55)
        elif kind=='stone':
            row=int(b*4);bx=(a*4+(.5 if row%2 else 0))%1;by=(b*4)%1
            n+=.11*sin((int(a*4+(.5 if row%2 else 0))+row*2)*7.42)-.25*(bx<.045 or by<.068)
        rust=(.12+.12*cos(a*2*pi*7)*sin(b*2*pi*5)) if kind in ('rib','metal','shutter') and n>.071 else 0
        cr=[max(.01,min(.95,value*(1+n)+(rust*(.28,-.29,-.48)[i]))) for i,value in enumerate(raw)]
        px.extend((*cr,1))
    im.pixels.foreach_set(px);im.pack()
    t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;t.interpolation='Linear';m.node_tree.links.new(t.outputs['Color'],d.inputs['Base Color'])
    return m
MAT={k:material(k) for k in palette}

# Every primitive contributes to one merged mesh with material ranges and UVs.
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

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    close=level!='lod1';master=level=='master'
    # Left garage: 17.7 m wide, roof runs along depth. Open gable is facing +Z.
    x0,x1,mid=-13.4,4.7,-4.2
    front,back=9.05,-9.25
    eave,top=6.95,11
    zmid=(front+back)/2;zlen=front-back
    cube(0,.03,0,26.95,.11,18.55,'slab')
    cube(x0+.33,3.28,zmid,.38,6.45,zlen,'teal')
    cube(x1-.28,3.28,zmid,.40,6.45,zlen,'teal')
    cube(mid,3.55,back,x1-x0,7.1,.41,'teal')
    cube(x0+.33,.4,zmid,.58,.83,zlen,'stone')
    cube(x1-.28,.4,zmid,.59,.83,zlen,'stone')
    cube(mid,.4,back,x1-x0,.83,.57,'stone')
    for x in [x0+.69,x1-.74]:
        cube(x,3.5,front-.20,1.43,6.83,.35,'teal')
        cube(x,.5,front,1.52,.99,.57,'stone')
    # Structural lintel, opening jambs, and half-raised corrugated red door.
    cube(mid,6.70,front,15.65,.52,.55,'steel')
    cube(mid,5.69,front-.03,15.07,1.45,.20,'shutter')
    cube(mid,4.974,front+.05,15.08,.138,.18,'steel')
    for i,x in enumerate([-11.84,3.44]):
        cube(x,3.16,front,.31,6.13,.39,'steel')
        cube(x,1.37,front+.223,.363,2.56,.065,'black')
        for j in range(6):
            cube(x, .38+j*.403,front+.263,.395,.18,.033,'gold',.56)
        for dx in (-.22,.22):
            cylinder(x+dx,.79,front+.142,.078,8 if close else 5,1.42,'gold')
        cube(x,.09,front+.147,.72,.16,.48,'steel')
        cube(x,1.48,front+.147,.54,.133,.13,'gold')
    # Gable sheets with glazing and characteristic outer timbers.
    plate([(x0,eave),(x1,eave),(mid,top)],front-.33,front-.15,'teal')
    plate([(x0,eave),(x1,eave),(mid,top)],back+.01,back+.21,'teal')
    g0=[(mid-5.28,7.33),(mid+5.28,7.33),(mid,9.84)]
    plate(g0,front-.128,front-.092,'oldglass')
    segments=12 if master else 8 if close else 5
    for i in range(segments):
        d=-5.0+i*10/(segments-1);maxY=9.84-abs(d)*.462
        cube(mid+d,(maxY+7.36)/2,front-.082,.07,max(.1,maxY-7.36),.076,'steel')
    for y in (7.4,8.10,8.78,9.38) if close else (7.4,8.58):
        span=(9.84-y)/.46
        cube(mid,y,front-.079,span*2,.076,.098,'steel')
    for z in [front,back] if close else [front]:
        for x in [x0-.28,x1+.28]:
            plank((x,eave-.05,z),(mid,top+.04,z),.32,.22,'wood')
        cube(mid,7.15,z,x1-x0,.32,.18,'wood')
        cube(mid,9.08,z,.285,2.43,.227,'wood')
    for side in range(2):
        outer=x0-.30 if side==0 else x1+.30
        edge=mid+(outer-mid)
        zz0,zz1=back-.18,front+.32
        count=27 if master else 13 if close else 5
        for i in range(count):
            a=zz0+(zz1-zz0)*i/count;b=zz0+(zz1-zz0)*(i+1)/count
            roof='tin' if i in ([2,8] if side else [1,3]) else 'patch' if i in ([4] if side else [5,10]) else 'rust'
            plate([(mid,top),(edge,eave),(edge,eave-.15),(mid,top-.15)],a,b-.003,roof)
        for z in (front+.31,back-.15):
            plank((mid,top+.03,z),(outer,eave-.02,z),.15,.31,'steel')
    cube(mid,top,0,.37,.155,19.12,'rust')
    # Right, low stucco office with asymmetric lean-to roof and separately canopied entry.
    rx0,rx1=4.22,13.30;rz0,rz1=-7.78,8.61
    cube((rx0+rx1)/2,2.00,(rz0+rz1)/2,rx1-rx0,4.0,rz1-rz0,'plaster')
    cube((rx0+rx1)/2,.36,rz1,rx1-rx0,.79,.17,'stone')
    cube(rx1,.36,(rz0+rz1)/2,.17,.79,rz1-rz0,'stone')
    cube((rx0+rx1)/2,.36,rz0,rx1-rx0,.79,.17,'stone')
    plate([(rx0,3.97),(rx1,3.97),(rx1,4.35),(rx0,5.85)],rz0+.08,rz1-.025,'plaster')
    plate([(rx0-.10,5.91),(rx1+.27,4.28),(rx1+.27,4.12),(rx0-.10,5.75)],rz0-.24,rz1+.28,'green')
    plank((rx0-.10,5.87,rz1+.303),(rx1+.28,4.25,rz1+.303),.16,.18,'rust')
    for idx in range(5 if close else 3):
        x=rx0+1.10+idx*1.52
        y=5.65-(x-rx0)*.17
        cube(x,y-.29,rz1+.079,.125,.51,.24,'wood')
    cube(8.12,2.41,rz1+.116,5.25,1.94,.22,'wood')
    cube(8.12,2.43,rz1+.248,4.97,1.72,.086,'glass')
    cube(8.12,1.45,rz1+.317,5.36,.18,.59,'slab')
    for j in range(1,10 if close else 5):
        x=5.65+j*4.95/(10 if close else 5)
        cube(x,2.43,rz1+.305,.081,1.79,.11,'wood')
    cube(8.12,2.67,rz1+.308,4.98,.084,.088,'wood')
    cube(8.12,2.13,rz1+.31,4.98,.075,.088,'wood')
    cube(12.0,1.52,rz1+.19,1.57,2.96,.25,'wood')
    cube(12.0,1.47,rz1+.336,1.31,2.70,.15,'green')
    cube(12.0,2.16,rz1+.433,.91,.72,.058,'glass')
    cube(12.465,1.33,rz1+.445,.13,.075,.099,'gold')
    cube(12.0,.08,rz1+.48,1.76,.15,.76,'slab')
    cube(12.02,3.06,rz1+.39,.32,.35,.25,'steel')
    cube(12.02,2.979,rz1+.51,.184,.22,.27,'light')
    plate([(10.8,3.62),(13.12,3.42),(13.12,3.28),(10.8,3.48)],rz1,rz1+.77,'rust')
    for dx in [-.99,1]:
        cube(12+dx,1.64,rz1+.58,.16,3.28,.16,'wood')
    if close:
      for side in [-1,1]:
        cube(rx1+.12,2.5,side*3.91,.19,1.29,1.87,'wood')
        cube(rx1+.231,2.51,side*3.91,.09,1.05,1.58,'oldglass')
        for dd in [-.50,0,.50]:cube(rx1+.293,2.5,side*3.91+dd,.075,1.08,.066,'wood')
    # Flue and diagonal metal supports.
    for j in range(4):
        cylinder(11.28,4.90+j*1.34, -5.1,.35,12 if close else 8,1.28,'steel')
        cylinder(11.28,5.51+j*1.34, -5.1,.401,12 if close else 8,.078,'rust')
    for xx in (9.6,12.81):
        plank((xx,4.38,-5.1),(11.28,8.14,-5.1),.153,.145,'steel')
    cylinder(11.28,10.40,-5.1,.74,16 if close else 8,.116,'steel')
    cylinder(11.28,9.78,-5.1,.352,12 if close else 8,.50,'steel')
    cylinder(11.28,10.046,-5.1,.42,12 if close else 8,.10,'black')
    for i in range(3):
        phi=i*2*pi/3
        cylinder(11.28+.337*cos(phi),10.22,-5.1+.337*sin(phi),.042,7,.32,'steel')
    # Visible workshop contents: two-post lift, bench (no car), tire rack.
    for x in (-8,-.70):
        cube(x,.12,-.10,.67,.23,1.39,'steel')
        cube(x,2.24,-.1,.41,4.40,.46,'navy')
        cube(x-.032,1.47,.17,.294,2.76,.059,'steel')
        for z in (-.98,1.16):
            side=-1 if x>mid else 1
            cube(x+side*.74,.17,z,1.62,.18,.27,'gold')
            cube(x+side*1.61,.235,z,.377,.09,.362,'steel')
    cube(mid,4.31,-.11,7.83,.261,.335,'navy')
    bench=(-10.79,2.0)
    cube(bench[0],1,bench[1],2.28,.18,4.42,'wood')
    for z in (-.02,4.02):
      cube(bench[0],.46,z,1.93,.84,.25,'black')
    cube(bench[0],.56,1.9,1.56,.72,2.38,'shutter')
    if close:
      for i in range(5):cube(bench[0]+.82,.32+i*.116,1.9,.065,.044,1.46,'steel')
      cube(-12.34,2.66,2.03,.18,1.95,3.85,'wood')
      for i in range(11 if master else 6):
        cylinder(-12.18,2.34+i%3*.27,.49+i*.43 if not master else .41+i*.28,.064,7,.71,'steel')
    for x in (1.13,3.22):
        for z in (3.80,6.18):
            cube(x,1.82,z,.145,3.58,.174,'steel')
    for y in (.32,1.37,2.45):
      cube(2.17,y,4.99,2.29,.17,2.55,'wood')
      for j in range(3 if close else 2):
        cylinder(1.49+j*.67,y+.54,5.14,.50,14 if close else 9,.44,'rubber',axis='X',inside=.32)
        if close:cylinder(1.49+j*.67,y+.54,5.14,.259,10,.032,'steel',axis='X',inside=.12)
    cube(mid,3.67,back+.33,5.36,2.03,.27,'wood')
    cube(mid,3.67,back+.49,5.06,1.77,.15,'oldglass')
    for i in range(4):
      cube(mid-1.92+i*1.27,3.67,back+.60,.11,1.84,.105,'steel')
    for x in [-8.17,-.42]:
        cylinder(x,4.62,2.8,.39,12 if close else 7,.28,'steel')
        cylinder(x,4.468,2.8,.276,12 if close else 7,.028,'light')
        cylinder(x,5.76,2.8,.034,6,2.22,'black')
    if close:
      # Bracing visible when approaching, building hardware, trim and barrels.
      for z in (front-.53,2.38,-3.5,back+.38):
        cube(x0+.51,3.4,z,.25,6.6,.25,'wood')
        cube(x1-.48,3.4,z,.25,6.6,.25,'wood')
        cube(mid,6.45,z,17.25,.24,.23,'wood')
        for xx in [x0+.64,x1-.60]:
          plank((xx,5.91,z),(mid,9.56,z),.18,.16,'wood')
      for x in [-11.9,3.52]:
        for y in [2.1,3.7,5.2,6.22]:
          cylinder(x,y,front+.20,.11,9,.073,'steel',axis='Z')
      for x,z in [(-11.34,-6.10),(2.1,-6.9),(1.2,-6.99)]:
        cylinder(x,.52,z,.386,12,1.06,'steel')
        for y in [.24,.88]:
          cylinder(x,y,z,.40,12,.056,'rust')
      for side in [-1,1]:
        cube(mid+side*4.22,.081,4.29,.107,.012,7.18,'gold')
    if master:
      # Small-scale fabrication/wear deliberately stays in the editable master.
      for j in range(31):
        z=back+.4+j*.60
        for x in (x0+.26,x1-.2):
          for y in (1.12,3.12,5.5):
            cylinder(x,y,z,.041,9,.032,'steel',axis='X')
      for i in range(27):
        x=x0+.41+i*.636
        cylinder(x,6.58,front+.285,.046,10,.046,'rust',axis='Z')
      for x in [13.38,12.01,10.6,9.1,6.8,5.0]:
        for y in [.26,.56,.82]:
          cube(x,y,rz1+.104,.66,.17,.058,'stone')
      for y in [.27,.48,.70]:
        for x in [x0+.31,x0+.84,x1-1.02,x1-.48]:
          cube(x,y,front+.29,.47,.14,.078,'stone')
      for side in [-1,1]:
        for j in range(22):
          d=j/22; x=mid+side*d*8.44;y=top-d*(top-eave)
          cylinder(x,y,front+.15,.042,9,.26,'steel',axis='Z')
    me=bpy.data.meshes.new("repair-fabric");me.from_pydata(verts,[],faces);me.update()
    # Recalculate winding across the individually solid, closed components.
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name="UV_Meters")
    matids={}
    for k in dict.fromkeys(mids):
        matids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
      k=mids[i];p.material_index=matids[k]
      nx,ny,nz=map(abs,p.normal)
      for loop in p.loop_indices:
        x,y,z=me.vertices[me.loops[loop].vertex_index].co
        if nz>.44 and nz>=min(nx,ny):a,b=x,y
        elif nx>ny:a,b=y,z
        else:a,b=x,z
        scl=1.53 if k=='stone' else 3.6 if k=='shutter' else 2.75
        uv.data[loop].uv=(a/scl,b/scl)
    me.calc_loop_triangles()
    ob=bpy.data.objects.new('Pioneer_Repair_'+level,me);bpy.context.collection.objects.link(ob)
    print(level,len(me.loop_triangles),len(me.materials),flush=True)
    return ob,len(me.loop_triangles)

def select(ob):
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
summary={}
for level in ('master','lod0','lod1'):
    ob,tri=build(level)
    select(ob)
    fn='repair-'+level if level!='lod0' else 'repair'
    if level=='master':
        bpy.ops.wm.save_as_mainfile(filepath=str(dest/(fn+'.blend')))
    else:
        bpy.ops.export_scene.gltf(filepath=str(dest/(fn+'.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='AUTO')
    summary[level]=tri
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+"\n")

def lighting():
    def aim(ob,p):ob.rotation_euler=(Vector(p)-ob.location).to_track_quat('-Z','Y').to_euler()
    ob,_=build('lod0')
    select(ob)
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=220,location=(0,0,-.045))
    m=bpy.data.materials.new('Review apron');m.diffuse_color=(.24,.251,.229,1);bpy.context.object.data.materials.append(m)
    for pos,power,color,size in [((-13,-25,30),17800,(1,.84,.71),18),((18,-12,19),8800,(.75,.86,1),12),((5,16,19),14800,(1,.91,.76),16)]:
        bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.color=color;o.data.size=size;aim(o,(0,0,4))
    # Additional warm light bounced off the imagined lamps just inside the bay.
    for x in (-8.2,-.7):
        bpy.ops.object.light_add(type='AREA',location=(x,-2.8,4.36));o=bpy.context.object
        o.data.energy=510;o.data.color=(1,.78,.55);o.data.size=2.5;aim(o,(x,0,1.2))
    bpy.ops.object.light_add(type='AREA',location=(-4.2,-12,3.6));o=bpy.context.object
    o.data.energy=2600;o.data.color=(.97,.89,.77);o.data.size=13;aim(o,(-4.2,2.8,2.1))
    s.world=bpy.data.worlds.new('Air');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.37,.41,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.63
    bpy.ops.object.camera_add(location=(13,-39,12.0));cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=37.6
    aim(cam,(0,0,4.0))
    s.render.engine='CYCLES';s.cycles.samples=29;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX'
    s.render.resolution_x=1300;s.render.resolution_y=790;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'repair-render.png');bpy.ops.render.render(write_still=True)
if '--render' in sys.argv:lighting()
