"""Western Supplies Shed, based on its individual GPT Image reference.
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
 'cedar':('#817064',.96,0,'wood'),'weather':('#8f7e6d',.98,0,'wood'),
 'dark':('#524439',.96,0,'wood'),'beam':('#6d503a',.94,0,'wood'),
 'raw':('#b68b62',.98,0,'wood'),'end':('#b59471',.98,0,'wood'),
 'pale':('#c9a482',.95,0,'wood'),'stone':('#9c8971',.98,0,'stone'),
 'floor':('#978671',.96,0,'plaster'),'foot':('#807263',.97,0,'stone'),
 'tin':('#505558',.81,.41,'roof'),'tin2':('#5d605e',.87,.35,'roof'),
 'rust':('#754e3f',.94,.22,'metal'),'iron':('#443c35',.85,.42,'metal'),
 'strap':('#a58656',.94,0,'canvas')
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
    S=128; rng=random.Random('Western Supplies Shed '+k);px=array('f')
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

def roof_y(z):
    return 3.78+.128*z

def lintel(u0,u1,v0,v1,theta,thickness,mat):
    def fit(u,v):return (u,roof_y(v)+theta,v)
    surface([fit(u0,v0),fit(u1,v0),fit(u1,v1),fit(u0,v1)],thickness,mat)

def wall_run(a,b,side,detail,master,rng):
    # Continuous weather seal behind individually hand-set boards.
    y0=.42 if side in ('back','left','right') else .075
    h=(lambda d:roof_y(d)-.13) if side in ('left','right') else lambda d:roof_y(-4.28 if side=='back' else 4.25)-.13
    def board(t0,t1,depth,mat,bottom,delta=0):
        def xyz(t,y):
            if side in ('left','right'):return ((-1 if side=='left' else 1)*(6.23+depth),y,t)
            return(t,y,(-1 if side=='back' else 1)*((4.26 if side=='back' else 4.19)+depth))
        # Project the four side faces as a closed wedge-shaped board.
        q=[xyz(t0,bottom),xyz(t1,bottom),xyz(t1,h(t1)+delta),xyz(t0,h(t0)+delta)]
        d=Vector(q[1])-Vector(q[0]);dir=Vector(q[3])-Vector(q[0]);n=d.cross(dir).normalized()
        if (side in ('left','back')) != (side in ('left','right')):n=-n
        if side=='right':n=-n
        p=q+[tuple(Vector(v)+n*.087) for v in q]
        mesh(p,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],mat)
    board(a,b,-.07,'dark',y0)
    n=max(2,round((b-a)/( .155 if master else .277 if detail else .53)))
    for i in range(n):
        u0=a+(b-a)*i/n;u1=a+(b-a)*(i+1)/n
        board(u0+.005,u1-.011,rng.uniform(-.002,.024),rng.choice(('cedar','cedar','weather','beam')),y0+rng.uniform(-.027,.02),rng.uniform(-.046,.005))

def barrel(x,z,r,h,steps,base=.098):
    rings=[(.00,.78),(.19,.94),(.53,1),(.83,.93),(1,.81)]
    p=[(x+cos(j*2*pi/steps)*r*rr,base+y*h,z+sin(j*2*pi/steps)*r*rr) for y,rr in rings for j in range(steps)]
    for k in range(len(rings)-1):
        for j in range(steps):
            n=(j+1)%steps;mesh([p[k*steps+j],p[k*steps+n],p[(k+1)*steps+n],p[(k+1)*steps+j]],[(0,1,2,3)],'cedar' if j%3 else 'weather')
    cylinder(x,base+h-.017,z,r*.795,steps,.039,'dark')
    for y,rr in [(.155,.94),(.48,1),(.87,.915)]:
        if steps<8 and y==.48:continue
        cylinder(x,base+h*y,z,r*rr+.023,steps,.065,'iron',inside=r*rr-.014)

def lumber_stack(x,y,z,l,w,mode,rng):
    n={'master':12,'lod0':4,'lod1':2}[mode];cols={'master':7,'lod0':4,'lod1':2}[mode]
    height=.51; dy=height/n
    for i in range(n):
        for j in range(cols):
            t=(j+.5)/cols-.5
            v=z+rng.uniform(-.13,.13)
            cube(x+t*w,y+(i+.5)*dy,v,w/cols-.008,dy-.005,l*rng.uniform(.96,1.015),rng.choice(('raw','end','pale','end')))
    for v in [z-l*.31,z+l*.31]:
        for u in [-1,1]:cube(x+u*(w*.5+.012),y+.257,v,.028,.555,.103,'strap')
        cube(x,y+height+.012,v,w+.05,.026,.103,'strap')

def case(x,z,w,h,seed,detail,base=.108):
    r=random.Random(seed)
    cube(x,base+.46*h,z,w*.94,h*.92,w*.94,'dark' if detail else 'cedar')
    for axis in [-1,1]:
        for i in range(4 if detail else 0):
            n=4 if detail else 3;v=(i+.5)/n-.5
            m=r.choice(('beam','cedar','raw','weather'))
            cube(x+v*w,base+h*.5,z+axis*w*.47,w/n-.013,h*.92,.045,m)
            cube(x+axis*w*.47,base+h*.5,z+v*w,.045,h*.92,w/n-.013,m)
    for du in [-1,1]:
        for dv in [-1,1]:cube(x+du*w*.448,base+h*.51,z+dv*w*.448,.072,h,.072,'raw')
    for yy in [base+.074,base+h-.04]:
        for d in [-1,1]:
            cube(x,yy,z+d*w*.50,w+.02,.099,.051,'beam')
            cube(x+d*w*.50,yy,z,.051,.099,w+.02,'beam')
    bar3((x-w*.45,base+.145,z+w*.50),(x+w*.45,base+h-.125,z+w*.50),.088,'raw')

def build(level):
    verts.clear();faces.clear();mids.clear()
    detail=level!='lod1';master=level=='master';rng=random.Random(314332)
    # Same exact floor bounds and .10 m walking surface as world collision.
    cube(0,.025,.12,12.53,.15,8.76,'floor')
    for u in [-6.19,6.19]:cube(u,.234,0,.31,.51,8.58,'stone')
    cube(0,.234,-4.21,12.48,.51,.30,'stone')
    if detail:
        for i in range(28 if master else 15):
            n=28 if master else 15
            for u in [-6.355,6.355]:
                cube(u,.225+rng.uniform(-.012,.02),-4.1+(i+.5)*8.20/n,.13,.35,8.20/n-.016,'stone' if i%4 else 'foot')
        for i in range(25 if master else 13):
            n=25 if master else 13
            cube(-6.13+(i+.5)*12.26/n,.22,-4.37,12.26/n-.015,.33,.093,'stone' if i%3 else 'foot')
    wall_run(-6.26,6.26,'back',detail,master,rng)
    wall_run(-4.26,4.25,'left',detail,master,rng)
    wall_run(-4.26,4.25,'right',detail,master,rng)
    wall_run(-6.27,-3.82,'front',detail,master,rng)
    wall_run(3.82,6.27,'front',detail,master,rng)
    # Asymmetric brace and weathered iron strap wrap the enclosed wings.
    bar3((-6.42,.55,3.75),(-6.42,3.0,-3.28),.194,'raw')
    bar3((-6.10,1.2,4.4),(-4.11,3.63,4.4),.203,'beam')
    for u in [-6.362,6.362]:cube(u,1.40,0,.071,.17,8.59,'rust')
    cube(0,1.40,-4.39,12.61,.17,.075,'rust')
    for u in [-5.04,5.04]:cube(u,1.40,4.35,2.48,.17,.074,'rust')
    for u in [-6.17,-3.77,3.77,6.17]:
        cube(u,2.19,4.26,.28,4.21,.28,'beam')
        cube(u,.225,4.26,.38,.318,.40,'foot')
    cube(0,3.99,4.32,12.69,.32,.35,'beam')
    for side in [-1,1]:
        bar3((side*3.64,2.94,4.38),(side*2.72,3.91,4.38),.20,'raw')
        cube(side*3.68,2.93,4.465,.128,.21,.075,'rust')
    n=17 if master else 11 if detail else 6
    for i in range(n):
        u=(i/(n-1)-.5)*12.5
        lintel(u-.10,u+.10,-4.72,4.91,-.106,.184,'beam')
    for z in [-1.4,1.32,3.30]:
        cube(0,roof_y(z)-.23,z,12.45,.224,.185,'dark')
    # Corrugations are an extruded continuous 3D edge. No coplanar overlay.
    n=136 if master else 52 if detail else 20
    for j in range(n):
        u=-6.73+(j+.0)*13.46/n;du=13.46/n
        v0=-4.73+rng.uniform(-.035,.035);v1=4.95+rng.uniform(-.031,.035)
        rib=[(u,v0,.010),(u+du*.23,v0,.066),(u+du*.58,v0,.064),(u+du*.82,v0,.011),(u+du,v0,.008)]
        # Sealed continuous sheet below pitch ribs. Each strip's sides are only fascia and drawn top.
        p=[(x,roof_y(z)+ym,z) for x,z,ym in rib]+[(x,roof_y(v1)+ym,v1) for x,z,ym in rib]
        m=('tin2' if j%(7 if detail else 4)==0 else 'tin') if j%11!=6 else 'rust'
        mesh(p,[(i,i+1,i+6,i+5) for i in range(4)],m)
        if master and j%3==1:
            for z in [-3.7,-.2,3.30]:
                cube(u+du*.49,roof_y(z)+.071,z,.030,.020,.035,'iron')
        p2=p[:5]+[(x,y-.032,z) for x,y,z in p[:5]]
        mesh(p2,[(i,i+1,i+6,i+5) for i in range(4)],m)
    lintel(-6.73,6.73,-4.72,4.942,-.009,.071,'tin')
    lintel(-6.72,-6.56,-4.75,4.95,.016,.13,'tin2')
    lintel(6.57,6.73,-4.75,4.95,.014,.13,'tin2')
    # Lumber racks, threaded bands and corner bracing, clear central approach.
    for side in [-1,1]:
        u=side*4.68
        for du in [-.80,.80]:
            for z in [-3.45,2.56]:
                cube(u+du,1.15,z,.139,2.16,.14,'beam')
                cube(u+du,.20,z,.23,.168,.25,'foot')
        for y in [.37,1.36]:
            cube(u,y-.068,-.44,1.64,.135,6.11,'beam')
            for z in [-2.07,1.05]:
                lumber_stack(u,y,z,2.52,1.43,level,rng)
        bar3((u+side*.78,.33,-3.39),(u+side*.78,2.26,2.60),.093,'dark')
    # Separate loading pallets, heavy bins, barrel hoops and wheel chocks.
    for u,z in [(-2.96,3.24),(3.00,3.30)]:
        for du in [-.43,0,.43]:cube(u+du,.148,z,.135,.093,1.02,'beam')
        n=11 if master else 7 if detail else 5
        for j in range(n):cube(u,.241,z+(j+.5)*1.11/n-.555,1.13,.093,1.04/n,'raw')
    case(-2.96,3.25,1.0,.69,25,detail,base=.286)
    case(-4.22,4.64,.89,.77,989,detail,base=.02)
    case(3.21,-3.47,.99,.78,37,detail)
    for u,z,r,h,b in [(-5.62,4.76,.43,1.08,.025),(5.45,4.70,.45,1.09,.022),(4.50,4.77,.37,.81,.019),(-2.25,-3.33,.42,1.01,.105)]:
        barrel(u,z,r,h,26 if master else 10 if detail else 6,b)
    for j in range(10 if master else 5 if detail else 3):
        u=6.02+j*.064
        bar3((u,.048,4.96),(u-.13,2.02+rng.uniform(-.27,.30),4.35),.093,'raw' if j%2 else 'pale')
    if master:
        for i in range(30):
            z=-3.92+i*7.84/29
            for u in [-6.399,6.399]:
                cylinder(u,1.406,z,.022,8 if master else 5,.023,'iron','X')
        for u in [-6.15,-3.74,3.74,6.14]:
            for y in [.652,2.15,3.632]:
                cylinder(u,y,4.423,.036,8 if master else 5,.023,'rust','Z')
    if master:
        # Joinery, channels and bolt arrays retained only in editable original.
        for side in [-1,1]:
            for i in range(39):
                z=-4.15+i*8.3/38
                for y in [.552,2.44]:
                    cylinder(side*6.38,y,z,.022,9,.022,'iron','X')
            for i in range(19):
                u=side*(4.00+i*.123)
                for y in [.67,1.39,2.49,3.66]:
                    cylinder(u,y,4.40,.026,9,.023,'rust' if i%3 else 'iron','Z')

    me=bpy.data.meshes.new('Western Supplies Shed | corrugated roof and tie-down racks')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='World metre projection');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k];nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.65 else (y,z) if nx>ny else (x,z)
            q=1.55 if k in ('stone','foot') else 2.34
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_WestSuppliesShed_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'weststore-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('weststore.glb' if level=='lod0' else 'weststore-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'weststore.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=350,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((3,-8,3.6),3200,(1,.94,.84),7,(0,1.7,1.4)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(-10,-29,9.9));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=17.7;aim(cam,(0,0,2.1))
    s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.adaptive_threshold=.032;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'weststore-render.png');bpy.ops.render.render(write_still=True)
