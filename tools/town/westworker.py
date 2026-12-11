"""Mechanics' row house, restored from its bespoke GPT Image visual development.
Blender headless accepts an output folder and --render. Metres, front +Z and no external texture dependencies.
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
 'plaster':('#b4aea0',.97,0,'plaster'),'stone':('#878071',.98,0,'stone'),
 'stone2':('#6e6b61',.94,0,'stone'),'sill':('#b8a68d',.83,0,'stone'),
 'redwood':('#794539',.95,0,'wood'),'redworn':('#8b5748',.97,0,'wood'),
 'chestnut':('#694e3c',.96,0,'wood'),'beam':('#554435',.94,0,'wood'),
 'burnt':('#45372d',.97,0,'wood'),'cedar':('#89705a',.94,0,'wood'),
 'rest':('#4e4b3e',.95,0,'stone'),'pine':('#c4a47e',.96,0,'wood'),
 'roof':('#495e55',.83,.25,'roof'),'roof2':('#587063',.84,.25,'roof'),
 'roof3':('#3e514a',.85,.28,'roof'),'ridge':('#747c67',.66,.44,'metal'),
 'iron':('#5d5950',.80,.52,'metal'),'brick':('#765446',.92,0,'brick'),
 'brass':('#997344',.58,.50,'metal'),'window':('#ad8451',.67,.08,'canvas'),
 'window2':('#c79b59',.71,.03,'canvas'),'light':('#ffd28b',.5,.02,'glow'),
 'linen':('#b7a485',.99,0,'canvas'),'coat':('#626b4e',.96,0,'canvas'),
 'boot':('#48392d',.86,0,'wood'),'leaf':('#637350',.98,0,'plain'),
 'leaf2':('#788354',.98,0,'plain'),'flower':('#c7bd8b',.86,0,'plain')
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
    S=128; rng=random.Random('Mechanics Row House '+k);px=array('f')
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



def closed_window(u,v,y,w,h,side,high=False,div=2):
    """Frame in its own facade coordinate system (side sign encodes outward face)."""
    side_view=abs(side)>1; sign=1 if side>0 else -1
    def box(dx,dy,d,w,h,th,k):
        if side_view:cube(v+sign*d,y+dy,u+dx,th,h,w,k)
        else:cube(u+dx,y+dy,v+sign*d,w,h,th,k)
    box(0,0,.007,w+.20,h+.20,.18,'burnt')
    box(0,0,.095,w-.10,h-.08,.044,'window')
    for i in range(div):
        xx=-w/2+(i+.5)*w/div
        box(xx,0,.122,w/div*.65,h*.86,.018,'window2')
    for i in range(1,div):
        box(-w/2+i*w/div,0,.158,.045,h,.088,'beam')
    box(0,.11*h,.170,w,.061,.087,'beam')
    for x in [-w/2,w/2]:box(x,0,.15,.106,h+.16,.129,'chestnut')
    for a in [-1,1]:box(0,a*h/2,.159,w+.19,.104,.136,'beam' if a>0 else 'cedar')
    box(0,-h/2-.10,.224,w+.37,.153,.27,'sill')
    if high:
        for j in range(div*3):
            xx=-w*.44+j*w*.88/max(1,div*3-1)
            box(xx,0,.140,.012,h*.82,.004,'linen')

def shoe(x,z,h,detail):
    # Shaped toe, heel, sole and soft cuff instead of miniature rectangular props.
    ring=[(-.067,-.10),(.063,-.10),(.089,-.056),(.087,.09),(.055,.153),(-.042,.155),(-.082,.106),(-.092,-.047)]
    for yy,a,b,m in [(h,1,1,'burnt'),(h+.045,.94,.96,'boot')]:
        p=[(x+u*a,yy+v,z+d*b) for v in [0,.042] for u,d in ring]
        f=[tuple(range(8)),tuple(range(15,7,-1))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
        mesh(p,f,m)
    cylinder(x,h+.153,z-.052,.079,9 if detail else 6,.20,'boot')
    cylinder(x,h+.262,z-.052,.080,9 if detail else 6,.028,'burnt')
    if detail:
        for j in range(3):bar3((x-.04,h+.091+j*.025,z+.061-j*.015),(x+.04,h+.091+j*.025,z+.059-j*.015),.012,'linen')

def build(level):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    master=level=='master';detail=level!='lod1'; rng=random.Random(97233)
    # Main right-hand dwelling and low west wing. The aged gray apron and footings are separate.
    def facade(l,r,b,f):
        cube((l+r)/2,.39,(b+f)/2,r-l,.81,f-b,'stone')
        cube((l+r)/2,1.96,(b+f)/2,r-l,2.40,f-b,'plaster')
    facade(-5.78,5.78,-4.25,3.14)
    facade(-.10,5.78,3.14,4.12)
    # Upper walls follow the roof break rather than stacking a rectangular box above it.
    lower=3.13; eave_left=3.37; eave_right=5.73; seam=-.64
    xL,xR=-5.79,5.79
    def front_y(x):return eave_right if x>=seam else eave_left+(x-xL)/(seam-xL)*(eave_right-eave_left)
    def roof_h(x,z):
        peak=7.50-(2.76*max(0,seam-x)/(seam-xL))
        return (front_y(x)+(peak-front_y(x))*max(0,1-abs(z+.39)/(5.06 if z>=-.39 else 4.31)))
    for z in [3.13,-4.255]:
        zz=z+(.23 if z<0 else -.23)
        # Ensure wood extends to the underside of the two roof sections.
        edge=z
        area=[(xL,lower),(xR,lower),(xR,roof_h(xR,edge)),(seam,roof_h(seam,edge)),(xL,roof_h(xL,edge))]
        plate(area,min(z,zz),max(z,zz),'redwood')
    plate([(seam,lower),(xR,lower),(xR,roof_h(xR,4.12)-.09),(seam,roof_h(seam,4.12)-.09)],3.10,4.12,'redwood')
    for u in [xL,xR]:
        # Offset the side siding outside the front/back upper panels to
        # avoid coplanar shadow artifacts in the corner.
        p=[(x,y,z) for x in (u+math.copysign(.031,u),u-math.copysign(.23,u)) for y,z in (
            (lower,-4.25),(roof_h(u,-4.25),-4.25),(roof_h(u,-.39),-.39),
            (roof_h(u,4.12 if u>0 else 3.13),4.12 if u>0 else 3.13),(lower,4.12 if u>0 else 3.13))]
        mesh(p,[(0,1,2,3,4),(9,8,7,6,5),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0)],'redwood')
    # Solid porch structure: narrow posts, no new interior or extra volume in the street.
    cube(-2.93,.037,3.91,5.65,.141,1.91,'rest')
    cube(-3.21,.032,4.84,2.21,.106,.46,'sill')
    cube(-5.65,1.67,4.44,.30,2.86,.30,'beam')
    cube(-.24,1.67,4.44,.29,2.86,.30,'beam')
    for u in [-5.65,-.24]:
        cube(u,.255,4.44,.48,.49,.51,'stone2')
        bar3((u,2.29,4.44),(u+(1 if u<-.5 else -1)*.47,2.87,4.44),.127,'cedar')
    cube(-2.94,2.98,4.522,5.95,.191,.23,'beam')
    cube(-2.96,.49,3.095,5.64,.18,.20,'stone2')
    cube(-.02,2.375,3.64,.235,1.52,1.05,'cedar')
    for u in [-5.74,5.74]:
        cube(u,1.86,-4.197,.30,3.04,.23,'beam')
        cube(u,4.18 if u>0 else 3.36,4.061 if u>0 else 3.12,.237,3.4 if u>0 else .44,.246,'chestnut')
    for z in [-4.25,4.142]:
        u0=xL if z<0 else -.19
        cube((u0+xR)/2,3.12,z,xR-u0,.22,.20,'cedar')
    # Tie the separate facade panels into beveled, heavy wood corner posts.
    for z in [-4.22,4.12]:
        h=roof_h(5.78,z)-.14
        cube(5.779,(h+3.11)/2,z,.37,h-3.11,.34,'chestnut')
        cube(5.931,(h+3.14)/2,z,.10,h-3.14,.26,'cedar')
    cube(5.797,3.14,-.067,.245,.198,8.43,'cedar')
    if master:
        for i in range(3):
            y=.15+i*.248
            for k in range(24):
                z=-4.135+(k+.45)*8.18/24+(.087 if i%2==1 else 0)
                if z>4.04:continue
                length=.31+rng.uniform(-.022,.029)
                cube(5.802,y+rng.uniform(-.023,.023),z,.122,.226,length,'stone' if k%3 else 'stone2')
            for k in range(16):
                u=-.044+(k+.5)*5.78/16
                cube(u,y+rng.uniform(-.021,.021),4.139,.335,.226,.142,'stone2' if k%4==2 else 'stone')
        for u in [-2.6,2.62,4.55]:
            for z in [-3.44,-1.49,.46,2.42,3.91]:
                cylinder(u,roof_h(u,z)+.062,z,.034,8,.029,'iron')
    if detail:
        for zz,x0,x1 in [(4.139,-.08,5.79),(-4.275,-5.76,5.79)]:
            n=13 if master else 8
            for j in range(n):
                yy=3.29+j*(2.30/n)
                xa=x0 if x0>seam else max(x0,xL+(seam-xL)*(yy-eave_left)/(eave_right-eave_left))
                if xa<x1-.40:
                    cube((xa+x1)/2,yy,zz,x1-xa,.036,.042,'redworn')
        for j in range(12 if master else 7):
            yy=3.27+j*(2.48/(12 if master else 7))
            xa=max(xL,xL+(seam-xL)*(yy-eave_left)/(eave_right-eave_left))
            if xa<seam-.18:cube((xa+seam)/2,yy,3.162,seam-xa,.041,.043,'redworn')
        for x in [-5.82,5.82]:
            for j in range(10 if master else 5):
                y=.23+(j%2)*.34; z=-3.95+j*7.74/(9 if master else 4)
                if x<0 and z>3.10:continue
                cube(x,y,z,.14,.26,.61,'stone2' if j%3==1 else 'stone')
    # Roof: the left wall and asymmetric descending green wing meet the main two-storey ridge.
    for left,right in [(-6.19,seam),(seam,6.23)]:
      for lo,hi in [(-4.72,-.39),(-.39,4.65)]:
        a,b,c,d=(left,roof_h(left,lo),lo),(right,roof_h(right,lo),lo),(right,roof_h(right,hi),hi),(left,roof_h(left,hi),hi)
        surface([a,b,c,d],.14,'roof3')
        n=18 if master else 9 if detail else 4
        for i in range(n):
            x=left+(i+.02)*(right-left)/n;xx=left+(i+1)*(right-left)/n
            p=[(u,roof_h(u,z)+.035,z) for u,z in [(x,lo),(xx,lo),(xx,hi),(x,hi)]]
            surface(p,.043,['roof','roof2','roof','roof3'][i%4])
            if detail:bar3((x,roof_h(x,lo)+.075,lo),(x,roof_h(x,hi)+.075,hi),.048,'ridge')
        for z in [lo,hi]:
            if abs(z+.39)>.15:bar3((left,roof_h(left,z)-.091,z),(right,roof_h(right,z)-.091,z),.208,'beam')
    for x in [-6.17,6.21]:
        for z in [-4.72,4.65]:bar3((x,roof_h(x,z)-.074,z),(x,roof_h(x,-.39)-.066,-.39),.168,'chestnut')
    for a,b in [(-6.24,seam),(seam,6.26)]:
        bar3((a,roof_h(a,-.39)+.059,-.39),(b,roof_h(b,-.39)+.059,-.39),.16,'ridge')
    for i in range(9 if master else 5 if detail else 0):
        x=-5.67+i*11.38/(8 if master else 4)
        bar3((x,roof_h(x,4.57)-.19,4.60),(x,roof_h(x,4.19)-.19,4.16),.113,'cedar')
    pR=lambda z:3.21-.24*(z-3.02)
    for i in range(16 if master else 8 if detail else 4):
        n=16 if master else 8 if detail else 4
        a=-5.91+i*5.94/n; b=a+5.94/n
        surface([(a,pR(3.02),3.02),(b,pR(3.02),3.02),(b,pR(4.77),4.77),(a,pR(4.77),4.77)],.084,'roof2' if i%3==0 else 'roof')
        if detail:bar3((a,pR(3.02)+.045,3.02),(a,pR(4.77)+.043,4.77),.039,'ridge')
    cube(2.39,7.52,-1.16,1.03,2.12,.91,'brick')
    cube(2.39,8.58,-1.16,1.17,.15,1.07,'stone2')
    cube(2.39,8.93,-1.16,.95,.108,.83,'iron')
    for u in [2.10,2.68]:
        for z in [-1.43,-.88]:cube(u,8.76,z,.072,.33,.071,'iron')
    if detail:
        for i in range(8 if master else 4):
            yy=7.03+i*1.40/(7 if master else 3)
            cube(2.39+(.11 if i%2 else -.12),yy,-.691,.61,.14,.035,'brick')
    for u in [-5.77,5.8]:
        v=4.20 if u>0 else 3.73
        bar3((u,.22,v),(u,front_y(u)-.16,v),.100,'iron')
        bar3((u,front_y(u)-.16,v),(u,roof_h(u,4.64)-.18,4.63),.100,'iron')
        if detail:
            for y in [.76,2.20,2.85,4.33] if u>0 else [.77,1.80,2.73]:
                cube(u,y,v,.142,.075,.129,'brass')
    # Warm curtains and modest sash windows instead of any sign or shop silhouette.
    closed_window(2.69,4.12,1.85,3.19,1.49,1,master,3)
    closed_window(1.18,4.12,4.63,1.17,1.22,1,master,2)
    closed_window(3.82,4.12,4.63,1.22,1.22,1,master,2)
    closed_window(-.89,5.78,1.84,1.18,1.08,2,master,2)
    for u in [1.28,4.01]:
        cube(u,4.52,-4.29,1.13,1.29,.117,'chestnut')
        for y in [4.09,4.93]:cube(u,y,-4.36,1.15,.092,.077,'iron')
        if detail:
            for j in range(5):cube(u-.46+.225*j,4.52,-4.37,.032,1.27,.035,'cedar')
    cube(1.83,1.36,-4.27,1.61,2.63,.21,'beam')
    cube(1.83,1.34,-4.399,1.35,2.42,.09,'cedar')
    cube(2.23,1.22,-4.459,.095,.14,.075,'iron')
    # Door and curtain stay inside the alcove. The closed door remains solid.
    cube(-3.16,1.42,3.17,1.93,2.63,.24,'burnt')
    cube(-3.16,1.43,3.35,1.67,2.45,.13,'chestnut')
    cube(-3.16,.17,3.45,1.81,.16,.29,'sill')
    for j in range(8 if detail else 4):
        n=8 if detail else 4; x=-3.96+(j+.5)*1.59/n
        cube(x,1.43,3.431,1.47/n,2.38,.060,'cedar' if j%3==2 else 'chestnut')
    for y in [.81,1.86]:cube(-3.16,y,3.47,1.56,.09,.064,'beam')
    cube(-2.56,1.24,3.526,.083,.126,.067,'iron')
    def cloth(u,v):
        width=.69*(1-v)+.215*v-.137*sin(pi*v)
        x=-4.01+.065*sin(7*v)+u*width
        y=2.76-2.48*v-.065*sin(pi*u)*v
        z=3.48+.070*sin(pi*8*u)*(1-.52*sin(pi*v))+.085*v
        return (x,y,z)
    nx=18 if master else 10 if detail else 5; ny=12 if master else 7 if detail else 4
    pp=[cloth(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]
    mesh(pp,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],'linen')
    bar3((-4.02,1.23,3.59),(-3.71,1.25,3.62),.032,'beam')
    cube(-2.02,2.51,3.202,.18,.36,.096,'iron')
    bar3((-2.02,2.61,3.23),(-2.02,2.58,3.52),.037,'brass')
    cube(-2.02,2.50,3.54,.191,.08,.171,'iron')
    cube(-2.02,2.22,3.54,.181,.07,.156,'iron')
    cube(-2.02,2.356,3.54,.137,.24,.122,'light')
    for u in [-.080,.080]:
        for v in [-.072,.072]:bar3((-2.02+u,2.24,3.54+v),(-2.02+u,2.48,3.54+v),.026,'brass')
    # Everyday signs of life: actual coat geometry, boots and a bench, and cut logs stacked away from the entry.
    cube(-1.15,2.44,3.228,1.34,.116,.101,'cedar')
    for u in [-1.62,-1.31,-1.00,-.69]:cylinder(u,2.455,3.328,.031,8 if detail else 5,.111,'chestnut','Z')
    profile=[(-1.19,2.43),(-1.49,2.28),(-1.61,1.91),(-1.66,1.57),(-1.53,1.47),(-1.42,1.52),(-1.36,1.35),
             (-1.02,1.30),(-.76,1.37),(-.74,1.62),(-.59,1.48),(-.45,1.56),(-.56,1.93),(-.71,2.27),(-1.06,2.44)]
    plate(profile,3.30,3.423,'coat')
    bar3((-1.13,2.40,3.43),(-1.04,1.32,3.433),.036,'chestnut')
    for y in [1.61,1.86,2.13]:cylinder(-1.07,y,3.455,.026,7 if detail else 5,.018,'brass','Z')
    cube(-1.10,.673,3.90,1.69,.13,.59,'cedar')
    for u in [-1.76,-.44]:
      for v in [3.69,4.11]:cube(u,.340,v,.102,.68,.10,'chestnut')
    cube(-1.10,.27,3.90,1.50,.081,.145,'beam')
    shoe(-1.21,4.00,.108,detail);shoe(-.95,4.071,.108,detail)
    for row in range(5 if detail else 3):
        for i in range((5 if detail else 3)-row):
            rr=.15 if detail else .205
            x=-5.61+rr+.04+rr*1.99*(i+row*.48)
            y=.104+rr+row*rr*1.65
            z=4.02+rng.uniform(-.09,.09);ln=rng.uniform(.52,.82);n=10 if master else 7 if detail else 6
            cylinder(x,y,z,rr,n,ln,'beam','Z')
            cylinder(x,y,z+ln/2+.002,rr*.78,n,.026,'pine','Z')
            if master:cylinder(x,y,z+ln/2+.015,rr*.28,n,.012,'cedar','Z')
    cube(3.29,.28,4.49,2.51,.56,.63,'chestnut')
    cube(3.29,.55,4.49,2.61,.13,.71,'cedar')
    cube(3.29,.63,4.49,2.40,.039,.55,'burnt')
    for j in range(28 if master else 15 if detail else 6):
        x=2.17+j*2.22/(27 if master else 14 if detail else 5)+rng.uniform(-.03,.03)
        z=4.48+rng.uniform(-.20,.19); y=.65+rng.uniform(.06,.31);xx=x+rng.uniform(-.092,.092)
        bar3((x,.64,z),(xx,y,z+.03),.021,'leaf')
        for k in range(3 if detail else 2):
            dx=(-1 if k%2 else 1)*rng.uniform(.06,.11)
            a=(x,y-.03*k,z);b=(x+dx,y-.03*k-.08,z+.06);c=(x+.022,y-.065*k,z+.106)
            mesh([a,b,c],[(0,1,2)],'leaf2' if k%2 else 'leaf')
        if j%3==1:cylinder(xx,y+.01,z+.04,.041,6,.022,'flower')

    me=bpy.data.meshes.new("Mechanics' Home | descending roof, shared porch and stone foundation")
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='World-oriented texels'); ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k];nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            if k in ('redwood','redworn'):a,b=(z,y) if ny>=nx else (z,x)
            else:a,b=(x,y) if nz>.65 or k.startswith('roof') else (y,z) if nx>ny else (x,z)
            q=.95 if k.startswith('stone') else 1.82 if k in ('redwood','redworn') else 2.55
            uv.data[j].uv=(a/q,b/q)
        if k in ('linen','coat','boot') and p.area<.12:p.use_smooth=True
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_MechanicsRowHouse_'+level,me);bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','lod1'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'westworker-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('westworker.glb' if level=='lod0' else 'westworker-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'westworker.glb'))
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
    bpy.ops.object.camera_add(location=(13,-29,9.7));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=17.10;aim(cam,(.00,-.35,4.16))
    s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.adaptive_threshold=.032;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=980;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'westworker-render.png');bpy.ops.render.render(write_still=True)
