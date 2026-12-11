"""The Founders' Horn. +Z front, Y-up metre GLB, foot-centred origin."""
import bpy,bmesh,math,sys,random,json
from pathlib import Path
from array import array
from math import cos,sin,pi
from mathutils import Vector

dest=Path(sys.argv[sys.argv.index('--')+1]).resolve();dest.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
palette={
 'base':('#7a7164',.96,0,'stone'), 'slate':('#4d4943',.98,0,'stone'),
 'chalk':('#9a8b76',.93,0,'stone'), 'iron':('#513e30',.66,.68,'metal'),
 'bronze':('#876039',.59,.57,'metal'),'ochre':('#ab7a43',.56,.54,'metal'),
 'patina':('#56634b',.68,.30,'metal'),'plate':('#251c19',.58,.18,'shell'),
 'shell':('#2b211d',.49,.19,'shell'),'edge':('#463024',.56,.19,'shell'),
 'seam':('#9b5927',.63,.13,'metal'),'lit':('#e29c3e',.40,.0,'emissive'),
 'deepshade':('#29231f',.97,.0,'stone'),
}
def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def color(k):return tuple(int(palette[k][0][j:j+2],16)/255 for j in (1,3,5))
def material(k):
    raw=color(k);rough,metal,kind=palette[k][1:]; c=tuple(map(lin,raw))
    mat=bpy.data.materials.new(k);mat.use_nodes=True;mat.diffuse_color=(*c,1)
    nodes=mat.node_tree.nodes;bs=nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if kind=='emissive':
        bs.inputs['Emission Color'].default_value=(*c,1)
        bs.inputs['Emission Strength'].default_value=1.5
        return mat
    size=192;rng=random.Random("Founders' Horn "+k);px=array('f')
    im=bpy.data.images.new(k+' · baked map',width=size,height=size,alpha=False)
    for j in range(size):
        v=j/size
        for i in range(size):
            u=i/size
            d=cos(2*pi*(3*u-2*v))*cos(2*pi*(v+3*u))*.06 + sin(2*pi*(12*v+9*u))*.036 + rng.uniform(-.054,.054)
            if kind=='stone':
                wave=sin(2*pi*(7*u+4*v+.1*sin(2*pi*7*v)))+cos(2*pi*(3*u-5*v))
                d+=.095*wave-.115*max(0,sin(2*pi*(24*u-19*v))*cos(2*pi*(21*v+11*u)))
            if kind=='shell':
                fold=sin(2*pi*(8*u+3*v+.23*sin(2*pi*(v-4*u))))
                d+=.081*fold+.051*sin(2*pi*(43*u-7*v))+.11*cos(2*pi*(v+u*2))
            if kind=='metal':
                d+=.156*cos(2*pi*(u+3*v))*sin(2*pi*(2*u-v))-.055*max(0,sin(2*pi*(32*u-6*v)))
            px.extend((*[max(.008,min(.98,z*(1+d))) for z in raw],1))
    im.pixels.foreach_set(px);im.pack()
    tex=nodes.new('ShaderNodeTexImage');tex.image=im;mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return mat
mats={k:material(k) for k in palette}
pts=[];fcs=[];keys=[]
def mesh(p,f,k):
    n=len(pts);pts.extend((x,-z,y) for x,y,z in p);fcs.extend(tuple(i+n for i in f0) for f0 in f);keys.extend([k]*len(f))
def quad(a,b,c,d,k):mesh((a,b,c,d),[(0,1,2,3)],k)
def box(x,y,z,w,h,d,k):
    p=[(x+a*w/2,y+b*h/2,z+c*d/2) for a,b,c in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    mesh(p,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,3,7,4),(1,2,6,5)],k)
def polygon(x,z,levels,n,key,cap=True):
    p=[(x+r*cos(2*pi*i/n+pi/8),h,z+r*sin(2*pi*i/n+pi/8)) for h,r in levels for i in range(n)]
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(levels)-1) for i in range(n)]
    if cap:
        f += [tuple(range(n-1,-1,-1)),tuple(range(len(p)-n,len(p)))]
    mesh(p,f,key)
