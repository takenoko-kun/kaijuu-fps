"""Frontier produce market, modeled from the GPT Image concept sheet.
Run: blender -b -t 6 -P tools/town/market.py -- OUTPUT_DIR [--render]
One unit = one metre; +Z is the entrance side in the game.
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
 'mortar':('#958372',.93,0,'stone'),'cobble':('#8e8272',.94,0,'stone'),
 'ledge':('#a4937f',.96,0,'stone'),'beam':('#795638',.95,0,'wood'),
 'board':('#97704b',.94,0,'wood'),'dark':('#51402f',.95,0,'wood'),
 'shingle':('#75624f',.95,0,'shingle'),'wornroof':('#897159',.93,0,'shingle'),
 'canvas':('#a35543',.95,0,'fabric'),'linen':('#c2aa84',.95,0,'fabric'),
 'teal':('#4e7473',.95,0,'fabric'),'tan':('#a18a67',.94,0,'fabric'),
 'brass':('#bd8b44',.65,.46,'metal'),'iron':('#524d46',.78,.36,'metal'),
 'leaf':('#728445',.92,0,'plain'),'paleleaf':('#9c9a49',.92,0,'plain'),
 'fruit':('#c39945',.91,0,'plain'),'paprika':('#a46742',.91,0,'plain'),
 'amber':('#bc8a52',.68,0,'plain'),'darkglass':('#4c4031',.63,0,'plain'),
}
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def material(k):
    h,r,m,kind=palette[k];raw=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    mat=bpy.data.materials.new(k);mat.use_nodes=True;mat.use_backface_culling=False
    bs=mat.node_tree.nodes.get('Principled BSDF');mat.diffuse_color=(*map(lin,raw),1)
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['Metallic'].default_value=m;bs.inputs['Roughness'].default_value=r
    if kind=='plain':return mat
    S=128; rng=random.Random('Pioneer market '+k);px=array('f')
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
        if kind=='shingle':
            row=int(b*7);xi=(a*6+(row%2)*.53)%1;yi=(b*7)%1
            n+=.11*sin((a*13+b*5.1)*2*pi)-.24*(yi<.10)-.19*(xi<.055)+.075*yi
        if kind=='fabric':
            n+=.022*sin(a*68*pi)+.027*cos(b*76*pi)+.08*cos(a*9*pi+b*5*pi)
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

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=level=='master';close=level!='lod1'
    rng=random.Random(56941)
    def thick(p,k,t=.08):surface(p,t,k)
    def cloth(p,k):
        # Two-sided cloth material; only the masters have closed thickness on each cell.
        if master:thick(p,k,.037)
        else:
            mesh(p,[(0,1,2,3)],k)

    def slab(a,b,c,d,y,k):cube((a+b)/2,y,(c+d)/2,b-a,.18,d-c,k)
    def jamb(x,z,y,m='beam',d=.39,foot=True):
        cube(x,y*.5,z,d,y,d,m)
        if foot:cube(x,.245,z,d+.20,.50,d+.20,'ledge')
        if close:cube(x,y-.66,z,d+.07,.11,d+.07,'iron')
    def pane(x,z,sgn=1):
        cube(x,2.36,z,1.56,1.18,.14,'board')
        cube(x,2.37,z+sgn*.085,1.27,.91,.055,'darkglass')
        for t in (-.42,0,.42):cube(x+t,2.37,z+sgn*.121,.065,.91,.066,'board')
        cube(x,2.30,z+sgn*.124,1.27,.062,.07,'board')
        cube(x,1.845,z+sgn*.15,1.66,.13,.34,'ledge')
        if close:
            for t in (-.29,.19):cube(x+t,2.47,z+sgn*.118,.19,.30,.021,'amber')
    slab(-11.75,11.75,-6.99,7.08,-.035,'cobble')
    for x in (-6.90,6.90):slab(x-4.85,x+4.85,5.79,7.12,.045,'ledge')
    # Stone back rooms with an uninterrupted central passage, front to rear.
    for sg in (-1,1):
        x=sg*6.90
        cube(x,2.05,-5.22,9.04,4.10,3.12,'mortar')
        cube(x,.33,-5.24,9.39,.66,3.40,'ledge')
        cube(x,3.95,-5.27,9.35,.25,3.31,'beam')
        pane(sg*6.39,-6.82,-1)
        pane(sg*7.02,-3.60,1)
        out=sg*11.42
        cube(out,1.88,-1.65,.34,3.76,3.66,'mortar')
        cube(out,3.76,-1.65,.44,.21,3.68,'beam')
        jamb(sg*2.39,-6.83,4.34)
        jamb(sg*11.42,-.05,4.15)
        cube(sg*6.98,4.99,-3.19,8.94,.24,.32,'beam')
        for x in (sg*2.63,sg*7.15,sg*11.23):
            cube(x,4.51,-3.27,.21,1.26,.29,'beam')
    # Long rear shingle roof. The portal gable is perpendicular and higher.
    m=19 if master else 9 if close else 3
    for z0,z1,h0,h1 in [(-7.04,-4.93,4.13,5.89),(-4.93,-2.86,5.89,4.17)]:
        for i in range(m):
            a=-11.99+23.98*i/m;b=-11.99+23.98*(i+1)/m
            thick([(a,h0,z0),(b,h0,z0),(b,h1,z1),(a,h1,z1)],'wornroof' if i%7==2 else 'shingle',.14)
            if close and i%2==0:
                bar3((a,h0-.22,z0),(a,h1-.22,z1),.13,'beam')
    cube(0,5.91,-4.93,24.1,.18,.32,'board')
    cube(9.05,5.49,-6.09,1.0,2.53,1.07,'mortar')
    cube(9.05,6.83,-6.09,1.31,.24,1.35,'ledge')
    cube(9.05,6.958,-6.09,.67,.018,.72,'dark')
    for z in (-6.94,.48,6.76):
        for sg in (-1,1):
            x=sg*2.40
            jamb(x,z,4.65)
            bar3((x,3.60,z),(sg*1.24,4.65,z),.28,'beam')
            bar3((x,4.55,z),(0,6.54,z),.33,'beam')
        bar3((-2.43,4.65,z),(2.43,4.65,z),.34,'beam')
        bar3((0,4.70,z),(0,6.53,z),.22,'board')
    for sg in (-1,1):
        for i in range(12 if master else 6 if close else 2):
            n=12 if master else 6 if close else 2
            zz=-7.16+14.28*i/n;ze=zz+14.28/n
            thick([(0,6.72,zz),(sg*2.99,4.60,zz),(sg*2.99,4.60,ze),(0,6.72,ze)],'wornroof' if i%6==3 else 'shingle',.14)
        bar3((0,6.69,7.13),(sg*2.98,4.56,7.13),.19,'board')
        bar3((sg*2.88,4.53,-7.18),(sg*2.88,4.53,7.14),.14,'beam')
    cube(0,6.72,-.03,.26,.17,14.42,'board')
    # Raised sign makes the building's purpose legible from the street.
    profile=[(-1.42,4.85),(1.42,4.85),(1.69,5.14),(1.47,5.88),
             (.97,6.02),(-.95,6.02),(-1.46,5.86),(-1.68,5.15)]
    plate(profile,6.86,7.12,'board')
    plate([(x*.91,5.42+(y-5.42)*.80) for x,y in profile],7.122,7.157,'dark')
    def scale(x,y,z,s):
        def b(a,d,w=.05):bar3((x+a[0]*s,y+a[1]*s,z+a[2]*s),(x+d[0]*s,y+d[1]*s,z+d[2]*s),w*s,'brass')
        b((0,-.37,0),(0,.41,0),.10)
        b((-.60,.17,0),(.60,.17,0),.08)
        b((-.28,-.38,0),(.28,-.38,0),.075)
        for u in (-.52,.52):
            for t in (-.17,.17):b((u,.14,0),(u+t,-.24,0),.044)
            b((u-.21,-.24,0),(u+.21,-.24,0),.09)
    scale(0,5.42,7.21,1.18)
    # Left canopy: tessellated striped canvas sagging between the stretched ends.
    N=17 if master else 11 if close else 7;M=11 if master else 6 if close else 3
    def red(u,v):
        xx=-11.65+9.25*u;zz=6.91-9.86*v+.10*sin(pi*u)
        yy=3.62+1.87*v-.33*sin(pi*v)-.14*sin(pi*u*4)**2*(1-.61*v)
        return (xx,yy,zz)
    for i in range(N):
      a=i/N;b=(i+1)/N
      for j in range(M):
        c=j/M;d=(j+1)/M
        p=[red(a,c),red(b,c),red(b,d),red(a,d)]
        cloth(p,'canvas' if i%3!=2 else 'linen')
      A=red(a,0);B=red(b,0)
      ia=red(a+.08/N,0);ib=red(b-.08/N,0)
      thick([A,B,(ib[0],ib[1]-.16,ib[2]+.028),(ia[0],ia[1]-.16,ia[2]+.028)],
            'canvas' if i%3!=2 else 'linen',.037)
    for u in (0,.49,1):
        a=red(u,0);b=red(u,1)
        bar3((a[0],a[1]-.09,a[2]),(b[0],b[1]-.09,b[2]),.15,'beam')
    # Two hooped teal supports, one visibly set back and lower.
    def hoop(x,width,front,zback,r,h):
        L=17 if master else 11 if close else 7
        R=9 if master else 5 if close else 2
        def pt(a,t):
            return (x-width/2*cos(a),h+r*sin(a)-.11*sin(t*pi),front+(zback-front)*t)
        for i in range(L):
            a=i*pi/L;b=(i+1)*pi/L
            for j in range(R):
                c=j/R;d=(j+1)/R
                p=[pt(a,c),pt(b,c),pt(b,d),pt(a,d)]
                cloth(p,'teal' if i%8!=6 or j%4!=2 else 'tan')
        for t in (0,1) if not close else (0,.34,.68,1):
            for i in range(L):
                a=pt(i*pi/L,t);b=pt((i+1)*pi/L,t)
                bar3((a[0],a[1]+.034,a[2]),(b[0],b[1]+.034,b[2]),.077,'board')
        for j in range(L):
            X=x-width/2+width*j/L;Y=x-width/2+width*(j+1)/L
            v=.26*sin(pi*j/L);w=.26*sin(pi*(j+1)/L)
            thick([(X,h,front+.018),(Y,h,front+.018),(Y,h-.10-w,front+.078),(X,h-.10-v,front+.078)],'teal',.042)
    hoop(4.76,4.63,6.83,-3.05,2.00,3.57)
    hoop(9.47,4.56,6.28,-3.06,1.64,3.47)
    fronts=[(-11.47,6.81),(-7.14,6.81),(7.11,6.31),(11.49,6.23)]
    for x,z in fronts:
        jamb(x,z,3.64)
        q=.82 if x<0 else -.82
        bar3((x,2.60,z),(x+q,3.52,z),.165,'board')
        bar3((x,2.63,z),(x,3.54,z-1.00),.156,'board')
        if close:
            for j in range(4 if master else 2):
                bar3((x-.23,3.17+j*.058,z+.236),(x+.23,3.19+j*.058,z+.236),.036,'tan')
    # Display stands and slatted storage. Respect player movement footprint.
    def boxcrate(x,y,z,dx,dz,k='board',dy=.78):
        cube(x,y+dy*.46,z,dx,dy*.92,dz,k)
        for a in (-1,1):
            cube(x+a*(dx*.5-.14),y+dy*.53,z+dz*.51,.18,dy,.11,'beam')
            cube(x,y+dy*(.84 if a==1 else .18),z+dz*.52,dx,.125,.104,'dark')
            cube(x+a*(dx*.5+.020),y+dy*.83,z,.096,.115,dz,'beam')
        if close:
            for v in (-.25,.03,.29):cube(x,y+dy*v+dy*.54,z+dz*.512,dx*.68,.069,.042,'board')
    def barrel(x,z,rad,H=.93):
        N=13 if master else 8 if close else 6
        pp=[(x+rad*rr*cos(2*pi*i/N),y,z+rad*rr*sin(2*pi*i/N)) for rr,y in ((.79,.05),(1,H*.48),(.79,H)) for i in range(N)]
        ff=[tuple(reversed(range(N))),tuple(range(2*N,3*N))]
        for row in (0,1):
            for k in range(N):
                a=row*N+k;b=row*N+(k+1)%N
                ff.append((a,b,b+N,a+N))
        mesh(pp,ff,'board')
        for ht in (.23,.76):
            cylinder(x,H*ht,z,rad*.921,N,.085,'iron',inside=rad*.895 if master else 0)
    wares=[(-9.43,5.32,3.28,1.48,'leaf'),(-4.82,5.60,3.05,1.50,'fruit'),(4.77,5.65,3.18,1.38,'paleleaf'),(9.26,4.72,3.06,1.48,'fruit')]
    for x,z,dx,dz,k in wares:
        boxcrate(x,0,z,dx,dz,dy=1.20)
        cube(x,1.18,z,dx+.14,.13,dz+.16,'board')
        cube(x,1.285,z-dz*.46,dx+.12,.15,.088,'beam')
        cube(x,1.285,z+dz*.47,dx+.12,.15,.088,'beam')
        nc=22 if master else 11 if close else 5
        for j in range(nc):
            a=(j%(6 if master else 5))-2.;b=j//(6 if master else 5)
            nx=x+a*(dx*.144)+rng.uniform(-.09,.09);nz=z-dz*.31+b*(dz*.23)+rng.uniform(-.055,.055)
            y=1.34+rng.uniform(.015,.10)
            r=rng.uniform(.125,.205)
            cylinder(nx,y,nz,r,7 if master else 5 if close else 4,r*1.46,k if j%5 else ('paprika' if k=='fruit' else 'paleleaf'))
        if close:
            cube(x,1.01,z+dz*.54,dx*.40,.47,.071,'tan' if x<0 else 'linen')
        sy=2.61
        bar3((x,3.81,z+.1),(x,sy+.39,z+.1),.036,'iron')
        scale(x,sy,z+.12,.63 if close else .56)
        for y in (.80,1.60,2.24):
            cube(x,y,-2.17,dx+.08,.128,.67,'dark')
            if close:
                for j in range(6 if master else 3):
                    t=(j-(2.5 if master else 1))*dx/(7 if master else 4)
                    cylinder(x+t,y+.26,-2.07,.18,8 if master else 5,.38,'tan' if j%3==0 else 'board')
        for sg in (-1,1):jamb(x+sg*dx*.50,-2.15,2.37,d=.12,foot=False)
    for x,z in [(-11.03,4.03),(7.15,5.73),(10.34,6.26),(-9.45,-7.00),(10.42,-7.00)]:
        barrel(x,z,.43,.99)
    for x,z in [(-8.72,1.20),(-10.18,-.45),(8.96,-.12),(9.18,-6.99)]:
        boxcrate(x,0,z,1.27,.87)
        if close:boxcrate(x-.13,.79,z,.81,.64,dy=.59)
    if close:
        for sgn in (-1,1):
            for i in range(20 if master else 8):
                z=-6.5+i*(13/(19 if master else 7))
                x=sgn*(1.55+.160*sin(i*3.1))
                cube(x,.052,z,.83,.067,.51,'ledge' if i%3 else 'cobble',rng.uniform(-.07,.07))
        for loc in [(-10.67,6.39),(3.11,6.39)]:
            x,z=loc
            for j in range(5 if master else 2):
                bar3((x-.28,2.92-j*.14,z),(x+.18,2.56-j*.14,z+.10),.074,'leaf')
    me=bpy.data.meshes.new('Market stalls, timber passage and storage')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='UV metre projection');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k]
        nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.63 or k in ('shingle','wornroof','canvas','linen','teal') else (y,z) if nx>ny else (x,z)
            q=2.84 if k in ('mortar','ledge','cobble') else 2.49
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_Market_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n
    print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'market-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('market.glb' if level=='lod0' else 'market-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='AUTO')
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'market.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=210,location=(0,0,-.045))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.23,.212,.181,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,target in [
      ((-17,-23,32),17500,(1,.89,.76),21,(0,0,4.4)),
      ((19,-19,19),11400,(.78,.87,1),14,(0,0,4)),
      ((-5,-15,4),1820,(1,.88,.73),7,(-1,-4,1.9)),
      ((4,16,16),12900,(1,.85,.72),12,(0,0,6)),
      ((0,-13,4.5),760,(1,.81,.55),5,(0,-4,1.7))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,target)
    s.world=bpy.data.worlds.new('Overcast upland');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.42,.46,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.62
    bpy.ops.object.camera_add(location=(12,-40,16));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=31.7;aim(cam,(0,-.10,3.23))
    s.render.engine='CYCLES';s.cycles.samples=84;s.cycles.adaptive_threshold=.03;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.resolution_x=1250;s.render.resolution_y=840;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'market-render.png');bpy.ops.render.render(write_still=True)
