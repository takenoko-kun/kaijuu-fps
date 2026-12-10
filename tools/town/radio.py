"""Frontier relay station, modeled from the GPT Image design.
Run: blender -b -t 6 -P tools/town/radio.py -- OUTPUT_DIR [--render]
Game coordinates: +Z front, Y up, metres. Antenna details are decorative.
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
 'sandstone':('#a28e74',.94,0,'stone'),'foot':('#8d7964',.96,0,'stone'),
 'clad':('#566b62',.90,.27,'zinc'),'patina':('#637a6c',.91,.20,'zinc'),
 'roof':('#756a63',.84,.33,'zinc'),'rust':('#945f46',.88,.23,'metal'),
 'bare':('#7e8277',.83,.45,'metal'),'iron':('#424540',.82,.39,'metal'),
 'door':('#60574e',.91,.28,'metal'),'dark':('#302f2b',.89,0,'plain'),
 'dish':('#beaf94',.87,.23,'dish'),'dishback':('#9b9280',.86,.36,'dish'),
 'ivory':('#d6c7a7',.62,.07,'plain'),'wood':('#836c50',.95,0,'wood'),
 'glass':('#4d514a',.39,.12,'plain'),'amber':('#edaa5b',.64,0,'glow'),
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
    S=128; rng=random.Random('Pioneer radio '+k);px=array('f')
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
        if kind=='dish':
            n += .06*sin(16*a+9*b)+.038*cos(a*46+b*20)+.11*((a-.48)**2+(b-.49)**2)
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
    rng=random.Random(19102)
    # Separate masses: tall stone cable headhouse to the left, inset covered
    # entrance, and a lower ribbed metal control room supporting one dish.
    cube(-.03,.035,-.25,11.95,.15,10.60,'foot')
    cube(-4.12,.41,-.37,3.62,.82,10.00,'foot')
    cube(3.35,.38,-.40,4.99,.76,9.91,'foot')
    cube(-4.12,3.86,-.46,3.45,7.72,10.00,'sandstone')
    cube(3.35,2.61,-.48,4.93,5.22,9.97,'clad')
    cube(-.82,2.50,-1.55,3.20,5.00,7.83,'clad')
    cube(-.85,4.83,-1.31,3.24,.46,7.97,'rust')
    # The left roof planes slope across the silhouette. The right roof
    # remains low, with the steel stand making the dish visibly supported.
    plate([(-5.89,7.70),(.85,7.70),(.85,7.78),(-5.89,8.77)],-5.52,4.63,'clad')
    cube(-1.08,6.30,-.97,2.69,2.80,7.86,'clad')
    xx0,xx1=-6.07,.96
    def head_y(x):return 8.91-(x+6.07)*.157
    def roof_rect(x0,x1,z0,z1,y0,y1,k):
        surface([(x0,y0,z0),(x1,y1,z0),(x1,y1,z1),(x0,y0,z1)],.13,k)
    K=27 if master else 14 if close else 3
    for j in range(K):
        z0=-5.75+j*10.61/K;z1=z0+10.61/K
        roof_rect(xx0,xx1,z0,z1,head_y(xx0),head_y(xx1),'roof' if j%7 else 'bare')
        if close:bar3((xx0,head_y(xx0)+.012,z0),(xx1,head_y(xx1)+.012,z0),.047,'rust')
    for z in (-5.77,4.88):bar3((xx0,head_y(xx0)-.06,z),(xx1,head_y(xx1)-.06,z),.23,'rust')
    for x in (-5.91,.86):cube(x,head_y(x)-.09,-.45,.24,.23,10.57,'rust')
    X=(.73,5.98)
    K=23 if master else 10 if close else 4
    for j in range(K):
        a=X[0]+j*(X[1]-X[0])/K;b=a+(X[1]-X[0])/K
        surface([(a,5.29,-5.67),(b,5.29,-5.67),(b,5.49,4.78),(a,5.49,4.78)],.13,'roof' if j%6 else 'patina')
    for x in X:bar3((x,5.31,-5.68),(x,5.49,4.81),.21,'bare')
    for z in (-5.66,4.79):cube(3.36,5.43,z,5.28,.25,.24,'rust')
    for x in (-5.68,-2.52,.91,5.78):cube(x,2.90,4.53,.20,5.73,.20,'bare')
    cube(-4.11,5.20,4.59,3.22,.18,.19,'rust')
    for j in range(5 if master else 3):
        z=-4.56+j*1.68
        cube(5.85,1.41+(j%2)*.79,z,.092,1.09,1.28,'rust' if j%2 else 'patina')
    for x,z,sgn in [(-4.1,4.58,1),(-3.93,-5.51,-1)]:
        cube(x,6.87,z,1.62,2.31,.105,'bare')
        cube(x,6.89,z+sgn*.074,1.36,2.04,.11,'dark')
        cube(x,6.93,z+sgn*.141,1.21,1.83,.033,'glass')
        for q in (-.43,.42):
            cube(x+q,6.92,z+sgn*.167,.036,1.81,.05,'bare')
        for v in (6.47,6.99,7.56):
            cube(x,v,z+sgn*.164,1.24,.047,.054,'bare')
        cube(x-.18,7.27,z+sgn*.17,.26,.055,.03,'amber')
        cube(x,5.73,z+sgn*.11,1.72,.19,.31,'foot')
    # A group of three divided control-room windows, and louvred service boxes.
    for x in (1.73,3.33,4.91):
        z=4.56
        cube(x,2.83,z,1.53,1.71,.18,'rust')
        cube(x,2.84,z+.112,1.30,1.45,.084,'dark')
        cube(x,2.85,z+.171,1.18,1.32,.039,'glass')
        for k in (-.34,.33):cube(x+k,2.83,z+.206,.050,1.35,.054,'bare')
        for k in (-.28,.26):cube(x,2.85+k,z+.206,1.24,.054,.054,'bare')
        if close:cube(x-.18,3.16,z+.201,.21,.043,.037,'amber')
    cube(3.31,1.96,4.68,4.81,.17,.35,'bare')
    for x,y,z,w,h in [(3.43,.72,4.88,1.69,1.43),(-3.08,3.16,4.73,1.02,1.13)]:
        cube(x,y,z,w,h,.45,'bare')
        cube(x,y-.021,z+.236,w*.87,h*.84,.056,'patina')
        cube(x,y+.065,z+.268,.038,h*.80,.05,'dark')
        cube(x+.15,y-.03,z+.271,.055,.27,.08,'rust')
        for j in range(6 if close else 3):
            cube(x,y+h*.12+j*.070,z+.271,w*.63,.022,.035,'dark')
    for x,z,side in [(-1.29,-5.51,0),(4.06,-5.53,0),(5.85,1.42,1)]:
        if side:
            cube(x,3.85,z,.13,.94,1.43,'bare')
            for j in range(6 if close else 3):cube(x+.09,3.54+j*.115,z,.065,.057,1.22,'dark')
        else:
            cube(x,3.52,z,1.43,.94,.13,'bare')
            for j in range(6 if close else 3):cube(x,3.20+j*.121,z-.091,1.22,.053,.065,'dark')
    # Entry vestibule mirrors the concept without adding an interaction.
    cube(-.81,1.82,2.43,2.26,3.34,.20,'bare')
    cube(-.81,1.82,2.556,1.90,3.06,.16,'door')
    cube(-.81,.42,2.667,1.53,.19,.075,'iron')
    for i in range(6 if close else 3):cube(-.80,.65+i*.090,2.667,.72,.031,.042,'dark')
    cube(-.12,1.57,2.681,.12,.20,.08,'bare')
    cube(-.49,1.56,2.749,.59,.057,.087,'iron')
    for i in range(3):
        w=2.96
        cube(-.81,.065+.055*i,5.65-.37*i,w,.18+.072*i,.47,'foot')
        cube(-.81,.143+.089*i,5.66-.37*i,w+.05,.065,.40,'wood')
    for x in (-2.31,.75):
        cube(x,.165,5.41,.21,.32,1.15,'foot')
        cube(x,1.90,4.91,.27,3.80,.30,'wood')
        bar3((x,2.77,4.91),(x,3.83,3.86),.19,'wood')
    cube(-.79,3.82,4.91,3.36,.23,.32,'wood')
    N=13 if master else 8 if close else 3
    for j in range(N):
        a=-2.62+3.71*j/N;b=a+3.71/N
        surface([(a,4.56,2.01),(b,4.56,2.01),(b,3.93,5.21),(a,3.93,5.21)],.116,'roof' if j%3 else 'rust')
        if close:bar3((a,4.565,2.01),(a,3.938,5.22),.045,'bare')
    cube(-.80,3.51,2.74,.33,.13,.36,'iron')
    cylinder(-.80,3.36,2.78,.12,10 if close else 6,.21,'amber')
    cylinder(-.80,3.47,2.78,.26,11 if close else 7,.12,'rust')
    # Cable feed head and wall ladder add readable large-scale detail.
    for x in (-3.43,-3.18):
        points=[(x,3.62,4.97),(x,6.58,4.98),(x,6.87,4.94),(x,7.19,4.75),(x,8.12,4.74),(x,8.75,4.75),(x,8.82,4.43),(x,8.98,3.80)]
        for a,b in zip(points,points[1:]):bar3(a,b,.104,'iron')
        for y in (3.89,4.01,4.15,4.29):cylinder(x,y,4.97,.129,8 if master else 6,.071,'ivory')
    for x in (-4.92,-4.21):
        bar3((x,.51,4.87),(x,5.41,4.87),.102,'iron')
        for y in (1.14,3.16,5.22):cube(x,y,4.68,.114,.119,.37,'rust')
    for i in range(13 if close else 8):
        n=13 if close else 8;y=.68+i*4.62/(n-1)
        bar3((-4.96,y,4.86),(-4.18,y,4.86),.073,'bare')
    # Decorative radio badge above the control windows, without signage text.
    cz=4.70;cy=4.50;cx=3.33
    def badge_arc(r,s):
        N=12 if master else 7 if close else 4
        for j in range(N):
            a=-.90+1.80*j/N;b=-.90+1.80*(j+1)/N
            def pt(t):return(cx+s*r*cos(t),cy+.62*r*sin(t),cz)
            bar3(pt(a),pt(b),.069,'ivory')
    for r in (.36,.61,.85):
        for sg in (-1,1):badge_arc(r,sg)
    cylinder(cx,cy,cz,.12,9 if close else 6,.07,'ivory','Z')
    for sg in (-1,1):bar3((cx,cy-.12,cz),(cx+sg*.22,cy-.61,cz),.078,'ivory')
    bar3((cx-.13,cy-.44,cz),(cx+.13,cy-.44,cz),.07,'ivory')
    # Four tapered legs + diagonal braces. This is an art silhouette, not the
    # separately placed town transponder tower, which is left untouched.
    mx,mz=-4.34,1.89
    ys=[8.83,9.86,10.92,12.07];half=[.72,.63,.53,.42]
    def mp(i,s,t):return(mx+s*half[i],ys[i],mz+t*half[i])
    cube(mx,8.82,mz,1.62,.37,1.60,'bare')
    for sg in (-1,1):
        for st in (-1,1):
            bar3(mp(0,sg,st),mp(3,sg,st),.115,'rust')
            cube(mx+sg*.70,8.97,mz+st*.70,.26,.11,.27,'iron')
    for i in range(4):
        for sg in (-1,1):
            bar3(mp(i,sg,-1),mp(i,sg,1),.095,'iron')
            bar3(mp(i,-1,sg),mp(i,1,sg),.095,'iron')
    for i in range(3):
        for sg in (-1,1):
            for st in (-1,1) if close else (-1,):
                bar3(mp(i,st,sg),mp(i+1,-st,sg),.083,'rust')
                bar3(mp(i,sg,st),mp(i+1,sg,-st),.083,'bare')
    bar3((mx,11.92,mz),(mx,12.98,mz),.108,'iron')
    for y,w in [(12.52,2.12),(12.82,1.56)]:
        cube(mx,y,mz,w,.054,.062,'bare')
        for sg in (-1,1):cube(mx+sg*(w*.5-.04),y,mz,.12,.076,.086,'rust')
    cylinder(mx,13.06,mz,.106,10 if close else 6,.235,'amber')
    cylinder(mx,13.18,mz,.136,10 if close else 6,.085,'rust')
    # Concave dish, tilted toward the street and sky, with structural rear
    # struts and a single centre feed. Baked PBR imagery is entirely local.
    center=Vector((3.35,7.61,.65));normal=Vector((.74,.56,.38)).normalized()
    u=normal.cross(Vector((0,1,0))).normalized();v=u.cross(normal).normalized()
    R=2.46;turns=48 if master else 28 if close else 16;rings=10 if master else 6 if close else 3
    def dish(r,a,t=0):
        ca,sa=cos(a),sin(a)
        return tuple(center+(u*ca+v*sa)*r+normal*(.79*(r/R)**2+t))
    for back in (False,True):
        t=-.095 if back else 0;k='dishback' if back else 'dish'
        p=[dish(0,0,t)]+[dish(R*j/rings,2*pi*i/turns,t) for j in range(1,rings+1) for i in range(turns)]
        ff=[(0,1+i,1+(i+1)%turns) for i in range(turns)]
        for j in range(rings-1):
            for i in range(turns):
                a=1+j*turns+i;b=1+j*turns+(i+1)%turns
                ff.append((a,b,b+turns,a+turns))
        mesh(p,[tuple(reversed(f)) if back else f for f in ff],k)
    N=32 if master else 20 if close else 11
    for i in range(N):
        a=2*pi*i/N;b=2*pi*(i+1)/N
        bar3(dish(R,a,-.045),dish(R,b,-.045),.096,'bare')
    for i in range(16 if master else 7 if close else 4):
        a=2*pi*i/(16 if master else 7 if close else 4)
        bar3(dish(.32,a,-.15),dish(R*.66,a,-.15),.078,'bare')
        if close:bar3(dish(R*.66,a,-.15),dish(R*.96,a,-.15),.054,'dishback')
    hub=tuple(center+normal*(-.37))
    cube(hub[0],hub[1],hub[2],.68,.38,.66,'iron')
    for j in range(3):
        a=2*pi*j/3+.18
        x=3.34+1.39*cos(a);z=.38+1.30*sin(a)
        cube(x,5.49,z,.42,.17,.44,'rust')
        bar3((x,5.55,z),hub,.19,'iron')
        if close:bar3((x,5.57,z),(3.32,5.91,.39),.12,'bare')
    f=tuple(center+normal*1.37)
    bar3(tuple(center+normal*.028),f,.13,'iron')
    bar3(tuple(center+normal*1.24),tuple(center+normal*1.55),.208,'bare')
    if close:
        for j in range(44 if master else 12):
            x=rng.uniform(1.02,5.60);y=rng.uniform(.92,4.92)
            if 1.92<y<3.68 or (abs(x-cx)<1 and 3.8<y<5.07):continue
            cube(x,y,4.545,rng.uniform(.13,.32),rng.uniform(.19,.46),.042,'patina' if j%3 else 'rust')
        for j in range(26 if master else 8):
            y=.75+j*7.42/(25 if master else 7)
            for x in [-5.68,-2.52]:cylinder(x,y,4.664,.059,8 if master else 5,.06,'iron','Z')
    if master:
        for j in range(62):
            z=-5.47+j*.162
            for x in (-5.85,.84,5.78):
                yy=head_y(x) if x<.90 else 5.49
                cylinder(x,yy+.037,z,.041,10,.061,'bare')
    me=bpy.data.meshes.new('Radio relay | walls, windows, dish and braces')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='UV metre projection');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k]
        nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            if k in ('dish','dishback'):
                c=Vector((x,z,-y))-center
                a,b=c.dot(u),c.dot(v);q=4.92
                uv.data[j].uv=(.5+a/q,.5+b/q)
            else:
                a,b=(x,y) if nz>.65 or k=='roof' else (y,z) if nx>ny else (x,z)
                q=2.58 if k in ('sandstone','foot','wood') else 2.91
                uv.data[j].uv=(a/q,b/q)
        if k in ('dish','dishback'):p.use_smooth=True
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_Radio_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n
    print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'radio-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('radio.glb' if level=='lod0' else 'radio-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='AUTO')
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'radio.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=210,location=(0,0,-.045))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.23,.212,.181,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,target in [
      ((-17,-23,32),17500,(1,.89,.76),21,(0,0,4.4)),
      ((19,-19,19),11400,(.78,.87,1),14,(0,0,4)),
      ((-5,-15,4),1820,(1,.88,.73),7,(-1,-4,1.9)),
      ((4,16,16),12900,(1,.85,.72),12,(0,0,6)),
      ((-.80,-5.5,3.38),52,(1,.81,.55),5,(0,-4,1.7))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,target)
    s.world=bpy.data.worlds.new('Overcast upland');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.42,.46,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.62
    bpy.ops.object.camera_add(location=(12,-35,16.0));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=21.2;aim(cam,(0,-.12,6.22))
    s.render.engine='CYCLES';s.cycles.samples=84;s.cycles.adaptive_threshold=.03;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.resolution_x=1220;s.render.resolution_y=1040;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'radio-render.png');bpy.ops.render.render(write_still=True)