def stud(x,y,z,r,n,k):
    p=[(x+cos(2*pi*i/n)*r,y+sin(2*pi*i/n)*r,z) for i in range(n)]
    mesh([*p,(x,y,z+r*.42)],[(i,(i+1)%n,n) for i in range(n)],k)
def bar(a,b,d,k):
    a,b=Vector(a),Vector(b);v=b-a
    p=v.cross(Vector((0,0,1)))
    if p.length<.001:p=v.cross(Vector((0,1,0)))
    p.normalize();q=v.cross(p).normalized()
    r=[tuple(c+(i*p+j*q)*d*.5) for c in (a,b) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    mesh(r,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
def cat(a,b,c,d,t):
    return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
def horn_point(track,t,angle,lift=0):
    s=max(0,min(len(track)-1.,t));i=min(len(track)-2,int(s));u=s-i
    a,b,c,d=[track[k] for k in (max(0,i-1),i,i+1,min(i+2,len(track)-1))]
    vals=[cat(p,q,r,s,u) for p,q,r,s in zip(a,b,c,d)]
    x,y,z,w,h=vals
    v=Vector((c[0]-a[0],c[1]-a[1],0))
    vv=Vector((d[0]-b[0],d[1]-b[1],0))
    v=v.lerp(vv,u).normalized()
    fr=1+.066*cos(6*angle+t*.24)+.040*sin(3*angle-.83*t)
    X=(max(w,.012)*fr+lift)*cos(angle)
    Z=(max(h,.012)*fr+lift)*sin(angle)
    return (x-v.y*X,y+v.x*X,z+Z)

main=[(-.58,.66,.22,1.21,.83),(-.61,1.35,.28,1.37,1.01),(-.40,2.18,.22,1.10,.90),
      (.10,3.05,.17,.80,.67),(.88,3.85,.08,.60,.52),(1.57,4.83,-.04,.45,.37),
      (2.18,5.87,-.08,.34,.27),(2.59,6.44,-.11,.23,.205),
      (2.65,6.84,-.12,.15,.13),(2.47,7.14,-.15,.095,.081),(2.06,7.16,-.12,.016,.014)]
spur=[(2.38,6.07,-.08,.295,.252),(2.78,6.49,-.07,.23,.195),
      (3.23,6.65,-.04,.15,.12),(3.55,6.93,-.03,.10,.079),(3.66,7.18,-.02,.014,.011)]
rear=[(-1.05,1.20,.19,.80,.63),(-1.48,2.08,.16,.60,.47),
      (-1.58,2.91,.09,.40,.28),(-1.39,3.63,.05,.22,.17),(-.98,4.17,.04,.016,.013)]
def horn(track,mode,seed):
    n={'master':40,'lod0':24,'far':12}[mode];row=(len(track)-1)*{'master':6,'lod0':3,'far':2}[mode]
    rng=random.Random(seed)
    for i in range(row):
        a=i*(len(track)-1)/row;b=(i+1)*(len(track)-1)/row
        for j in range(n):
            ang=2*pi*j/n;A=2*pi*(j+1)/n
            ind=(j*5//n+i*2//row)%6
            k=('shell','shell','plate','shell','edge','shell')[ind]
            if rng.random()<.07:k='plate'
            quad(horn_point(track,a,ang),horn_point(track,b,ang),horn_point(track,b,A),horn_point(track,a,A),k)
    mesh([horn_point(track,0,j*2*pi/n) for j in range(n)],[tuple(reversed(range(n)))],'shell')
    mesh([horn_point(track,len(track)-1,j*2*pi/n) for j in range(n)],[tuple(range(n))],'edge')
def scales(mode):
    # Overlapping armor segments grow from the base instead of cutting it into simple spheres.
    patches=[(.12,1.06,.17,1.38),(.26,1.21,1.47,2.62),(.53,1.63,2.57,3.12),
             (1.0,2.18,.11,1.49),(1.26,2.57,1.51,2.61),(1.51,2.68,2.67,3.11),
             (.10,1.15,3.10,4.62),(.28,1.65,4.71,5.88),(1.27,2.15,3.22,5.03),
             (1.69,2.75,5.04,6.31)]
    for i,(a,b,g,G) in enumerate(patches):
        n=9 if mode=='master' else 5
        def pt(row,j,h):
            t=a+(b-a)*row
            z=j/n;wave=.092*sin(pi*z)*sin(pi*(row+.16))-.038*cos(5*pi*z+i)
            return horn_point(main,t+wave,g+(G-g)*z,h)
        for j in range(n):
            shade=.08+.08*sin(pi*(j+.5)/n)
            p,q=pt(.0,j,.04),pt(.0,j+1,.04)
            r,s=pt(.6,j,shade),pt(.6,j+1,shade)
            v,w=pt(1,j,.027),pt(1,j+1,.027)
            quad(p,q,s,r,'edge' if i%4==3 else 'shell')
            quad(r,s,w,v,'plate' if i%5==3 else 'shell')
            if i in (0,1,3,5,6,7,8):
                quad(pt(.012,j,.05),pt(.012,j+1,.05),pt(.055,j+1,.055),pt(.055,j,.055),'seam')
def arch(mode):
    n={'master':35,'lod0':20,'far':11}[mode]
    mm=[110+i*(320/n) for i in range(n+1)]
    def val(a,r,z):a=math.radians(a);return (cos(a)*r,3.15+sin(a)*r,z)
    for i,(a,b) in enumerate(zip(mm,mm[1:])):
        r,R=2.475,2.736
        z,Z=-.45,-.77
        quad(val(a,r,z),val(b,r,z),val(b,R,z),val(a,R,z),'patina' if i%9 in (2,6) else 'bronze')
        quad(val(a,r,Z),val(b,r,Z),val(b,R,Z),val(a,R,Z),'bronze')
        quad(val(a,r,z),val(b,r,z),val(b,r,Z),val(a,r,Z),'iron')
        quad(val(a,R,z),val(b,R,z),val(b,R,Z),val(a,R,Z),'iron')
        for rad in (r+.016,R-.018):
            quad(val(a,rad-.010,z+.006),val(b,rad-.010,z+.006),val(b,rad+.010,z+.006),val(a,rad+.010,z+.006),'ochre')
        if mode!='far':
            x,y,z=val(.5*(a+b),2.602,-.436);stud(x,y,z,.046,8,'ochre')
    for a in (110,430):
        quad(val(a,2.475,-.45),val(a,2.736,-.45),val(a,2.736,-.77),val(a,2.475,-.77),'ochre')
    for s in (-1,1):
        x=s*2.89;p=s*2.51
        box(x,.73,-.61,.79,.18,.78,'chalk')
        box(x,.855,-.61,.68,.122,.66,'iron')
        profile=[(x-.30,.914),(x+.30,.914),(p+.130,2.903),(p-.130,2.903)]
        points=[(x,y,z) for z in (-.87,-.355) for x,y in profile]
        mesh(points,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'bronze')
        bar((x+.27,.91,-.304),(p+.132,2.85,-.304),.073,'iron')
        bar((x-.27,.91,-.304),(p-.132,2.85,-.304),.073,'iron')
        box(p,2.851,-.535,.376,.450,.524,'iron');stud(p,2.846,-.248,.135,10,'ochre')
        if mode!='far':
            for i in range(5):
                t=(i+.49)/6;stud(x*(1-t)+p*t,.994+t*1.628,-.333,.047,8,'iron')
def pedestal(mode):
    polygon(0,0,[(-.045,4.07),(.093,4.07),(.130,3.995)],8,'slate')
    polygon(0,0,[(.110,3.935),(.195,3.935),(.233,3.858)],8,'chalk')
    polygon(0,0,[(.216,3.82),(.594,3.615),(.631,3.518)],8,'base')
    polygon(0,0,[(.615,3.492),(.647,3.492)],8,'chalk')
    for i in range(8):
        a=i*pi/4+pi/8; A=a+pi/4
        def pt(a,r,y):return r*cos(a),y,r*sin(a)
        bar(pt(a,1.69,.652),pt(a,3.438,.652),.031,'bronze')
        bar(pt(a,3.44,.654),pt(A,3.44,.654),.035,'bronze')
        if mode=='far':continue
        for j in (1,2,3):
            t=j/4
            def m(r,y):
                p=Vector(pt(a,r,y));q=Vector(pt(A,r,y));return p.lerp(q,t)
            bar(m(3.811,.229),m(3.614,.59),.017,'slate')
    polygon(-.45,.12,[(.638,1.61),(.71,1.61),(.846,1.54),(.9,1.46)],16 if mode=='far' else 24,'iron')
    for i in range(14 if mode=='far' else 24):
        a=i*2*pi/(14 if mode=='far' else 24)
        x=-.45+1.57*cos(a);z=.12+1.57*sin(a)
        polygon(x,z,[(.766,.033),(.857,.033)],6,'ochre')
    # Bronze plaque centered on front facet, twin protected amber guide lights.
    box(0,.401,3.481,1.05,.306,.098,'iron')
    box(0,.407,3.539,.938,.238,.045,'bronze')
    for x in (-.433,.433):
        for y in (.327,.49):stud(x,y,3.565,.024,7,'ochre')
    for s in (-1,1):
        x=s*1.17
        box(x,.382,3.48,.52,.29,.140,'deepshade')
        box(x,.377,3.558,.386,.170,.075,'lit')
        for d in (-.143,0,.143):box(x+d,.377,3.606,.026,.181,.031,'iron')
        for y in (.279,.473):box(x,y,3.585,.438,.041,.085,'iron')

def build(mode):
    pts.clear();fcs.clear();keys.clear()
    pedestal(mode);arch(mode)
    horn(main,mode,902);horn(rear,mode,772);horn(spur,mode,173)
    if mode!='far':scales(mode)
    me=bpy.data.meshes.new('Founders_Horn_'+mode)
    me.from_pydata(pts,[],fcs);me.update()
    for mat in mats.values():me.materials.append(mat)
    index={k:i for i,k in enumerate(mats)}
    for p,k in zip(me.polygons,keys):
        p.material_index=index[k];p.use_smooth=k in ('shell','plate','edge')
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000005)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        nx,ny,nz=map(abs,p.normal)
        for i in p.loop_indices:
            v=me.vertices[me.loops[i].vertex_index].co
            a,b=(v.x,v.y) if nz>.74 else (v.y,v.z) if nx>ny else (v.x,v.z)
            uv.data[i].uv=(a/2.12,b/2.12)
    me.calc_loop_triangles()
    ob=bpy.data.objects.new('Founders_Horn_'+mode,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

out={}
for level in ('master','lod0','far'):
    ob,n=build(level);out[level]=n
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'founders-horn-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('founders-horn.glb' if level=='lod0' else 'founders-horn-far.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=88)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(out,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'founders-horn.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.051))
    g=bpy.data.materials.new('Warm quarry ground');g.diffuse_color=(.213,.193,.169,1)
    bpy.context.object.data.materials.append(g)
    for pos,power,c,size,focus in [
      ((-9,-14,16),7850,(1,.89,.72),9,(0,0,3.2)), ((8,-13,10),3850,(.77,.88,1),10,(0,0,3.4)),
      ((5,7,12),5460,(1,.92,.77),8,(0,0,4)), ((0,-4.4,1.5),85,(1,.75,.37),2.5,(0,0,.45))
    ]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,focus)
    s.world=bpy.data.worlds.new('Cloudlight');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.34,.41,.52,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.52
    bpy.ops.object.camera_add(location=(4.50,-22.1,7.09));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=12.95;aim(cam,(.08,-.05,3.58))
    s.render.engine='CYCLES';s.cycles.samples=46;s.cycles.adaptive_threshold=.023;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1200;s.render.resolution_y=900;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'巨角の碑.png');bpy.ops.render.render(write_still=True)
