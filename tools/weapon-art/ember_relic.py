"""Blender source for the fictional Ember-Heart Relic (bio-flare).
Its closed oval wearable silhouette, chitin plates, and amber eye are original game sculpture.
Run: blender -b -t 4 -P ember_relic.py -- high|game [--render]
"""
import bpy, bmesh, math, json, sys, random
from pathlib import Path
from mathutils import Vector, Quaternion
from math import pi, sin, cos
P=Path(__file__).resolve().parent
mode=(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'game')
hi=mode=='high'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
root=bpy.data.objects.new('EmberHeart / bio-flare',None);scene.collection.objects.link(root)
root['front']='Blender -Y / glTF +Z'
random.seed(805)

def mat(name,base,metal=.0,rough=.52,emission=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*base,1)
    q=m.node_tree.nodes.get('Principled BSDF')
    q.inputs['Base Color'].default_value=(*base,1)
    q.inputs['Metallic'].default_value=metal
    q.inputs['Roughness'].default_value=rough
    if emission:
        q.inputs['Emission Color'].default_value=(*emission[0],1)
        q.inputs['Emission Strength'].default_value=emission[1]
    return m,q
def tex(m,nm,to,q,transform=None):
    n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(str(P/(nm+'.png')),check_existing=True)
    if nm.endswith(('-rough','-normal')): n.image.colorspace_settings.name='Non-Color'
    if transform=='normal':
        t=m.node_tree.nodes.new('ShaderNodeNormalMap'); t.inputs['Strength'].default_value=.48; m.node_tree.links.new(n.outputs['Color'],t.inputs['Color'])
        m.node_tree.links.new(t.outputs['Normal'],q.inputs[to])
    else: m.node_tree.links.new(n.outputs['Color'],q.inputs[to])
shell,q=mat('Obsidian | chitin',(.12,.043,.067),.16,.50)
for key,pin in [('base','Base Color'),('rough','Roughness'),('normal','Normal')]: tex(shell,'chitin-'+key,pin,q,key)
edges,_=mat('Heat tempered tips',(.13,.030,.018),.29,.34)
wrap,q=mat('Weathered hide',(.08,.048,.028),.0,.71)
for key,pin in [('base','Base Color'),('rough','Roughness'),('normal','Normal')]: tex(wrap,'wrap-'+key,pin,q,key)
metal,_=mat('Patinated copper',(.34,.145,.047),.60,.39)
thread,_=mat('Bronze-dark stitching',(.21,.108,.063),.02,.7)
glow,q=mat('Cinder inside the carapace',(.47,.052,.005),.12,.53,((.7,.032,.003),.9))
quartz,q=mat('Amberheart | cavern crystal',(.66,.17,.007),.04,.31,((1,.26,.02),.65))
tex(quartz,'core-base','Base Color',q);tex(quartz,'core-glow','Emission Color',q)
ember,_=mat('Fused obsidian',(.12,.018,.008),.15,.58)
mesh_objs=[]

def mesh(name,pts,faces,uvcoord,mats,mid=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(pts,[],faces);me.update()
    for m in mats:me.materials.append(m)
    uv=me.uv_layers.new(name='UVMap')
    for f in me.polygons:
        f.use_smooth=smooth
        if mid: f.material_index=mid[f.index]
        if uvcoord:
            for j in f.loop_indices: uv.data[j].uv=uvcoord(me.loops[j].vertex_index,f.index)
    ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);ob.parent=root;mesh_objs.append(ob)
    return ob

def rebuild_normals(ob):
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
def ring(name, path, sides, mats, matidx=None, axes=None):
    """Sweep a closed rounded cross-section along a series of points, with end caps."""
    pts=[];uv=[];N=len(path)
    for j,(point,r1,r2) in enumerate(path):
        t=Vector(path[min(N-1,j+1)][0])-Vector(path[max(0,j-1)][0]);t.normalize()
        ref=Vector(axes or (0,1,0))
        if abs(t.dot(ref))>.94:ref=Vector((1,0,0))
        n=t.cross(ref).normalized();b=n.cross(t).normalized()
        for k in range(sides+1):
            u=k/sides; a=2*pi*u
            p=Vector(point)+n*(r1*cos(a))+b*(r2*sin(a))
            pts.append(p);uv.append((u,j/(N-1)))
    F=[];idx=[];D=sides+1
    for j in range(N-1):
        for k in range(sides):
            A=j*D+k;F.append((A,A+D,A+D+1,A+1));idx.append(matidx(j/(N-1),k/sides) if matidx else 0)
    # Duplicate seam vertices carry independent UV, but fold smoothly if directly welded afterward.
    F.extend([tuple(range(sides-1,-1,-1)),tuple(range((N-1)*D,(N-1)*D+sides))]);idx.extend([0,0])
    ob=mesh(name,pts,F,lambda v,f:uv[v],mats,idx)
    return ob

