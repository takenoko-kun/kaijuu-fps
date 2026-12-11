"""Pioneer joinery workshop, based on its individual GPT Image reference.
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
 'plaster':('#b2a18e',.96,0,'plaster'),'stone':('#929188',.97,0,'stone'),
 'pale':('#a49b8a',.96,0,'stone'),'ruststone':('#997b60',.94,0,'stone'),'charcoal':('#696860',.98,0,'stone'),
 'mortar':('#7d7466',.98,0,'stone'),'floor':('#978776',.95,0,'plaster'),
 'raw':('#b6895e',.94,0,'wood'),'paleWood':('#c4a37b',.94,0,'wood'),
 'crate':('#987b5c',.96,0,'wood'),'oak':('#88664a',.93,0,'wood'),
 'beam':('#634b39',.95,0,'wood'),'door':('#78604a',.94,0,'wood'),'blue':('#586c72',.91,0,'wood'),
 'roof':('#2d363e',.92,0,'clay'),'shingle':('#3c474e',.93,0,'clay'),'slate':('#383e47',.89,0,'clay'),
 'iron':('#463f37',.83,.38,'metal'),'glass':('#42494a',.39,.29,'plain'),'glass2':('#666255',.45,.12,'plain')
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
    S=128; rng=random.Random('Joinery Workshop '+k);px=array('f')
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

PROFILE=[(-6.35,4.18),(-4.38,7.20),(-3.09,5.87),(-1.56,4.77),(.15,4.07),(3.20,3.51),(6.25,2.96)]
def ry(x):
    for (a,h),(b,i) in zip(PROFILE,PROFILE[1:]):
        if x<=b+.00001:return h+(i-h)*(x-a)/(b-a)
    return PROFILE[-1][1]
def panel(a,b,z0,z1,lift,t,m):
    p=[(a,ry(a)+lift,z0),(b,ry(b)+lift,z0),(b,ry(b)+lift,z1),(a,ry(a)+lift,z1)]
    surface(p,t,m)
def cross_patch(a,b,z,m,height):
    p=[(a,height,z),(b,height,z),(b,ry(b)-.18,z),(a,ry(a)-.18,z)]
    dz=.13 if z>0 else -.13
    mesh(p+[(x,y,d+dz) for x,y,d in p],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
def masonry(x,z,w,d,y,mode,r):
    cube(x,y*.5-.023,z,w,y+.045,d,'mortar')
    if mode=='far':return
    rows=4 if mode=='master' else 2;n=max(1,round(max(w,d)/(.40 if mode=='master' else .70)))
    for row in range(rows):
        for j in range(n):
            f=(j+.5)/n-.5;nudge=r.uniform(-.048,.048);k=r.choice(('stone','pale','stone','ruststone','charcoal'))
            h=y/rows
            if w>=d:cube(x+f*w+nudge,(row+.5)*h,z+math.copysign(d*.51,z),w/n-.035,h-.016,.08,k)
            else:cube(x+math.copysign(w*.51,x),(row+.5)*h,z+f*d+nudge,.075,h-.018,d/n-.032,k)
def frame(x,y,z,w,h,tilt,mode,m='raw',cross=True,paint='paleWood'):
    # Tilt around the bottom edge; unfinished frames have no glass.
    def pt(i,j,d=0):return(x+i,y+j*cos(tilt)-d*sin(tilt),z-j*sin(tilt)-d*cos(tilt))
    for a,b in [((-w*.5,0),(w*.5,0)),((-w*.5,h),(w*.5,h)),((-w*.5,0),(-w*.5,h)),((w*.5,0),(w*.5,h))]:
        bar3(pt(*a),pt(*b),.129,m)
    if cross:
        bar3(pt(0,0),pt(0,h),.081,paint)
        bar3(pt(-w*.5,.50*h),pt(w*.5,.50*h),.081,paint)
    if mode=='master':
        for i in [-.5,.5]:
            for j in [0,h]:
                u,b,v=pt(i*w,j,-.078)
                cylinder(u,b,v,.018,8,.024,'iron','Z')
def bay_window(x,y,z,w,h,mode):
    cube(x,y,z,w+.15,h+.15,.145,'beam')
    cube(x,y,z+.083,w,h,.05,'glass')
    trim='blue';r=.073
    for u in [-.5,-.167,.167,.50]:cube(x+u*w,y,z+.137,r,h+.06,.079,trim if abs(u)>.4 else 'oak')
    for v in [-.50,0,.5]:cube(x,y+v*h,z+.137,w+.06,r,.079,trim if abs(v)>.4 else 'oak')
    cube(x,y-h*.5-.08,z+.138,w+.21,.127,.243,'blue')
    if mode!='far':
        for u in [-.32,0,.33]:
            cube(x+u*w,y+.10,z+.093,.052,h*.77,.031,'glass2')
def crate(x,z,w,d,h,base,mode,r):
    cube(x,base+h*.5,z,w,h,d,'crate')
    for u in [-.46,.46]:
        for v in [-.46,.46]:cube(x+u*w,base+h*.5,z+v*d,.077,h+.021,.077,'oak')
    for j in [base+.072,base+h-.051]:
        cube(x,j,z+d*.532,w,.091,.067,'beam')
    if mode!='far':
        for j in range(8 if mode=='master' else 4):
            n=8 if mode=='master' else 4
            cube(x+(j+.5)*w/n-w*.5,base+h+.027,z,w/n-.013,.061,d,r.choice(('crate','raw','oak')))
    bar3((x-w*.4,base+.12,z+d*.526),(x+w*.40,base+h-.11,z+d*.526),.068,'oak')
def build(mode):
    verts.clear();faces.clear();mids.clear()
    r=random.Random(81131);near=mode!='far';master=mode=='master'
    # Low site sill stops well short of the street. The open bay walks through both ends.
    cube(.02,.014,0,11.91,.132,9.90,'floor')
    masonry(-3.927,4.87,4.14,.332,.68,mode,r)
    masonry(-3.93,-4.87,4.15,.338,.676,mode,r)
    masonry(-5.88,.0,.368,9.72,.672,mode,r)
    masonry(-1.837,.0,.33,9.71,.624,mode,r)
    # Closed lime-plaster side of the mill. Heavy timber frame and clerestory on street side.
    for z in [-4.898,4.898]:
        cube(-3.90,2.157,z,4.076,3.02,.267,'plaster')
        sg=math.copysign(1,z)
        for u in [-5.88,-1.773]:
            cube(u,2.29,z+sg*.093,.226,3.42,.298,'beam')
        for b in [.747,3.609]:cube(-3.901,b,z+sg*.111,4.074,.166,.268,'beam')
        for a,b in [((-5.84,2.704),(-4.99,3.551)),((-2.73,3.54),(-1.81,2.72))]:
            bar3((a[0],a[1],z+sg*.145),(b[0],b[1],z+sg*.145),.152,'oak')
        for j,u in enumerate([-5.88,-4.38,-3.09,-1.64][:-1]):
            v=[-4.38,-3.09,-1.64][j]
            cross_patch(u,v,z+.03*sg,'plaster' if sg<0 else 'glass',3.71)
            bar3((u,ry(u)-.219,z+.18*sg),(v,ry(v)-.219,z+.18*sg),.141,'beam')
        for u in [-5.76,-5.18,-4.38,-3.74,-3.09,-2.45,-1.722]:
            post=ry(u)-.174
            cube(u,(post+3.69)*.5,z+.161*sg,.119,post-3.69,.111,'oak')
        for y in [4.35,5.05]:
            for j in range(6):
                a=-5.75+j*.67;b=a+.665
                if min(ry(a),ry(b))>y+.19:
                    cube((a+b)*.5,y,z+.161*sg,b-a,.063,.103,'oak')
        if z>0:
            bay_window(-3.80,2.104,z+.152,1.555,1.548,mode)
            if near:
                for u in [-5.11,-4.19,-3.52,-2.77,-2.12]:
                    za=z+.174;yb=3.80
                    y1=min(ry(u-.30),ry(u+.31))-.25
                    if y1>yb+.28:
                        mesh([(u-.22,yb,za),(u-.03,yb,za),(u+.22,y1,za),(u+.06,y1,za)],[(0,1,2,3)],'glass2')
        else:
            cube(-3.87,1.81,z-.158,1.485,2.29,.16,'door')
            for u in [-4.62,-3.115]:cube(u,1.81,z-.237,.098,2.30,.099,'blue')
            cube(-3.867,3.01,z-.231,1.62,.116,.110,'blue')
    for s,u in [(-1,-5.881),(1,-1.842)]:
        y=ry(u)-.257
        cube(u,(y+.629)*.5,0,.237,y-.629,9.60,'plaster')
        for v in [-4.76,-1.77,1.77,4.76]:
            cube(u+s*.126,(y+.658)*.5,v,.214,y-.66,.157,'beam')
        cube(u+s*.085,y-.072,0,.167,.186,9.88,'beam')
        cube(u+s*.08,.739,0,.203,.142,9.77,'oak')
    # Roof timber and stone feet. Side cladding does not close either end of the bay.
    for u in [-1.621,5.689]:
        for v in [-4.756,0,4.756]:
            h=ry(u)-.31
            cube(u,(h+.41)*.5,v,.319,h-.41,.322,'beam')
            cube(u,.241,v,.508,.381,.48,'stone')
            if near:
                cube(u,.523,v,.331,.255,.333,'iron')
                for zz in [-.175,.175]:
                    for uu in [-.101,.101]:cylinder(u+uu,.54,v+zz,.023,7 if master else 5,.029,'iron','Z')
        for v in [-4.75,4.75]:
            d=1 if u<0 else -1
            bar3((u,ry(u)-1.24,v),(u+d*1.22,ry(u+d*1.22)-.48,v),.235,'oak')
            bar3((u,ry(u)-1.30,v),(u,ry(u)-.50,v+(-1.37 if v>0 else 1.37)),.171,'beam')
    for a,b in zip(PROFILE[1:-1],PROFILE[2:]):
        u,v=a[0],b[0]
        if u<-1.57:continue
        for zz in [-4.81,-.14,4.81]:
            bar3((u,ry(u)-.319,zz),(v,ry(v)-.319,zz),.224,'beam')
    cube(5.804,.818,0,.175,1.45,9.41,'door')
    for z in [-3.3,-1.64,0,1.64,3.3]:
        bar3((5.918,.29,z-.37),(5.918,1.51,z+.39),.10,'oak')
    for z in [-3.62,-2.21,-.73,.73,2.21,3.62]:
        if near:
            for u in [-4.31,-2.45,-.44,1.54,3.57,5.58]:
                bar3((u,ry(u)-.15,z),(u,ry(u)-.59,z),.151,'oak')
    # A continuous sealed curved saltbox shape with fitted, staggered hand-split shingle rows.
    for (u,_),(v,_) in zip(PROFILE,PROFILE[1:]):
        panel(u,v,-5.31,5.38,0,.105,'roof')
        n=max(1,round((v-u)/(.265 if master else .455 if near else .78)));bands=19 if master else 12 if near else 3
        for j in range(n):
            a=u+j*(v-u)/n+.004;b=u+(j+1)*(v-u)/n-.005
            for i in range(bands):
                z0=-5.33+i*10.73/bands+(0 if i==0 else (-.072 if j%2 else .039))
                z1=-5.33+(i+1)*10.73/bands+(0 if i==bands-1 else(-.072 if j%2 else .039))-.009
                m=r.choice(('roof','shingle','roof','slate','roof','slate'))
                panel(a,b,z0+.005,z1,.034+r.uniform(.001,.018),.048,m)
        for z in [-5.394,5.419]:
            bar3((u,ry(u)-.067,z),(v,ry(v)-.067,z),.136,'oak')
    cube(-4.38,7.204,.05,.184,.119,10.81,'slate')
    # Joiner's bench stands beside the lane, with frame held in two bench clamps.
    cube(-.963,1.094,2.241,1.17,.169,2.74,'raw')
    cube(-.95,.421,2.241,1.039,.093,2.516,'beam')
    for u in [-1.405,-.55]:
        for v in [1.01,3.45]:
            cube(u,.602,v,.135,.953,.136,'oak')
    for v in [.98,3.45]:cube(-.95,.841,v,1.104,.208,.116,'beam')
    frame(-.963,1.195,2.77,1.055,1.27,.29,mode)
    frame(-.935,1.196,1.68,.752,.758,.25,mode,'paleWood',False)
    for v in [1.07,3.39]:
        bar3((-1.52,1.055,v),(-.41,1.055,v),.077,'iron')
        cube(-.416,1.196,v,.095,.259,.182,'iron')
        cylinder(-.448,1.341,v,.046,9 if near else 6,.308,'iron','X')
        bar3((-.314,1.25,v-.131),(-.314,1.414,v+.16),.031,'oak')
    # A-framed tall leaning rack and finished sash window frames, not a plank pile.
    cx=4.279
    for dx in [-.67,.67]:
        bar3((cx+dx,.11,3.81),(cx+dx,2.73,3.267),.120,'beam')
        bar3((cx+dx,.103,2.643),(cx+dx,2.73,3.267),.120,'beam')
    for y,z in [(.35,3.74),(1.35,3.51),(2.66,3.25)]:
        bar3((cx-.75,y,z),(cx+.75,y,z),.100,'oak')
    frame(cx,.386,3.78,1.24,1.0,.208,mode,'raw',True)
    frame(cx,1.538,3.506,1.18,.967,.21,mode,'paleWood',False)
    crate(-1.06,4.108,1.12,.769,.575,.08,mode,r)
    crate(4.87,-2.75,.890,.841,.610,.08,mode,r)
    crate(-.99,-2.34,1.13,1.105,.583,.08,mode,r)
    if near:
        for j in range(92 if master else 31):
            u=-.98+r.uniform(-.66,.66); v=r.uniform(.75,3.89)
            if j%3==0:u+=r.uniform(.51,.90)
            m=r.choice(('paleWood','raw','crate'))
            x1=u+r.uniform(-.09,.079);z1=v+r.uniform(-.06,.06)
            mesh([(u,.082,v),(x1,.093+r.uniform(0,.03),z1),(x1+.068,.090,z1+.021),(u+.039,.081,v+.032)],[(0,1,2,3)],m)
    me=bpy.data.meshes.new('Pioneer Joinery | saltbox and sash workbench')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Material metres');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k];nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.65 else (y,z) if nx>ny else (x,z)
            q=1.62 if k in ('stone','pale','ruststone','mortar','floor','plaster','charcoal') else 2.26
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_JoineryWorkshop_'+mode,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'woodshop-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('woodshop.glb' if level=='lod0' else 'woodshop-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'woodshop.glb'))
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
    bpy.ops.object.camera_add(location=(12,-30,11.5));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=17.7;aim(cam,(-.18,-.05,3.42))
    s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.adaptive_threshold=.032;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'woodshop-render.png');bpy.ops.render.render(write_still=True)
