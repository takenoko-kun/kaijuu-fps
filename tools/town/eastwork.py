"""East Toolkeeper Shed, based on its individual GPT Image reference.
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
 'mortar':('#a39783',.98,0,'stone'),'sandstone':('#beaa8e',.96,0,'stone'),'stone':('#8f8272',.98,0,'stone'),
 'chalk':('#c4b59a',.96,0,'stone'),'umber':('#a78a6e',.98,0,'stone'),'flag':('#a59a88',.97,0,'stone'),
 'rough':('#88694c',.95,0,'wood'),'frame':('#63503d',.96,0,'wood'),'rim':('#a27e52',.95,0,'wood'),
 'weather':('#81766a',.98,0,'wood'),'dark':('#554738',.96,0,'wood'),'plaster':('#9d8b77',.98,0,'plaster'),
 'ochre':('#ac7e53',.79,.40,'roof'),'ochreL':('#ba8956',.78,.42,'roof'),'ochreD':('#986c48',.81,.43,'roof'),
 'oldTin':('#726a5d',.84,.29,'metal'),'patina':('#6d6f60',.88,.29,'metal'),'rimMetal':('#7c624b',.84,.35,'metal'),
 'green':('#67715d',.93,0,'wood'),'greenL':('#788074',.95,0,'wood'),'greenD':('#535f52',.96,0,'wood'),
 'glass':('#626763',.46,.22,'plain'),'mist':('#83837c',.52,.24,'plain'),'steel':('#a4a29a',.81,.47,'metal'),
 'wornIron':('#574e47',.86,.40,'metal'),'copper':('#9b6e51',.75,.44,'metal'),
 'linen':('#b3a385',.97,0,'canvas'),'light':('#ecae74',.72,0,'glow')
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
    S=128; rng=random.Random('Pioneer East Toolkeeper Shed '+k);px=array('f')
    im=bpy.data.images.new(k+' | local baked color',width=S,height=S,alpha=False)
    for v in range(S):
      for u in range(S):
        a,b=u/S,v/S
        n=.041*sin((a*3+b+sin(b*2*pi)*.23)*2*pi)*cos(b*6*pi)+.045*cos((b*4-a*3)*2*pi)+rng.uniform(-.04,.04)
        if kind in ('stone','brick','limeBrick'):
            rows=5 if kind=='stone' else 10; cols=4 if kind=='stone' else 5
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
        if kind=='weave':
            r=abs((a*4+b*6)%1-.5)+abs((a*4-b*6)%1-.5)
            n+=.063*cos(a*104*pi)*cos(b*141*pi)-.35*(r>.64)+.17*(r<.15)
        if kind=='limeBrick':
            n+=.085*cos(a*7+b*5)*sin(b*14-a*16)-.18*max(0,(sin(48.2*a+7*b)*cos(42*b-6*a)-.55)*2.2)
        if kind=='basket':
            n+=.127*cos(b*76*pi)+.067*sin(a*70*pi+sin(b*72*pi)*1.4)
        if kind=='soil':
            n+=.15*sin(a*61*pi+b*60*pi)*cos(b*45*pi-a*51*pi)
        if kind=='roof':
            n+=.042*sin(a*72*pi)+.049*cos((a-2*b)*8*pi)+.047*sin(21*a+29*b)
            n-=.14*max(0,sin(17*a+17*b)*cos(9*a-14*b))
        if kind=='metal':
            n+=.086*cos(a*5*pi+b*23*pi)+.11*sin(a*19+b*27)*cos(b*34-a*53)
        if kind=='roof':
            n-=.28*max(0,sin(13*a+20*b)*sin(b*34+a*8)-.27)+.115*max(0,sin(44*a-b*51)*cos(61*b+a*27)-.51)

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

def side(profile,x0,x1,mat):
    n=len(profile)
    mesh([(x,y,z) for x in (x0,x1) for z,y in profile],
         [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)

def metal_roof(x0,x1,z0,y0,z1,y1,mode,seed):
    rng=random.Random(seed)
    n=22 if mode=='master' else 15 if mode=='lod0' else 6
    # A substrate connects the whole envelope. Standing seams and oxidation
    # are seen above it, not duplicating the hidden tile faces for the game.
    surface([(x0,y0-.012,z0),(x1,y0-.012,z0),(x1,y1-.012,z1),(x0,y1-.012,z1)],.148,'frame')
    for j in range(n):
        a=x0+(x1-x0)*j/n;b=x0+(x1-x0)*(j+1)/n
        k=rng.choice(('ochre','ochre','ochre','ochreL','ochreD'))
        d=rng.uniform(.08,.19);z=z0+d*(z1-z0);y=y0+d*(y1-y0)
        mesh([(a,y,z),(b-.017,y,z),(b-.017,y1,z1),(a,y1,z1)],[(0,3,2,1)],k)
        mesh([(a,y0,z0),(b-.017,y0,z0),(b-.017,y,z),(a,y,z)],[(0,3,2,1)],
             rng.choice(('oldTin','oldTin','patina')))
        if mode!='far':
            bar3((a+.004,y0+.017,z0),(a+.004,y1+.024,z1),.036 if mode=='master' else .031,'rimMetal')
    # Fascia reads from street, wrapped ends don't look like unsupported planes.
    cube((x0+x1)/2,y0-.08,z0,x1-x0+.04,.187,.148,'rough')
    for u in (x0,x1):bar3((u,y0-.09,z0),(u,y1-.09,z1),.154,'rough')

def stones(a,b,y0,plane,mode,seed,turn=False):
    rng=random.Random(seed);u=a
    while u<b-.17:
        w=min(b-u,rng.uniform(.37,.86 if mode=='master' else 1.18))
        x0=u+.022;x1=u+w-.026;u+=w
        y=y0+rng.uniform(-.026,.028);h=rng.uniform(.226,.292)
        dx=min(.106,(x1-x0)*.25)
        p=[(x0+dx,y),(x1-dx,y+.02),(x1,y+.07),(x1-dx*.27,y+h-.06),(x1-dx,y+h),
           (x0+dx*.79,y+h-.019),(x0,y+h-.077),(x0+dx*.22,y+.053)]
        k=rng.choice(('sandstone','sandstone','chalk','umber','sandstone'))
        off=rng.uniform(.033,.088)
        if mode=='master':
            if turn:side(p,plane-.043,plane+off,k)
            else:plate(p,plane-.043,plane+off,k)
        else:
            # Chamfered 8-sided front tessellation ending at the grout.
            ax=lambda x,y,d:(d,y,x) if turn else (x,y,d)
            mesh([ax(a,b,plane+.009) for a,b in p]+[ax((x0+x1)*.5,y+h*.5,plane+off)],
                 [(i,(i+1)%8,8) for i in range(8)],k)

def window(x,y,z,w,h,mode,rows=2):
    cube(x,y,z,w+.16,h+.17,.165,'frame')
    cube(x,y,z+.095,w-.043,h-.055,.055,'glass')
    n=3 if w<2.10 else 5
    for i in range(n):
        cube(x+(i+.5-n/2)*w/n,y,z+.125,w/n-.053,h-.067,.018,'mist' if (i+rows)%3==0 else 'glass')
    for i in range(n+1):
        cube(x+(i-n/2)*w/n,y,z+.15,.054,h+.034,.069,'rough')
    for j in range(rows+1):
        cube(x,y+(j-rows/2)*h/rows,z+.15,w+.090,.058,.089,'rough')
    cube(x,y-h/2-.046,z+.097,w+.24,.117,.278,'rim')

def pot(x,y,z,r,h,mode,mat,open_top=True):
    n=18 if mode=='master' else 12 if mode=='lod0' else 7
    rings=[(0,.74),(.11,.78),(.79,1.0),(.94,1.0),(1,1.03),(.97,.88),(.78,.824)]
    if not open_top:rings=[(0,.81),(.065,.97),(.69,1),(.81,.75),(.883,.37),(1,.33)]
    v=[(x+r*rad*cos(2*pi*i/n),y+h*yy,z+r*rad*sin(2*pi*i/n)) for yy,rad in rings for i in range(n)]
    mesh(v,[tuple(range(n-1,-1,-1)),tuple(range((len(rings)-1)*n,len(rings)*n))]+[
         (j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)],mat)
    rr=r*(1.037 if open_top else .35)
    cylinder(x,y+h*.982,z,rr,n,.034 if open_top else .047,'wornIron' if open_top else 'oldTin',inside=r*.89 if open_top else 0)
    if mode=='master' and open_top:
        for j in range(12):
            a=pi*j/12;b=pi*(j+1)/12
            bar3((x+r*1.09*cos(a),y+h*.79+r*1.12*sin(a),z),(x+r*1.09*cos(b),y+h*.79+r*1.12*sin(b),z),.026,'wornIron')

def shutters(x,z,mode,s):
    for j in range(2 if mode=='far' else 3):
        xx=x+s*j*.188; zz=z-(j%2)*.119
        cube(xx,1.433,zz,.142,2.61,.575,'green' if j%2==0 else 'greenD')
        cube(xx+s*.071,1.44,zz+.262,.049,2.62,.086,'dark')
        cube(xx+s*.072,1.44,zz-.261,.056,2.62,.083,'frame')
        for y in (.236,1.390,2.664):cube(xx+s*.073,y,zz,.047,.105,.56,'greenD')
        if mode!='far':
            for i in range(11 if mode=='master' else 7):
                y=.338+i*(2.15/(11 if mode=='master' else 7))
                cube(xx+s*.088,y,zz,.034,.09,.479,'greenL')
            for y in (.448,2.398):
                cube(xx+s*.095,y,zz+.258,.086,.094,.164,'wornIron')

def spanner(x,y,z,h,mode):
    w=h*.272
    profile=[(x-w*.26,y-h*.50),(x+w*.31,y-h*.48),(x+w*.27,y+h*.23),
       (x+w*.46,y+h*.31),(x+w*.44,y+h*.49),(x+w*.19,y+h*.51),
       (x+w*.18,y+h*.36),(x-w*.12,y+h*.36),(x-w*.16,y+h*.51),
       (x-w*.41,y+h*.45),(x-w*.46,y+h*.30),(x-w*.23,y+h*.20)]
    plate(profile,z-.012,z+.026,'steel')
    if mode!='far':cylinder(x,y-h*.496,z+.012,h*.109,10,.045,'steel','Z',inside=h*.059)

def toolboard(mode):
    # All hand tools are decorative meshes on a timber back board.
    z=1.421
    cube(-4.672,1.972,z,2.424,1.71,.141,'rim')
    cube(-4.672,2.81,z+.089,2.51,.078,.144,'frame')
    for x in (-5.863,-3.477):cube(x,1.98,z+.083,.104,1.66,.143,'frame')
    if mode!='far':
        for i in range(5):cube(-4.66,1.314+i*.31,z+.075,2.288,.035,.043,'rough')
    for x,y,h in [(-4.47,2.345,.66),(-4.04,2.385,.74)]:spanner(x,y,z+.114,h,mode)
    cube(-5.22,2.086,z+.196,.806,.076,.234,'frame')
    # Hand plane: sled sole, bed and raised wooden handle.
    cube(-5.22,2.176,z+.216,.697,.105,.245,'oldTin')
    plate([(-5.547,2.225),(-5.338,2.226),(-5.158,2.392),(-5.266,2.428)],z+.106,z+.321,'rim')
    bar3((-5.008,2.239,z+.221),(-4.985,2.375,z+.230),.090,'rough')
    cylinder(-5.504,2.26,z+.205,.071,10,.13,'rough')
    for i,x in enumerate((-5.60,-5.36,-5.12,-4.87,-4.62)):
        y=1.569+.024*sin(i*1.8)
        cylinder(x,y,z+.123,.051,9 if mode!='far' else 6,.25,'rough')
        bar3((x,y-.13,z+.113),(x,y-.27,z+.113),.034,'steel')
    cube(-3.753,2.42,z+.105,.064,.41,.048,'steel')
    cylinder(-3.75,2.135,z+.137,.047,9,.173,'rough')

def bench(mode):
    x,z=-4.66,2.067
    for u in (-1.14,1.14):
        for v in (-.428,.428):cube(x+u,.561,z+v,.161,.920,.168,'rough')
        cube(x+u,.406,z,.166,.172,1.007,'frame')
    cube(x,.371,z,2.48,.118,.902,'rim')
    for j in range(5 if mode!='far' else 2):
        n=5 if mode!='far' else 2
        cube(x,1.014,z+(j+.5-n/2)*(1.195/n),2.70,.151,1.159/n,'rim' if j%3 else 'rough')
    cube(x, .883,z+.483,2.63,.201,.171,'rough')
    # Very recognizable little bolted bench vise.
    bx,bz=-5.48,2.455
    cylinder(bx,1.103,bz,.244,14 if mode!='far' else 8,.071,'wornIron')
    cube(bx,1.218,bz,.416,.192,.40,'oldTin')
    cube(bx,1.355,bz+.106,.405,.108,.105,'steel')
    cube(bx,1.345,bz-.07,.364,.101,.078,'steel')
    cylinder(bx,1.210,bz+.247,.077,10,.202,'wornIron','Z')
    bar3((bx-.184,1.155,bz+.324),(bx+.193,1.267,bz+.324),.035,'steel')
    for a,b,r,h,k in [(-4.73,1.95,.128,.299,'copper'),(-4.31,1.91,.143,.388,'oldTin'),(-3.99,2.102,.113,.206,'wornIron')]:
        pot(a,1.093,b,r,h,mode,k,False)
    if mode!='far':
        # Gravity-folded cloth crosses the front of the work surface.
        for j in range(12 if mode=='master' else 6):
            n=12 if mode=='master' else 6
            a=-3.86+j*.455/n;b=a+.455/n
            ya=.606+.038*sin(j*.9);yb=.606+.038*sin((j+1)*.9)
            mesh([(a,1.099,2.405),(b,1.099,2.405),(b,1.09,2.638),(a,1.09,2.638),
                  (a,ya,2.705+.022*cos(j)),(b,yb,2.705+.022*cos(j+1))],[(0,1,2,3),(3,2,5,4)],'linen')
    toolboard(mode)

def build(mode):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    detail=mode!='far';master=mode=='master'
    # A connected tool bay with the closed store on its right, on the same lip.
    for x,z,w,d,h in [(0,.091,12.83,9.85,.115),(-.12,5.145,12.94,.424,.064)]:
        cube(x,h*.5-.025,z,w,h+.05,d,'flag')
        n=24 if master else 13 if detail else 5
        for j in range(n):
            u=x-w/2+(j+.5)*w/n
            cube(u,h-.014,z+d/2-.173,w/n-.022,.048,.337,
                 ('flag','chalk','stone','flag')[j%4])
    # Side and rear planks on the left, with a mottled stone back wall.
    cube(-6.303,1.825,-.242,.229,3.52,8.67,'weather')
    cube(-6.285,.282,-.242,.340,.567,8.66,'stone')
    cube(-1.987,1.845,-4.627,8.65,3.57,.285,'mortar')
    for z,y,m in [(-4.43,1.610,'plaster'),(-4.40,2.19,'weather')]:
        if m=='plaster':cube(.330,y,z,3.618,2.99,.048,m)
        else:cube(-4.48,y,z,3.32,1.89,.091,m)
    if detail:
        n=32 if master else 14
        for i in range(n):
            z=-4.53+i*8.61/(n-1)
            cube(-6.435,1.92,z,.093,2.86,.059,'rim' if i%4==0 else 'frame')
            cube(-6.161,1.95,z,.059,2.78,.053,'rough' if i%5==0 else 'frame')
    # Extended continuous stone volume and a solid green door.
    cube(4.324,1.862,-.087,4.19,3.56,9.47,'mortar')
    if detail:
        for j in range(10 if master else 8):
            y=.115+j*(.303 if master else .374)
            stones(2.26,6.39,y,4.673,mode,4138+j)
            stones(-4.78,4.67,y,6.408,mode,2448+j,True)
            if master:stones(2.32,6.39,y,-4.829,mode,538+j)
    for x in (-6.235,2.235,6.303):
        if x==6.303:
            cube(x,1.649,4.686,.191,3.084,.184,'rough')
            continue
        cube(x,.287,4.467,.544,.373,.574,'stone')
        cube(x,1.943,4.467,.266,3.313,.276,'rough')
        inward=.71 if x<0 else -.64
        bar3((x,2.760,4.49),(x+inward,3.364,4.49),.168,'rough')
        for y in (.59,1.14):
            if master:cylinder(x,y,4.616,.037,9,.048,'wornIron','Z')
    cube(-.033,3.438,4.485,12.83,.27,.247,'frame')
    cube(-.043,3.177,-4.401,12.69,.247,.199,'frame')
    if mode!='far':
        for xx in [-5.82+i*(11.95/(18 if master else 9)) for i in range(19 if master else 10)]:
            bar3((xx,3.387,5.21),(xx,4.405,-2.17),.119,'rough')
            bar3((xx,4.385,-2.17),(xx,3.51,-5.17),.118,'frame')
        for z in (-2.72,-.68,1.33,3.33):
            y=4.39-(z+2.17)*.15 if z>-2.17 else 4.39+(z+2.17)*.29
            cube(-2.04,y-.07,z,8.52,.154,.173,'rough')
    window(4.058,2.770,4.746,2.203,.777,mode)
    cube(5.555,1.514,4.748,1.362,2.587,.160,'frame')
    cube(5.551,1.485,4.848,1.142,2.461,.069,'green')
    for y in (.551,2.337):
        cube(5.559,y,4.903,1.114,.082,.057,'greenD')
        cube(5.845,y,4.939,.493,.089,.041,'wornIron')
    for j in range(7 if detail else 2):
        dx=.144 if detail else .30
        cube(5.553+(j-(3 if detail else .5))*dx,1.49,4.893,.020,2.37,.032,'greenL')
    cylinder(5.159,1.381,4.934,.049,10,.073,'copper','Z')
    shutters(-5.843,4.660,mode,-1);shutters(1.810,4.660,mode,1)
    # Low-slung main roof, then the daylight clerestory over the work area.
    for x in (-6.43,6.41):
        side([(-4.78,3.59),(-2.17,4.44),(4.216,3.59)],x-.04,x+.04,'weather')
    metal_roof(-6.66,6.65,5.28,3.469,-2.17,4.601,mode,43)
    metal_roof(-6.66,6.65,-5.24,3.665,-2.17,4.601,mode,55)
    cube(0,4.607,-2.17,13.34,.075,.173,'rimMetal')
    side([(-5.09,3.74),(-5.09,4.591),(-2.19,5.600),(-2.19,4.476)],-6.383,1.105,'weather')
    for x in (-5.092,-2.673,-.250):
        window(x,4.996,-2.14,2.048,.584,mode,1)
        cube(x+1.112,4.981,-2.05,.176,.977,.259,'rough')
    metal_roof(-6.69,1.307,-5.253,4.659,-1.947,5.636,mode,71)
    cube(-2.69,5.624,-1.936,8.02,.109,.138,'rimMetal')
    # Oil shelf and bench: all models integrated, central and right lanes clear.
    bench(mode)
    for u in (-5.605,-3.729):
        cube(u,1.333,-2.89,.142,2.44,.16,'frame')
    for y in (.493,1.234,1.963):
        cube(-4.656,y,-2.897,2.02,.111,.69,'rough')
    for x,z,y,r,h,k in [(-5.18,-2.780,.552,.159,.585,'wornIron'),(-4.449,-2.86,.552,.238,.528,'oldTin'),
                         (-5.36,-2.772,1.29,.143,.33,'copper'),(-4.76,-2.772,1.29,.137,.41,'oldTin'),
                         (-4.19,-2.79,1.29,.118,.299,'wornIron'),(-4.58,-2.88,2.015,.121,.377,'copper')]:
        if detail or y<.6:pot(x,y,z,r,h,mode,k,False)
    for x,z,r,h,mat in [(3.337,4.907,.345,.610,'oldTin'),(4.216,4.939,.248,.432,'copper')]:
        pot(x,.105,z,r,h,mode,mat)
    cube(-5.06,.269,-3.93,1.04,.435,.779,'rim')
    cube(-4.06,.238,-3.46,.78,.374,.634,'weather')
    # Copper shade over the bench; dusty light rather than a fake emissive halo.
    bar3((-4.903,3.52,1.43),(-4.903,3.29,1.98),.033,'wornIron')
    bar3((-4.903,3.29,1.98),(-4.903,2.978,1.98),.036,'wornIron')
    pot(-4.903,2.852,1.98,.246,.157,mode,'copper',False)
    cylinder(-4.903,2.847,1.98,.139,12,.048,'light')
    if master:
        for j in range(22):
            x=-5.51+((j*.338)%1.81)
            cube(x,1.103,2.305+((j*.085)% .194),.028,.013,.079,'oldTin',j*.688)
    me=bpy.data.meshes.new('East Toolkeeper Shed geometry '+mode)
    me.from_pydata(verts,[],faces);me.update()
    for key in palette:me.materials.append(MAT[key])
    idx={k:i for i,k in enumerate(palette)}
    for p,k in zip(me.polygons,mids):p.material_index=idx[k]
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        k=list(palette)[p.material_index];nx,ny,nz=(abs(x) for x in p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.66 or k in ('ochre','ochreL','ochreD','patina') else (y,z) if nx>ny else (x,z)
            q=2.72 if k in ('sandstone','stone','flag','chalk','umber','mortar') else 1.94 if k=='linen' else 2.83
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    ob=bpy.data.objects.new('Pioneer_East_Toolkeeper_Shed_'+mode,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'eastwork-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('eastwork.glb' if level=='lod0' else 'eastwork-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'eastwork.glb'))
    s=bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=350,location=(0,0,-.015))
    mat=bpy.data.materials.new('soft ground for review');mat.diffuse_color=(.224,.207,.183,1)
    bpy.context.object.data.materials.append(mat)
    for pos,power,c,size,point in [
      ((-16,-16,25),13900,(1,.89,.76),13,(0,-1,3)),
      ((12,-15,10),4650,(.89,.92,1),14,(0,-3,2.3)),
      ((3,-10,4.4),1200,(1,.94,.84),9,(0,1.2,1.65)),
      ((-2.15,-8.1,2.18),460,(1,.81,.64),4.1,(-3.4,-.1,1.04)),
      ((6,15,22),8100,(.93,.95,1),16,(0,0,5))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,point)
    s.world=bpy.data.worlds.new('Dusty clear sky');s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.43,.49,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
    bpy.ops.object.camera_add(location=(-6.85,-30,7.82));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=18.5;aim(cam,(.08,-.34,2.49))
    s.render.engine='CYCLES';s.cycles.samples=72;s.cycles.adaptive_threshold=.020;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'eastwork-render.png');bpy.ops.render.render(write_still=True)