def cuff(name,y0,y1,rw,rh,cz,depth,flair,mats):
    # The cuff opening is modeled all the way through, including the interior and rounded rims.
    V=104 if hi else 24; S=25 if hi else 4
    pts=[]; uv=[]; F=[]; idx=[]
    for side in (0,1):
        for j in range(S+1):
            v=j/S;y=y0+(y1-y0)*v
            for i in range(V+1):
                u=i/V;a=u*2*pi; bulge=1+flair*(v-.32)-.05*sin(v*pi)
                rim=(.004 if side==0 else .001)*(.55+.45*cos(2*pi*v)**6)
                r1=rw*bulge+rim-depth*side; r2=rh*bulge+rim-depth*side
                rip=(.0015 if hi else .0008)*sin(13*a+v*4)*sin(pi*v)
                pts.append(((r1+rip)*cos(a), y+.0011*sin(3*a), cz+(r2+rip)*sin(a)))
                uv.append((u,v))
    row=V+1; half=(S+1)*row
    for b in (0,1):
        for j in range(S):
            for i in range(V):
                n=b*half+j*row+i
                f=(n,n+1,n+1+row,n+row)
                F.append(f[::-1] if b==0 else f);idx.append(0)
    for j in (0,S):
        for i in range(V):
            n=j*row+i
            F.append((n,n+half,n+1+half,n+1));idx.append(0)
    o=mesh(name,pts,F,lambda v,f:uv[v],mats,idx);rebuild_normals(o);return o

cuff('Complete leather forearm cuff',-.160,.175,.084,.067,-.019,.009,.30,[wrap])
for i,(yy,rw,rh) in enumerate([(-.116,.085,.070),(.090,.098,.076)]):
    cuff('External stitched leather band '+str(i+1),yy-.022,yy+.022,rw,rh,-.018,.005,.11,[wrap])
    if hi:
        for j in range(28):
            a=pi*.05+pi*1.13*j/27
            for dy in [-.016,.016]:
                pt=Vector((rw*cos(a),yy+dy,-.018+rh*sin(a)))
                d=Vector((-.0035*sin(a),.002,.0035*cos(a)))
                ring('Inset thread',[(pt-d,.0009,.0009),(pt+d,.00085,.00085)],5,[thread])

def panel(no,y0,width,body,l,arc,cut):
    M,N=(92,52) if hi else (21,7)
    pts=[];uv=[];F=[];idx=[]
    for side in (0,1):
        for i in range(M+1):
            u=i/M;z0=2*u-1; A=z0*arc
            for j in range(N+1):
                v=j/N
                root_r=width*(.85+.14*sin(pi*v*.84)+.095*v)
                chip=0
                if cut:
                    chip=.024*math.exp(-((u-.15)/.077)**2)*v**7
                    chip*=.52+.48*cos(u*44)**2
                root_r*=1+.035*sin(10*A+no)**2*v
                x=sin(A)*root_r*(1-.018*side)
                broad=.018*cos(A)**8*sin(pi*v)**1.5
                texture=.0007*sin(53*u+13*v)*sin(38*v-19*u) if hi else 0
                crown=max(.04,cos(A*.94))
                z=.013+body*crown*(.96+.10*sin(pi*v))+broad
                z-=.040*abs(z0)**5*v
                z+=.012*v**3*cos(2.5*A+no*.25)+texture
                z-= side*(.004+.006*sin(pi*v))
                yy=y0+v*l+(.026-.031*v)*abs(z0)**2 -.018*v**4*cos(A*2.05)+.009*v**2*cos(5*A)**2 -chip
                pts.append((x,yy,z));uv.append((.07+.86*u,.04+.92*v))
    row=N+1;half=(M+1)*row
    for b in (0,1):
        for i in range(M):
            for j in range(N):
                n=b*half+i*row+j; f=(n,n+row,n+row+1,n+1)
                F.append(f[::-1] if b else f);idx.append(0)
    perim=list(range(N+1))+[i*row+N for i in range(1,M+1)]+[M*row+j for j in range(N-1,-1,-1)]+[i*row for i in range(M-1,0,-1)]
    for i,a in enumerate(perim):
        b=perim[(i+1)%len(perim)];F.append((a,b,b+half,a+half));idx.append(1 if i>N else 0)
    ob=mesh('Overlapping carapace %02d'%no,pts,F,lambda v,f:uv[v],[shell,edges],idx);rebuild_normals(ob)
    return ob
