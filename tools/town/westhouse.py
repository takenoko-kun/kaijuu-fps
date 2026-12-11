"""West Lane Cottage, made from an individual GPT Image reference.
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
 'blue':('#7b9098',.96,0,'wood'),'blue2':('#859ba0',.95,0,'wood'),
 'blueShade':('#526b76',.94,0,'wood'),'cream':('#d0bda0',.94,0,'wood'),
 'cream2':('#b8a88d',.94,0,'wood'),'oak':('#755b47',.93,0,'wood'),
 'oak2':('#92775e',.95,0,'wood'),'stone':('#8e8778',.99,0,'stone'),
 'step':('#a69681',.96,0,'stone'),'slate':('#736b61',.92,0,'stone'),
 'clay':('#8e5138',.92,0,'clay'),'clay2':('#a25e43',.93,0,'clay'),
 'clay3':('#78432f',.89,0,'clay'),'tileShadow':('#714739',.95,0,'clay'),
 'copper':('#6e7d73',.75,.42,'metal'),'verdigris':('#5a877e',.83,.33,'metal'),
 'iron':('#58504a',.90,.43,'metal'),'brass':('#a88145',.62,.53,'metal'),
 'light':('#ffd28a',.36,0,'glow'),'window':('#5d625c',.43,.06,'plain'),
 'lining':('#bb9476',.91,0,'canvas'),'linen':('#c2ad93',.96,0,'canvas'),
 'soil':('#484333',.92,0,'plain'),'leaf':('#677d50',.98,0,'plain'),
 'leaf2':('#7c905d',.97,0,'plain'),'flower':('#d8cbb3',.82,0,'plain')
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
    S=128; rng=random.Random('West Lane Cottage '+k);px=array('f')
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



def window_plane(left,right,low,high,div,detail,curtain=False):
    # Facades run left to right; the plane's outward normal is 90° to the segment.
    x,z=left; xx,zz=right; w=math.hypot(xx-x,zz-z);dx=(xx-x)/w;dz=(zz-z)/w
    nx,nz=-dz,dx
    def box(u,y,a,b,h,dep,k):
        c=Vector((x+dx*u,y,z+dz*u));t=Vector((dx,0,dz));n=Vector((nx,0,nz))
        pts=[tuple(c+t*(w*b/2)+n*(a+d*dep/2)+Vector((0,v*h/2,0))) for w,v,d in
             [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        mesh(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)],k)
    mid=(low+high)/2; H=high-low
    box(w/2,mid,.016,w,H,.050,'window')
    box(w/2,low-.09,.079,w+.10,.112,.234,'cream')
    box(w/2,high+.028,.047,w+.026,.081,.170,'cream')
    for k in [0,w]:box(k,mid,.053,.107,H+.10,.133,'cream')
    for k in range(1,div):box(w*k/div,mid,.081,.038,H,.080,'cream')
    box(w/2,mid+.02,.092,w,.052,.083,'cream2')
    if curtain:
        for s in [-1,1]:
            p=[]; nu=8 if detail else 4;nv=7 if detail else 3
            for j in range(nv+1):
                t=j/nv
                for i in range(nu+1):
                    u=i/nu
                    x2=w*(.015+.39*u*(1-.56*t)+.041*math.sin(t*pi))
                    if s==1:x2=w-x2
                    ys=high-.07-t*(H-.16)
                    dd=.066+.018*math.sin(u*4*pi)+.011*t
                    p.append((x+dx*x2+nx*dd,ys,z+dz*x2+nz*dd))
            mesh(p,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],'lining')
    elif detail:
        for i in range(div):
            box(w*(i+.5)/div,mid-.12,.047,w/div*.62,H*.68,.014,'linen')

def tapered_vessel(x,y,z,r,h,material_key,n):
    profile=[(0,.59),(.09,.78),(.35,1),(.66,.94),(.87,.73),(.96,.72),(1,.82),(1.015,.71),(.91,.60)]
    pts=[(x+r*a*cos(2*pi*i/n),y+b*h,z+r*a*sin(2*pi*i/n)) for b,a in profile for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range((len(profile)-1)*n,len(profile)*n))]
    faces.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n))
    mesh(pts,faces,material_key)

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=level=='master';detail=level!='lod1';rng=random.Random(431013)
    def body(a,b,c,d):
        u=(a+b)/2;v=(c+d)/2
        cube(u,.274,v,b-a,.573,d-c,'stone')
        cube(u,2.237,v,b-a,3.38,d-c,'blue')
    body(-5.84,5.84,-4.90,3.06)
    body(-5.84,.32,3.06,4.81)
    # The soffit and corner cover boards hide the structural cladding joins.
    for x in [-5.862,5.862]:
        for z in [-4.84,3.06 if x>0 else 4.77]:
            cube(x,2.24,z,.235,3.43,.235,'cream2')
        cube(x,.62,-.06,.165,.14,9.72,'cream2')
    cube(-2.75,.61,4.84,6.18,.145,.167,'cream2')
    cube(3.09,.168,4.02,5.45,.344,2.55,'stone')
    cube(3.02,.336,4.04,5.48,.097,2.65,'step')
    outline=[(.78,5.19),(4.92,5.19),(5.12,5.39),(5.12,5.60),(.53,5.60),(.53,5.41)]
    # Stone tread with clipped corners, separate from the raised stoop.
    surface([(x,.182,z) for x,z in outline],.19,'step')
    for u in [.55,5.58]:
        cube(u,.552,4.88,.52,.47,.54,'step')
        cube(u,2.14,4.88,.33,2.95,.365,'cream')
        cube(u,3.57,4.88,.46,.19,.48,'cream2')
        cube(u,3.75,4.88,.55,.14,.54,'cream')
    cube(2.98,3.76,4.91,6.21,.249,.33,'cream2')
    cube(2.91,3.487,3.99,5.46,.12,2.45,'oak')
    cube(.34,1.96,4.13,.137,3.33,1.40,'cream2')
    # One low four-sided roof with rounded terracotta tile crests, never a centered gable.
    rA=(-2.10,6.55,-.26);rB=(2.10,6.55,-.26)
    p0=(-6.34,3.971,-5.23);p1=(6.34,3.971,-5.23)
    p2=(6.34,3.971,5.37);p3=(-6.34,3.971,5.37)
    def mix(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
    for (a,b,c,d) in [(p3,p2,rA,rB),(p2,p1,rB,rB),(p1,p0,rB,rA),(p0,p3,rA,rA)]:
        top=[a,b,d] if c==d else [a,b,d,c]
        surface(top,.127,'tileShadow')
        def pt(u,t,h=0):
            p=mix(mix(a,c,t),mix(b,d,t),u)
            return (p[0],p[1]+h,p[2])
        bands=18 if master else 9 if detail else 6
        for row in range(bands):
            t=.985*row/bands;T=min(.992,.985*(row+1.10)/bands)
            left,right=pt(0,t),pt(1,t)
            n=max(2,math.ceil(math.dist(left,right)/(.35 if master else .65 if detail else .90)))
            for i in range(n):
                lo=i/n;hi=(i+.975)/n
                us=[lo,(lo+hi)/2,hi] if detail else [lo,hi]
                elev=[.038,.123,.036] if detail else [.054,.054]
                ps=[pt(u,v,e+(.009 if v==t else .0)) for v in (t,T) for u,e in zip(us,elev)]
                N=len(us); f=[(j,j+1,j+1+N,j+N) for j in range(N-1)]
                mesh(ps,f,['clay','clay','clay2','clay3'][rng.randrange(4)])
                if detail:
                    f0=[*ps[:N],*( (x,y-.052,z) for x,y,z in ps[:N])]
                    mesh(f0,[(j,j+N,j+1+N,j+1) for j in range(N-1)],'tileShadow' if i%4==0 else 'clay')
        bar3((a[0],a[1]-.120,a[2]),(b[0],b[1]-.120,b[2]),.226,'cream2')
        bar3((a[0],a[1]-.031,a[2]),(b[0],b[1]-.031,b[2]),.097,'copper')
    for a,b in [(p0,rA),(p1,rB),(p2,rB),(p3,rA),(rA,rB)]:
        n=14 if master else 8 if detail else 2
        for i in range(n):
            q=mix(a,b,i/n);r=mix(a,b,(i+.967)/n)
            bar3((q[0],q[1]+.121,q[2]),(r[0],r[1]+.121,r[2]),.172,'clay2' if i%3==0 else 'clay3')
    for j in range(15 if detail else 0):
        u=-5.87+j*11.77/14
        for z in [-5.07,5.17]:cube(u,3.745,z,.117,.181,.377,'cream2')
    cube(3.54,5.99,-1.88,.72,1.84,.76,'copper')
    for y in [6.86,7.18]:cube(3.54,y,-1.88,.95,.111,.97,'iron')
    for x in [3.28,3.80]:
        for z in [-2.16,-1.59]:cube(x,7.04,z,.076,.285,.078,'copper')
    for x in [-5.94,5.94]:
        for z in [-4.89,4.83]:
            bar3((x,.15,z),(x,3.69,z),.109,'verdigris')
            bar3((x,3.69,z),(x,3.94,z+math.copysign(.36,z)),.111,'copper')
            if detail:
                for y in [.65,1.81,2.87]:cube(x,y,z,.15,.072,.156,'brass')
    # Three faces of the bay window sit on a single matching chamfered stone base.
    bay=[(-5.06,4.79),(-4.59,5.48),(-1.88,5.48),(-1.35,4.79)]
    top=bay+[(-5.06,4.72)]
    for yy,t,k in [(.54,.538,'stone'),(.98,.442,'blueShade'),(1.126,.147,'cream2')]:
        surface([(x,yy,z) for x,z in top],t,k)
    for i in range(3):
        (x,z),(xx,zz)=bay[i],bay[i+1]
        window_plane((x,z),(xx,zz),1.13,2.97,3 if i==1 else 1,detail,True)
        bar3((x,1.02,z),(xx,1.02,zz),.125,'cream')
        bar3((x,3.05,z),(xx,3.05,zz),.124,'cream2')
    canopy=[(-5.17,4.72),(-4.66,5.65),(-1.79,5.65),(-1.25,4.72)]
    for i in range(3):
        (a,b),(c,d)=canopy[i],canopy[i+1]
        n=(9 if detail else 5) if i==1 else (3 if detail else 2)
        def cap(t,s):
            x=a+(c-a)*t; z=b+(d-b)*t
            return (x*(1-.07*s)-3.20*.07*s,3.103+.522*s,4.717+(z-4.717)*(1-.86*s)-.015*s)
        for k in range(n):
            l=k/n;r=(k+1)/n
            surface([cap(l,0),cap(r,0),cap(r,1),cap(l,1)],.071,'copper' if k%3 else 'verdigris')
            if detail:bar3(cap(l,0),cap(l,1),.044,'copper')
    # Quiet closed house door and side/rear shutters. No signage or merchant props.
    door=2.38
    cube(door,1.70,3.098,1.88,2.70,.21,'oak')
    cube(door,1.70,3.216,1.62,2.49,.119,'cream2')
    for u in [door-.55,door+.53]:
      for y,h in [(1.04,.80),(1.99,1.06)]:
        cube(u,y,3.298,.35,h,.049,'oak2')
        cube(u,y,3.325,.278,h-.091,.023,'cream2')
    for u in [door-.93,door+.93]:cube(u,1.75,3.22,.17,2.78,.185,'cream')
    cube(door,3.102,3.221,2.01,.194,.223,'cream')
    cube(door+.62,1.46,3.35,.083,.14,.063,'iron')
    cylinder(door+.63,1.469,3.42,.057,10 if detail else 6,.091,'brass','Z')
    for z in [-3.07,.37]:
        window_plane((5.852,z+.57),(5.852,z-.57),1.26,2.99,2,detail)
    for x in [-2.75,2.27]:
        window_plane((x+.65,-4.899),(x-.65,-4.899),1.37,2.98,2,detail)
        for d in [-.91,.91]:
            cube(x+d,2.19,-4.976,.41,1.64,.107,'cream2')
            for j in range(6 if detail else 2):
                n=6 if detail else 2
                cube(x+d,1.51+j*(1.32/(n-1)),-5.048,.37,.042,.044,'oak2')
    if detail:
        for z,xa,xb in [(4.845,-5.75,-5.17),(4.845,-1.25,.28),(3.099,.45,5.80),(-4.908,-5.75,5.75)]:
            for j in range(15 if master else 6):
                n=15 if master else 6
                y=.65+(j+.5)*3.21/n
                # Keep raised ribs behind openings; at the rear project only with the same blue board treatment.
                if z<0 or (z<3.2 and 1.21<y<3.14):continue
                cube((xa+xb)/2,y,z,xb-xa,.043,.039,'blue2')
        for i in range(9 if master else 4):
            z=-4.58+i*9.13/(8 if master else 3)
            cube(5.867,.284,z,.107,.33,.52,'stone' if i%2 else 'step')
    # Bench and linen cushion stay beside the clear lane. A little light marks the door.
    cube(4.37,.83,3.96,1.69,.134,.63,'oak2')
    for u in [3.64,5.10]:
        cube(u,.586,3.97,.121,.441,.64,'oak')
        bar3((u,.48,3.68),(u,1.49,3.66),.105,'oak')
        cube(u,1.092,3.94,.127,.12,.66,'oak')
    cube(4.37,1.42,3.67,1.67,.103,.122,'oak2')
    for i in range(9 if master else 5 if detail else 3):
        n=9 if master else 5 if detail else 3
        cube(3.72+i*1.30/(n-1),1.15,3.676,.076,.52,.083,'oak')
    cube(4.52,.946,3.92,.99,.109,.51,'linen')
    bar3((1.03,2.61,3.12),(1.02,2.77,3.46),.055,'brass')
    bar3((1.02,2.77,3.46),(1.01,2.50,3.59),.056,'brass')
    cylinder(1.01,2.46,3.59,.151,12 if detail else 7,.069,'brass')
    cylinder(1.01,2.40,3.59,.091,12 if detail else 7,.089,'light')
    rain_x,rain_z=5.34,-4.99
    tapered_vessel(rain_x,.019,rain_z,.397,.983,'oak2',16 if master else 10 if detail else 8)
    for y,r in [(.22,.367),(.61,.397),(.96,.338)]:cylinder(rain_x,y,rain_z,r,12 if detail else 7,.054,'iron',inside=r-.054)
    cylinder(rain_x,.92,rain_z,.293,12 if detail else 7,.018,'slate')
    # Small earthenware urn with cut white flowers tight to the bay, off the stoop.
    px,pz=-.79,5.00
    tapered_vessel(px,.019,pz,.392,.75,'clay3',15 if master else 10 if detail else 6)
    cylinder(px,.724,pz,.226,10 if detail else 7,.017,'soil')
    for i in range(27 if master else 13 if detail else 5):
        ang=i*2.399; r=rng.uniform(.11,.38); x=px+r*cos(ang);z=pz+r*sin(ang);h=.927+rng.uniform(.05,.33)
        bar3((px+.43*r*cos(ang),.735,pz+.43*r*sin(ang)),(x,h,z),.022,'leaf')
        for k in range(3 if detail else 1):
            yy=h-.09*k
            mesh([(x,yy,z),(x+.11*cos(ang+k),yy-.061,z+.11*sin(ang+k)),(x-.05*sin(ang+k),yy+.036,z+.05*cos(ang+k))],
                 [(0,1,2)],'leaf' if k%2 else 'leaf2')
        if i%3!=2:
            for k in range(4 if detail else 2):
                t=k*pi/2+ang
                mesh([(x,h,z),(x+.071*cos(t-.36),h+.015,z+.071*sin(t-.36)),(x+.071*cos(t+.36),h+.015,z+.071*sin(t+.36))],[(0,1,2)],'flower')
    if master:
        for j in range(2):
            for side in [-1,1]:
                for i in range(19):
                    z=-4.67+i*9.01/18
                    cube(side*5.86,.145+.23*j+rng.uniform(-.015,.015),z,.119,.218,rng.uniform(.38,.48),'stone' if i%3 else 'step')
        for i in range(7):
            v=.68+i*.42
            for yy in [.29,.58,1.06]:
                cylinder(v,yy,5.516,.015,6,.019,'iron','Z')
    me=bpy.data.meshes.new('West Lane Cottage | terracotta hip and faceted bay')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Metre projection, painted boards');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k];nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            if k.startswith('blue'):a,b=z,(y if ny>=nx else x)
            else:a,b=(x,y) if nz>.65 or k.startswith('clay') else (y,z) if nx>ny else (x,z)
            q=1.36 if k in ('stone','step') else 2.18
            uv.data[j].uv=(a/q,b/q)
        if k in ('lining','clay','clay2','clay3') and p.area<.20:p.use_smooth=True
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_WestLaneCottage_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'westhouse-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('westhouse.glb' if level=='lod0' else 'westhouse-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'westhouse.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=350,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((2,-13,5.3),530,(1,.94,.81),8,(3,-5,1.5)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(13,-29,8.9));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=17.6;aim(cam,(.00,-.45,3.66))
    s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.adaptive_threshold=.032;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=980;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'westhouse-render.png');bpy.ops.render.render(write_still=True)
