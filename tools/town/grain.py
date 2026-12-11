"""Pioneer Town grain store: individual GPT Image reference to Blender original + GLBs.
Y-up, +Z forward, origin at anchor ground, in metres.
Run: blender -b -t 6 -P tools/town/grain.py -- OUTPUT_DIR [--render]
"""
import bpy,bmesh,sys,math,random,json
from array import array
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve();dest.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
palette={
 'oak':('#78614d',.96,0,'wood'),'trim':('#9b805f',.92,0,'wood'),
 'timber':('#584638',.94,0,'wood'),'planks':('#886a50',.94,0,'wood'),
 'shadow':('#3d322b',.98,0,'wood'),'edge':('#ac8c63',.96,0,'wood'),
 'slate':('#4f5561',.89,.08,'roof'),'slate2':('#626773',.94,.06,'roof'),
 'slate3':('#4b4d55',.93,.06,'roof'),'lichen':('#686b68',.96,.05,'roof'),
 'stone':('#9c8368',.96,0,'stone'),'stone2':('#a69176',.95,0,'stone'),
 'sack':('#b4a27e',.98,0,'canvas'),'sack2':('#9c8966',.98,0,'canvas'),
 'jute':('#8e7655',.97,0,'canvas'),'iron':('#393a38',.88,.25,'metal'),
 'wheat':('#ca9d4c',.85,.08,'plain'),'straw':('#debb68',.85,.08,'plain')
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
    S=128; rng=random.Random('Pioneer granary '+k);px=array('f')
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
            n+=.075*cos(a*13*pi+b*9*pi)+.047*sin(15*a-39*b)+.023*cos(a*105*pi)
            n-=.16*max(0,sin(17*a+17*b)*cos(9*a-14*b))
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

def rough_pier(x,z,rng,top=.72,close=True):
    levels=[(0,1.),(.22,.92),(.46,.80),(top,.73)] if close else [(0,1.),(.34,.87),(top,.73)]
    for j,((a,f),(b,g)) in enumerate(zip(levels,levels[1:])):
        dx,dz=rng.uniform(-.045,.045),rng.uniform(-.035,.035)
        ring=[(-.78,-1),(.70,-1),(1,-.70),(1,.77),(.72,1),(-.71,1),(-1,.76),(-1,-.73)]
        pts=[(x+dx+u*rr*.457,hh,z+dz+v*rr*.447) for hh,rr in ((a,f),(b-.008,g)) for u,v in ring]
        ff=[tuple(reversed(range(8))),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
        mesh(pts,ff,'stone2' if j%2 else 'stone')
def grain_sack(x,y,z,w,l,h,m,close):
    N=8 if close else 6
    # Full sewn shape curves to lower flaps at the ends of each burlap parcel.
    pts=[(x+w*.5*f*cos(2*pi*j/N),y+h*.5*f*sin(2*pi*j/N),z+d*l)
         for d,f in [(-.50,.34),(-.39,.88),(.18,1),(.39,.84),(.50,.40)] for j in range(N)]
    faces=[tuple(range(N-1,-1,-1)),tuple(range(4*N,5*N))]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(4) for j in range(N)]
    mesh(pts,faces,m)
    if close:
        path=[(x-w*.19,y+.027,z+l*.503),(x,y+.051,z+l*.519),(x+w*.19,y+.021,z+l*.503)]
        for a,b in zip(path,path[1:]):bar3(a,b,.014,'jute')

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=level=='master';close=level!='lod1';rng=random.Random(15106)
    W=5.66
    # Floors visibly rest on tapered local sandstone piers. Front and back
    # air gaps are deliberate and no solid perimeter foundation fills them.
    for x in (-5.26,5.26):
        for z in (-3.92,.01,5.29):
            rough_pier(x,z,rng,close=close)
            cube(x,.74,z,.72,.16,.71,'timber')
            bar3((x,.74,z),(x,.78,z+.64),.22,'oak')
    for x in (-5.23,-2.88,2.88,5.23):
        cube(x,.76,.53,.26,.22,10.08,'timber')
    for z in (-4.49,-2.21,.04,2.42,5.53):
        cube(0,.774,z,11.49,.26,.28,'oak')
    n=24 if master else 16 if close else 8
    for i in range(n):
        u=-5.84+(i+.5)*11.68/n
        cube(u,.872,.53,11.68/n-.020,.102,10.22,('oak','planks','planks','trim')[i%4])
    for x in (-5.77,5.77):cube(x,.785,.53,.18,.225,10.23,'oak')
    for z in (-4.58,5.65):cube(0,.793,z,11.70,.20,.17,'oak')
    # Ramp top runs from road at 7.895 to the floor at 5.59, aligned to its proxy.
    M=21 if master else 12 if close else 5
    slope=lambda v:.92*(7.895-v)/2.305
    for i in range(M):
        va=5.59+i*2.305/M;vb=va+2.305/M-.011
        surface([(-1.54,slope(va),va),(2.00,slope(va),va),(2.00,slope(vb),vb),(-1.54,slope(vb),vb)],
          .073,'planks' if i%3 else 'trim')
    for xx in (-1.48,1.96):
        bar3((xx,.932,5.54),(xx,.035,7.91),.15,'oak')
        bar3((xx,.77,5.67),(xx,-.015,7.89),.14,'timber')
        cube(xx,.302,6.14,.18,.60,.17,'oak')
    # Side and rear walls ventilate through thin vertical gaps between boards.
    Z=(-4.38,-1.59,1.21,4.11)
    for s in (-1,1):
        x=s*5.47
        for z in Z:
            cube(x,2.868,z,.36,3.91,.28,'timber')
            bar3((x,4.72,z),(x,4.21,z-.47 if z>0 else z+.47),.16,'oak')
        for y in (1.01,2.59,4.78):cube(x,y,-.135,.31,.204,8.68,'timber')
        n=39 if master else 29 if close else 13
        for j in range(n):
            z=-4.31+(j+.50)*8.40/n
            cube(x,2.89,z,.132,3.70,8.40/n-.041,'oak' if j%4 else 'trim')
    for y in (1.01,2.59,4.78):cube(0,y,-4.38,11.08,.22,.28,'timber')
    n=39 if master else 28 if close else 11
    for j in range(n):
        x=-5.43+(j+.5)*10.85/n
        cube(x,2.88,-4.38,10.85/n-.033,3.76,.16,'oak' if j%5 else 'trim')
    for x in (-4.13,0,4.08):cube(x,2.83,-4.39,.25,3.97,.28,'timber')
    for x0,x1 in [(-5.61,-1.815),(2.20,5.62)]:
        n=14 if master else 9 if close else 5
        for j in range(n):
            x=x0+(j+.5)*(x1-x0)/n
            cube(x,2.87,4.11,(x1-x0)/n-.036,3.90,.18,'oak' if j%4 else 'trim')
        for y in (1.04,2.62,4.69):cube((x0+x1)/2,y,4.14,x1-x0,.19,.28,'timber')
    for x in (-1.81,2.20):cube(x,2.86,4.16,.24,3.89,.28,'oak')
    for x in (-5.47,5.47):
        cube(x,2.75,5.37,.34,3.67,.33,'oak')
        bar3((x,3.75,5.37),(x,4.48,4.51),.188,'timber')
        bar3((x,3.75,5.37),(x-math.copysign(.68,x),4.54,5.37),.18,'timber')
    cube(0,4.45,5.37,11.25,.28,.34,'oak')
    # Open sliding door sits to the right of the 4m cargo opening.
    cube(.32,4.40,4.38,10.39,.108,.096,'iron')
    for j in range(13 if close else 7):
        n=13 if close else 7;x=2.14+(j+.5)*2.72/n
        cube(x,2.60,4.36,2.72/n-.012,3.35,.20,'planks' if j%4 else 'oak')
    for y in (1.02,4.18):cube(3.50,y,4.493,2.71,.16,.13,'trim')
    bar3((2.24,1.13,4.499),(4.71,4.061,4.499),.177,'trim')
    for x in (2.44,4.57):
        cube(x,4.236,4.514,.105,.36,.105,'iron')
        cylinder(x,4.416,4.508,.100,8 if close else 6,.08,'iron','Z')
    cube(2.42,2.43,4.512,.070,.332,.076,'iron')
    # End gables feature authentic timber frame, slatted peaks and ridge monitor.
    def gable(x):return 7.81-abs(x)*.468
    for z in (-4.38,4.14):
        sg=1 if z>0 else -1
        n=32 if master else 23 if close else 12
        for j in range(n):
            x=-5.79+(j+.5)*11.58/n;h=gable(x)-4.80
            if h>.11:cube(x,4.81+h*.5,z,11.58/n-.038,h,.164,'oak' if j%3 else 'trim')
        cube(0,4.872,z+sg*.105,11.94,.238,.24,'timber')
        for x in (-6.48,6.48):
            bar3((x,gable(x)-.042,z+sg*.144),(0,7.80,z+sg*.144),.225,'oak')
            bar3((x*.53,4.93,z+sg*.108),(0,6.39,z+sg*.108),.172,'timber')
        cube(0,6.27,z+sg*.16,.215,2.83,.19,'timber')
    z0,z1=-4.89,4.65
    for s in (-1,1):
        # Underlay supports overlapping shingles, kept dark to avoid shimmer.
        surface([(0,7.85,z0),(s*6.52,gable(6.52),z0),(s*6.52,gable(6.52),z1),(0,7.85,z1)],.128,'slate3')
        n=25 if master else 15 if close else 4;m=10 if master else 7 if close else 2
        for j in range(m):
            d1=6.51-j*6.49/m;d0=max(0,d1-6.57/m)
            for i in range(n):
                zl=z0+(i-.33*(j%2))*9.57/n;zr=zl+9.57/n-.012;zl=max(z0,zl);zr=min(z1,zr)
                if zr<=zl:continue
                a,b=gable(d0)+.062,gable(d1)+.032
                mat=rng.choices(['slate','slate2','slate3','lichen'],[6,2,2,.3])[0]
                p=[(s*d0,a,zl),(s*d1,b,zl),(s*d1,b,zr),(s*d0,a,zr)]
                if master:surface(p,.052,mat)
                elif close:mesh(p+[(s*d1,b-.060,zl),(s*d1,b-.060,zr)],[(0,1,2,3),(1,4,5,2)],mat)
                else:mesh(p,[(0,1,2,3)],mat)
        for z in (z0-.03,z1+.02):
            bar3((0,7.81,z),(s*6.58,gable(6.58)-.016,z),.218,'timber')
        cube(s*6.48,gable(6.48)-.073,-.11,.185,.178,9.63,'oak')
    for side in (-1,1):
        cube(side*.53,7.98,-.20,.125,.14,7.97,'timber')
        for i in range(28 if master else 21 if close else 9):
            n=28 if master else 21 if close else 9
            cube(side*.53,8.111,-4.13+(i+.5)*7.89/n,.115,.503,7.89/n-.072,'oak')
        surface([(0,8.79,-4.35),(side*.829,8.25,-4.35),(side*.829,8.25,3.96),(0,8.79,3.96)],.105,'slate2')
        cube(side*.81,8.19,-.20,.14,.12,8.33,'timber')
    for z in (-4.21,3.78):
        plate([(-.55,7.70),(.55,7.70),(.55,8.33),(0,8.74),(-.55,8.33)],z-.066,z+.066,'oak')
    cube(0,8.77,-.20,.16,.092,8.49,'slate3')
    n=19 if master else 12 if close else 6
    for i in range(n):
        x=-6.18+i*12.36/n;q=x+12.36/n-.013
        surface([(x,5.10,3.70),(q,5.10,3.70),(q,4.53,5.96),(x,4.53,5.96)],.118,'slate2' if i%5==1 else 'slate')
        if close:bar3((x+.05,4.454,5.93),(x+.05,4.593,5.43),.103,'timber')
    cube(0,4.484,5.96,12.40,.137,.174,'oak')
    # Storage stacks and empty loading pallet, kept out of the central approach.
    for s in [-1,1]:
        x=3.10*s;z=2.48
        cube(x,1.008,z,1.93,.17,2.13,'oak')
        for i in range(7 if master else 5 if close else 3):
            n=7 if master else 5 if close else 3
            cube(x-.83+(i+.5)*1.66/n,1.10,z,1.41/n,.08,2.12,'planks')
        for j in range(3):
            for col in [-1,1] if j<2 or close else [0]:
                grain_sack(x+col*.42+rng.uniform(-.04,.04),1.25+j*.325,
                           z-.128*j+rng.uniform(-.04,.04),.91-col*.025,1.85-j*.16,.36,'sack' if (j+col)%3 else 'sack2',close)
    for j in range(5 if close else 3):
        cube(-4.14+(j-(2 if close else 1))*(.25 if close else .41),1.155,4.78,.22,.074,.79,'planks')
    for z in (4.49,5.07):cube(-4.14,1.018,z,1.35,.17,.12,'timber')
    # Golden stalks with actual elongated raised kernels.
    cube(0,6.08,4.355,1.67,1.93,.156,'timber')
    def leaf(x,y,ang,kernel):
        def t(u,v):return (x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang))
        plate([t(-.047,0),t(-.039,.092),t(0,.21),t(.041,.092),t(.049,0),t(0,-.027)],4.446,4.477,kernel)
    for j in [-2,-1,0,1,2]:
        a=(j*.047,5.275,4.459);b=(j*.25,6.44+.196*(2-abs(j)),4.457)
        bar3(a,b,.034,'wheat')
        N=5 if master else 4 if close else 2
        for k in range(N):
            f=.46+(k+.4)*.49/N
            x=a[0]+(b[0]-a[0])*f;y=a[1]+(b[1]-a[1])*f
            leaf(x-.018,y,.54-j*.12,'straw');leaf(x+.019,y+.037,-.56-j*.11,'wheat')
        leaf(b[0],b[1]-.018,-j*.17,'straw')
    for dy in [.06,.115,.176]:cube(0,5.27+dy,4.45,.34,.039,.064,'wheat')
    if master:
        for s in (-1,1):
            for y in (1.16,2.54,4.70):
                for j in range(36):
                    z=-4.23+(j+.31)*8.31/36
                    cylinder(s*5.548,y,z,.026,9,.048,'iron','X')
        for z in (-4.40,4.16):
            for i in range(40):
                x=-5.46+(i+.4)*10.78/40
                y=4.95+rng.uniform(-.055,.09)
                cylinder(x,y,z+(-.15 if z<0 else .15),.024,8,.041,'iron','Z')
    me=bpy.data.meshes.new('Granary | raised floor, slatted shell and relief')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='UV metre projection');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k]
        nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.64 or k.startswith('slate') else (y,z) if nx>ny else (x,z)
            q=2.25 if k in ('oak','planks','stone','trim','timber') else 3.2
            uv.data[j].uv=(a/q,b/q)
        if k in ('sack','sack2'):p.use_smooth=True
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_Grain_Store_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)
def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'grain-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('grain.glb' if level=='lod0' else 'grain-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='AUTO')
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'grain.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((1,-12,4.10),1460,(1,.94,.81),8,(3,-5,1.5)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(-12,-30,12.4));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=18.75;aim(cam,(.10,-.85,4.18))
    s.render.engine='CYCLES';s.cycles.samples=84;s.cycles.adaptive_threshold=.032;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=980;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'grain-render.png');bpy.ops.render.render(write_still=True)