for i,(yy,w,h,l,arc) in enumerate([(-.186,.078,.072,.087,1.10),(-.133,.096,.082,.083,1.45),(-.082,.113,.095,.080,1.48),(-.027,.122,.105,.079,1.52),(.031,.125,.105,.090,1.55),(.093,.108,.099,.079,1.47)]):
    panel(i+1,yy,w,h,l,arc,i==4)
    if i>=1:
        Pth=[]
        for j in range(26 if hi else 10):
            a=(-.98+1.96*j/(25 if hi else 9))*arc
            pt=(w*.875*sin(a),yy+.019*abs(a/arc)**2,.010+h*max(.12,cos(a*.94)))
            Pth.append((pt,.0026,.002))
        ring('Ember seam under plate '+str(i+1),Pth,6 if hi else 4,[glow])
def bezier(A,B,C,D,t):
    p=1-t
    return Vector(A)*(p**3)+Vector(B)*(3*p*p*t)+Vector(C)*(3*p*t*t)+Vector(D)*(t**3)
def claw(name, A,B,C,D,s,depth):
    pts=[];N=40 if hi else 10
    for i in range(N+1):
        t=i/N;p=bezier(A,B,C,D,t)
        width=(1.-t)**1.18*s+.00055
        height=(1.-t)**.91*depth+.0005
        pts.append((p,width,height))
    ring(name,pts,18 if hi else 7,[shell,edges],lambda v,u: int(v>.48 and .23<u<.74))

for sign in (-1,1):
    for i,(yy,xx,ht) in enumerate([(-.082,.077,.128),(-.022,.087,.141),(.041,.079,.154),(.100,.071,.162)]):
        factor=1 if sign==1 or i!=2 else .74
        claw('Crown '+str(sign)+' '+str(i),
             (sign*xx*.86,yy+.005,.032),(sign*(xx+.030),yy-.023,ht*factor),(sign*(xx+.027),yy-.074,(ht+.033)*factor),
             (sign*(xx-.022),yy-.058,(ht+.04)*factor),.020 if i>0 else .015,.012)
    claw('Curl lost to slag '+str(sign),(sign*.048,-.151,.035),(sign*.085,-.168,.063),
         (sign*.105,-.207,.096),(sign*.084,-.198,.100),.014,.011)
    claw('Hooked flank plate '+str(sign),(sign*.082,.065,.032),(sign*.148,.074,.045),
         (sign*.152,.079,.020),(sign*.130,.097,.009),.021,.009)

# Crown collar: the gemstone is a deliberately blunted, asymmetric, faceted monster relic.
def rocky(name,c,sc,res,mat_list):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=res,radius=1)
    ob=bpy.context.object;ob.name=name;ob.parent=root;mesh_objs.append(ob)
    for m in mat_list:ob.data.materials.append(m)
    for vert in ob.data.vertices:
        v=vert.co
        f=1+.075*sin(v.x*22+v.y*9)*cos(v.z*13-v.y*5)+.035*cos(17*v.z+v.x*18)
        # The faceted projection stays irregular but the crown has no sharp, weapon-like point.
        vert.co=[c[0]+sc[0]*v.x*f+.012*v.z*v.z,c[1]+sc[1]*v.y*f+.008*v.x,c[2]+sc[2]*v.z*f]
    uv=ob.data.uv_layers.active or ob.data.uv_layers.new(name='UVMap')
    for f in ob.data.polygons:
        f.use_smooth=False
        if len(mat_list)>1 and (f.index*619+401)%101<13: f.material_index=1
        for l in f.loop_indices:
            co=ob.data.vertices[ob.data.loops[l].vertex_index].co
            uv.data[l].uv=(.5+.47*(co.x-c[0])/sc[0],.5+.47*(co.y-c[1])/sc[1])
    return ob
rocky('Cupped heatstone socket',(0,.053,.107),(.065,.077,.031),5 if hi else 2,[ember])
rocky('Amber-heart crystal, exterior',(0,.048,.134),(.053,.061,.039),4 if hi else 3,[quartz,ember])
for i in range(9 if hi else 5):
    a=2*pi*i/9+(0 if hi else i*.66);y=.050+.058*sin(a)
    rocky('Small crust crystal '+str(i),(.049*cos(a),y,.113),(.014,.016,.014),2,[quartz,ember])

