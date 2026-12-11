"""Pioneer boarding house, based on its individual GPT Image reference.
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
 'clap':('#aa8b6b',.96,0,'clap'),'stone':('#918071',.98,0,'stone'),'stoneDark':('#7f7365',.98,0,'stone'),
 'beam':('#553c2a',.95,0,'wood'),'oak':('#876145',.93,0,'wood'),
 'door':('#604129',.95,0,'wood'),'doorInset':('#684731',.94,0,'wood'),
 'walk':('#9b7655',.94,0,'wood'),'linenWood':('#a5835d',.94,0,'wood'),
 'rust':('#8e4c39',.91,.16,'roof'),'rustDull':('#7d4838',.92,.18,'roof'),
 'rustLight':('#a6583f',.90,.21,'roof'),'lap':('#654334',.91,.18,'roof'),
 'key':('#d5b880',.65,.45,'plain'),'iron':('#44382c',.87,.33,'metal'),
 'glass':('#403d31',.46,.14,'plain'),'sage':('#9a9b6e',.97,0,'canvas'),
 'linen':('#c9b68d',.98,0,'canvas'),'curtainShade':('#6a6549',.98,0,'canvas'),
 'luggage':('#816540',.98,0,'wood')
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
    S=128; rng=random.Random('Pioneer Boarding House '+k);px=array('f')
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
        if kind=='clap':
            f=(b*10)%1; idx=int(b*10)
            grain=.042*sin(31*a+f*32+sin(11*a+idx))+.017*cos(64*a+f*71)
            n+=grain+.055*sin(8.72*idx)-.23*max(0,(.13-f)/.13)+.078*max(0,(f-.79)/.21)
            n-=.065*((a*.84+idx*.618)%1<.015)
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

# Model dimensions in game metres. The gallery stairs are for tenants; the
# latched gate makes it clear why a player cannot enter the closed rooms.
LOW=.16
UP=3.27
POSTS=(-7.01,-3.72,-.43,2.86,5.74)
MODULES=(-5.52,-2.23,1.06,4.35)
def sheet(yz,x0,x1,t,m):
    z0,y0,z1,y1=yz
    surface([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],t,m)
def window(x,y,z,sg,cur,detail):
    cube(x,y,z,.98,1.29,.115,'beam')
    cube(x,y,z+.064*sg,.82,1.06,.043,'glass')
    if detail:
        for sn in [-1,1]:
            p=[(x+sn*.365,y+.48,z+sg*.09),(x+sn*.084,y+.48,z+sg*.092),
               (x+sn*.177,y-.046,z+sg*.10),(x+sn*.103,y-.49,z+sg*.088),(x+sn*.365,y-.49,z+sg*.09)]
            mesh(p,[(0,1,2,3,4)],cur)
            for j in (0,1):
                a=x+sn*(.24+.059*j)
                bar3((a,y+.453,z+sg*.102),(a+sn*.023,y-.016,z+sg*.112),.016,'curtainShade')
                bar3((a+sn*.023,y-.016,z+sg*.112),(a,y-.455,z+sg*.098),.014,'curtainShade')
    else:
        for sn in [-1,1]:cube(x+sn*.267,y,z+sg*.093,.158,.94,.022,cur)
    cube(x,y,z+sg*.124,.040,1.07,.045,'oak')
    cube(x,y+.02,z+sg*.126,.82,.038,.042,'oak')
    cube(x,y-.64,z+sg*.105,1.08,.103,.24,'oak')
def door(x,base,z,sg,key,detail,master):
    cube(x,base+1.12,z,1.22,2.26,.155,'beam')
    cube(x,base+1.09,z+.079*sg,.981,2.09,.078,'door')
    if detail:
        for a,h in [(.472,1.56),(1.727,.74)]:
            cube(x,base+a,z+.123*sg,.777,h*.28,.050,'doorInset')
        for a in (.13,1.14,2.014):cube(x,base+a,z+.156*sg,.97,.09,.064,'oak')
        for u in (-.39,.39):cube(x+u,base+1.09,z+.157*sg,.086,2.09,.060,'oak')
        cube(x+.31,base+1.05,z+.179*sg,.133,.23,.047,'iron')
        cylinder(x+.31,base+1.057,z+.23*sg,.053,10 if master else 6,.08,'key','Z')
        cube(x,base+2.41,z+sg*.124,.334,.15,.076,'beam')
        if master:
            for i in range(key+1):
                cube(x+(i-key*.5)*.052,base+2.413,z+.166*sg,.023,.091,.013,'key')
        else:
            cube(x,base+2.413,z+.167*sg,.21,.084,.017,'key')
def planks(x0,x1,z0,z1,top,n,master):
    cube((x0+x1)/2,top-.082,(z0+z1)/2,x1-x0,.12,z1-z0,'beam')
    st=(x1-x0)/n
    for i in range(n):
        x=x0+(i+.5)*st
        cube(x,top-.027,(z0+z1)/2,st-(.011 if master else .008),.054,z1-z0,['oak','walk','walk','linenWood','walk'][i%5])
def roof_all(mode):
    master=mode=='master';detail=mode!='far'
    left,right=-7.42,7.46
    ridge=-.31
    roof_pairs=[(-5.45,6.20,ridge,8.42),(ridge,8.42,5.55,6.20)]
    for z,y,z2,y2 in roof_pairs:
        sheet((z,y,z2,y2),left,right,.115,'rust')
        for u in [left+.03,right-.03]:
            bar3((u,y-.058,z),(u,y2-.058,z2),.165,'beam')
        if detail:
            N=48 if master else 20
            for i in range(N):
                x=left+(i+.5)*(right-left)/N
                if i%5 in (1,2):
                    sheet((z,y+.018,z2,y2+.018),x-(right-left)/N*.47,x+(right-left)/N*.47,.015,'rustDull' if i%3 else 'rustLight')
                bar3((x+(right-left)/N*.49,y+.012,z+.005),(x+(right-left)/N*.49,y2+.013,z2-.007),.027 if master else .033,'lap')
                if master and i%2==0:
                    for j in (.14,.47,.78):
                        cylinder(x,y+(y2-y)*j+.028,z+(z2-z)*j,.025,5,.036,'iron')
    for d in [-5.45,5.55]:cube(.02,6.105,d,14.93,.154,.19,'beam')
    cube(.02,8.409,ridge,14.91,.093,.25,'lap')
    for u in [-7.06,7.07]:
        outline=[(6.08,-5.13),(6.19,-5.13),(8.30,ridge),(7.49,1.85),(6.08,1.85)]
        mesh([(u,y,z) for y,z in outline]+[(u+(.099 if u<0 else -.099),y,z) for y,z in outline],
             [(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],'clap')
    cube(0,6.78,1.745,14.12,1.38,.235,'clap')
    cube(0,6.447,4.55,14.20,.205,.214,'beam')
    sheet((1.69,3.15,5.21,2.72),-7.19,5.84,.086,'rustDull')
    cube(-.66,2.69,5.21,13.21,.137,.12,'beam')
    if detail:
        N=42 if master else 17
        for i in range(N):
            x=-7.1+i*12.82/(N-1)
            bar3((x,3.149,1.73),(x,2.745,5.20),.026 if master else .035,'lap')
            if master:
                cube(x,2.65,5.15,.045,.201,.11,'iron')
def stair(mode):
    detail=mode!='far';master=mode=='master'
    mid=6.52;zbot=4.98;ztop=1.84
    n=17; dd=(zbot-ztop)/n
    if detail:
        for i in range(n):
            hh=LOW+(UP-LOW)*(i+1)/n
            z=zbot-(i+.5)*dd
            cube(mid,hh-.036,z,1.19,.072,dd+.033,'walk')
            cube(mid,hh-.135,z+dd*.44,1.14,.16,.047,'oak')
    else:
        sheet((zbot,LOW,ztop,UP),5.927,7.113,.17,'walk')
    for x in (5.93,7.11):
        bar3((x,LOW+.02,zbot),(x,UP-.035,ztop),.165,'beam')
        bar3((x,LOW+.97,zbot),(x,UP+.97,ztop),.112,'oak')
        for j in range(10 if master else 6 if detail else 3):
            k=j/((10 if master else 6 if detail else 3)-1)
            y=LOW+k*(UP-LOW)
            cube(x,y+.47 if j not in (0, (9 if master else 5 if detail else 2)) else y+.51,zbot-k*(zbot-ztop),.055 if detail else .092,.94 if j not in (0, (9 if master else 5 if detail else 2)) else 1.02,.065,'beam')
    for u in [5.93,7.11]:
        cube(u,.091,4.99,.235,.221,.23,'stone')
        cube(u,2.41,1.874,.138,4.82,.14,'beam')
    planks(5.80,7.15,1.75,2.025,UP,7 if detail else 2,master)
    for y in [.48,.91]:cube(mid,y,5.045,1.17,.075,.088,'beam')
    bar3((5.97,.45,5.047),(7.07,.976,5.047),.082,'oak')
    cube(6.03,.927,5.107,.186,.072,.034,'iron')
    if detail:
        for i in range(7):cube(5.99+i*.178,.68,5.051,.078,.63,.04,'oak')

def build(mode):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=mode=='master';detail=mode!='far'
    # Separate wooden room bays sit on a genuinely grounded stone plinth.
    cube(0,.245,-1.64,14.14,.53,6.98,'stone')
    cube(0,3.34,-1.64,14.12,5.71,6.96,'clap')
    cube(0,3.226,-1.64,14.20,.162,7.045,'beam')
    cube(0,6.13,-1.64,14.19,.188,7.04,'beam')
    if detail:
        for y in (.096,.326):
            for i in range(18 if master else 9):
                n=18 if master else 9
                x=-7.02+(i+.5)*14.04/n
                cube(x,y,1.86,14.04/n-.025,.20,.14,['stone','stone','stoneDark'][i%3])
            if master:
                for side in [-1,1]:
                    for i in range(13):
                        cube(side*7.08,y,-5.14+(i+.5)*.53,.15,.20,.49,'stoneDark' if i%3==0 else 'stone')
    for u in [-7.03,7.03]:
        for v in [-5.11,1.83]:cube(u,3.31,v,.19,5.68,.184,'beam')
    for i,x in enumerate(MODULES):
        for j,b in enumerate((LOW,UP)):
            door(x-.446,b,1.881,1,i,detail,master)
            window(x+.795,b+1.381,1.887,1,'linen' if (i+j)%3==0 else 'sage',detail)
        window(x,.16+1.42,-5.161,-1,'linen' if i%2 else 'sage',detail)
        if i%2==0 or detail:window(x,UP+1.41,-5.162,-1,'sage' if i%2 else 'linen',detail)
    for sn in (-1,1):
        for b in (LOW,UP):
            for v in (-3.55,-.75):
                if not detail and v< -1:continue
                cube(sn*7.101,b+1.42,v,.112,1.36,1.06,'beam')
                cube(sn*7.17,b+1.42,v,.044,1.12,.854,'glass')
                cube(sn*7.201,b+1.42,v,.064,.043,.88,'oak')
                cube(sn*7.199,b+1.42,v,.061,1.12,.049,'oak')
                cube(sn*7.173,b+.764,v,.190,.11,1.117,'oak')
    planks(-7.16,7.17,1.78,5.22,LOW,69 if master else 20 if detail else 4,master)
    planks(-7.13,5.88,1.78,4.67,UP,65 if master else 20 if detail else 4,master)
    for u in POSTS:
        for z in (4.55,):
            cube(u,.108,z,.317,.265,.323,'stone')
            cube(u,3.326,z,.195,6.40,.202,'beam')
            cube(u,3.56,z,.25,.14,.252,'oak')
            cube(u,4.31,z,.262,.13,.264,'oak')
            bar3((u,2.25,z),(u,3.17,z-.67),.124,'beam')
            bar3((u,5.33,z),(u,6.19,z-.75),.141,'beam')
            if detail and u<5.70:bar3((u,2.29,z),(u+.66,3.05,z),.121,'oak')
    for x0,x1 in zip(POSTS,POSTS[1:]):
        for y in (3.43,4.30):cube((x0+x1)/2,y,4.55,x1-x0,.107,.138,'oak')
        n=20 if master else 10 if detail else 4
        for i in range(n):cube(x0+(i+.6)*(x1-x0)/(n+.2),3.861,4.55,.055 if detail else .079,.831,.065,'beam')
    for y in (3.43,4.30):cube(-7.01,y,3.15,.12,.103,2.85,'oak')
    for i in range(14 if master else 7 if detail else 3):
        cube(-7.01,3.86,1.93+i*(.185 if master else .386 if detail else .88),.067,.82,.061,'beam')
    stair(mode);roof_all(mode)
    # Ship tickets aren't advertised here: the key identifies rooms for rent.
    cube(-6.49,1.79,3.86,.65,.87,.132,'beam')
    cube(-6.49,1.79,3.932,.552,.765,.032,'door')
    for d in [3.76,3.973]:
        cylinder(-6.49,1.975,d,.133,20 if master else 12,.031,'key','Z',.084)
        cube(-6.49,1.727,d,.065,.318,.031,'key')
        for i in (0,1):cube(-6.438,1.585+i*.082,d,.111,.047,.033,'key')
    for u in [-6.73,-6.25]:bar3((u,2.20,3.86),(u,2.58,4.55),.037,'iron')
    if detail:
        for u,v,w,h,d in [(-6.56,2.44,.61,.51,.55),(-5.93,2.38,.44,.34,.44)]:
            cube(u,LOW+h/2,v,w,h,d,'luggage')
            cube(u,LOW+h-.034,v,w+.035,.112,d+.039,'door')
            for a in [-.31,.31]:
                cube(u+w*a,LOW+h*.48,v+d*.511,.064,h-.023,.024,'oak')
                cube(u+w*a,LOW+h+.027,v,.064,.03,d+.013,'oak')
            cube(u,LOW+h*.66,v+d*.535,.125,.070,.049,'iron')
        cube(.05,.632,2.27,1.48,.116,.47,'walk')
        for a in (-.55,.55):
            for b in (2.10,2.45):cube(.05+a,.385,b,.092,.455,.091,'beam')
        cube(.05,.303,2.282,1.32,.098,.112,'oak')
    if master:
        for u in POSTS:
            for y in (.40,1.67,3.23,4.34,5.92):
                for a in (-.051,.051):cylinder(u+a,y,4.661,.019,8,.030,'iron','Z')
        for i in range(46):
            u=-6.97+(i+.51)*13.97/46
            for z in [1.92,5.075]:cylinder(u,.163,z,.015,8,.011,'iron')
    me=bpy.data.meshes.new('Boarding house | four bays, covered galleries and latched stair')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Metre texture projection');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k]
        nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.66 or k in ('rust','rustLight','rustDull','lap') else (y,z) if nx>ny else (x,z)
            q=2.57 if k=='clap' else 2.08 if k in ('door','oak','beam','stone','stoneDark') else 3.13
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_Boardinghouse_'+mode,me)
    bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'rent-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('rent.glb' if level=='lod0' else 'rent-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'rent.glb'))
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
    bpy.ops.object.camera_add(location=(-13,-31,13.8));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=20.60;aim(cam,(0,-.03,3.94))
    s.render.engine='CYCLES';s.cycles.samples=80;s.cycles.adaptive_threshold=.020;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'rent-render.png');bpy.ops.render.render(write_still=True)