# Two genuine hollow decorative strap frames, apparent in the studio side view.
def buckle(y,n):
    center=Vector((.100,y,-.015))
    A=Vector((.003,.023,.0)); B=Vector((.011,0,.017))
    path=[];Z=48 if hi else 16
    for i in range(Z+1):
        t=2*pi*i/Z
        a=math.copysign(abs(cos(t))**.42,cos(t));b=math.copysign(abs(sin(t))**.42,sin(t))
        path.append((center+A*a+B*b,.0032,.0036))
    ring('Solid bronze buckle frame '+str(n),path,10 if hi else 6,[metal],axes=(1,0,0))
    ring('Decorative buckle pin '+str(n),[(center-B*.93,.00145,.00145),(center+B*.7,.00145,.00145)],8 if hi else 5,[metal])
buckle(-.101,1);buckle(.084,2)
for i in range(4):
    for s in (-1,1):
        rocky('Raised leather rivet',(s*.098,-.135+i*.068,-.008),(.003,.003,.003),2,[metal])

if not hi:
    # Shared PBR material slots, one mesh root. Merge primitives per material at export,
    # preserving the original UV seams instead of using topology-destructive decimation.
    bpy.ops.object.select_all(action='DESELECT')
    for o in mesh_objs:o.select_set(True)
    bpy.context.view_layer.objects.active=mesh_objs[0]
    bpy.ops.object.join()
    mesh_objs=[bpy.context.object];mesh_objs[0].name='EmberHeart | game view model'
for ob in mesh_objs:
    ob.data.calc_loop_triangles()
tris=sum(len(ob.data.loop_triangles) for ob in mesh_objs)
root['tris']=tris
bpy.ops.object.select_all(action='DESELECT')
for ob in mesh_objs+[root]:ob.select_set(True)
bpy.context.view_layer.objects.active=root
out=P/('ember-heart-'+mode+'.glb')
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
print('MODEL_AUDIT',json.dumps({'variant':mode,'triangles':tris,'meshes':len(mesh_objs),'file':str(out.name),'bytes':out.stat().st_size}),flush=True)
# Friendly source remains usable via unpack-free texture packing.
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(P/('ember-heart-'+mode+'.blend')))

def aim(obj,point):obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
if '--render' in sys.argv:
    scene.render.engine='CYCLES';scene.cycles.samples=48 if hi else 44
    scene.cycles.use_denoising=False
    scene.world=bpy.data.worlds.new('Night slate')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.062,.075,.105,1)
    scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.24
    def light(name,loc,energy,color,size,target=(0,0,.045)):
        data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.color=color;data.shape='DISK';data.size=size
        obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.location=loc;aim(obj,target)
    light('Softbox | amber',(.18,.33,.49),11,(1,.78,.60),.43)
    light('Broad form | pale sky',(-.29,.17,.35),15,(.57,.72,1),.31)
    light('Edge | fire bounce',(-.19,-.29,.26),13,(1,.30,.13),.27)
    light('Readable leathers',(.44,-.25,.09),5,(.93,.84,.76),.33)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.127))
    floor,q=mat('Preview | slate',(.037,.053,.074),.08,.65)
    bpy.context.object.data.materials.append(floor)
    data=bpy.data.cameras.new('Hero');cam=bpy.data.objects.new('Hero',data);scene.collection.objects.link(cam);scene.camera=cam
    cam.location=(.650,.295,.40);aim(cam,(0,-.010,.044));cam.data.type='ORTHO';cam.data.ortho_scale=.58
    scene.render.resolution_x=1200;scene.render.resolution_y=780;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(P/('ember-heart-'+mode+'.png'))
    scene.view_settings.view_transform='AgX'
    scene.use_nodes=True
    n=scene.node_tree.nodes; n.clear()
    source=n.new('CompositorNodeRLayers'); glow_node=n.new('CompositorNodeGlare')
    glow_node.glare_type='FOG_GLOW';glow_node.quality='HIGH';glow_node.threshold=1.7
    outnode=n.new('CompositorNodeComposite');scene.node_tree.links.new(source.outputs['Image'],glow_node.inputs['Image']);scene.node_tree.links.new(glow_node.outputs['Image'],outnode.inputs['Image'])
    bpy.ops.render.render(write_still=True)
