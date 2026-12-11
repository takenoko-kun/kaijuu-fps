"""East Provisions Shop: architectural GPT Image reference, locally embedded PBR.
Model in metres; GLB uses +Z front, origin at ground centre.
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
 'stone':('#82796c',.97,0,'stone'),'mauve':('#9a8b81',.98,0,'stone'),
 'chalk':('#b8a995',.96,0,'stone'),'limestone':('#a69985',.96,0,'stone'),
 'plaster':('#c4ae90',.97,0,'plaster'),'beam':('#75553d',.93,0,'wood'),
 'rim':('#8d6948',.94,0,'wood'),'dark':('#543e2e',.96,0,'wood'),
 'door':('#765338',.95,0,'wood'),'roof':('#515b54',.92,.06,'roof'),
 'roofD':('#414b49',.94,.06,'roof'),'roofL':('#63716a',.92,.04,'roof'),
 'moss':('#6d7354',.96,0,'roof'),'amber':('#bd8645',.66,0,'glow'),
 'lit':('#efa750',.53,0,'glow'),'soil':('#574135',.98,0,'soil'),
 'leaf':('#6f7850',.98,0,'plain'),'linen':('#c1a078',.96,0,'canvas'),
 'shade':('#98774c',.97,0,'canvas'),'cream':('#ded2a6',.94,0,'plain'),
 'green':('#365044',.95,0,'wood'),'greenD':('#314138',.95,0,'wood'),
 'gold':('#c1974b',.86,.15,'plain'),'iron':('#4c4640',.86,.49,'metal'),
 'brass':('#a28354',.77,.48,'metal'),'terracotta':('#995c43',.94,0,'clay'),
 'bag':('#855f43',.94,0,'canvas'),'bagL':('#9a7550',.94,0,'canvas')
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
        bs.inputs['Emission Strength'].default_value=.39 if k=='amber' else 1.35
        return mat
    if kind=='plain':return mat
    S=128; rng=random.Random('Pioneer East Provisions Shop '+k);px=array('f')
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

        tone=1.45 if kind=='wood' else 1.24 if kind in ('roof','metal') else 1.08
        px.extend((*[max(.014,min(.98,x**tone*(1+n))) for x in raw],1))
    im.pixels.foreach_set(px);im.pack()
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=im;mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return mat
palette.update({
 'roof':('#ac7437',.88,.13,'roof'),'roofD':('#79502e',.93,.12,'roof'),
 'roofL':('#a87941',.89,.12,'roof'),'canvas':('#666d43',.99,0,'canvas'),
 'flax':('#ba9a68',.96,0,'canvas'),'oat':('#d2b277',.94,0,'basket'),
 'wicker':('#9f713d',.96,0,'basket'),'red':('#a44331',.69,0,'plain'),
 'redL':('#b97842',.76,0,'plain'),'fat':('#be9966',.94,0,'clay'),
 'jar':('#a48365',.76,0,'clay'),'jarD':('#6f4529',.56,0,'clay'),
 'pane':('#4b5a55',.56,.12,'plain'),'oatGold':('#a98045',.96,0,'basket')
})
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

def quad(a,b,c,d,k):mesh([a,b,c,d],[(0,1,2,3)],k)

def ring(x,y,z,r,t,k,n=12):
    cylinder(x,y,z,r,n,t,k,'Z',r*.69)

def profile(a,cx,y,z,s,m):
    return plate([(cx+u*s,y+v*s) for u,v in a],z-.043,z+.044,m)
def roof(x0,x1,z0,z1,y0,y1,mode,seed):
    r=random.Random(seed)
    surface([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],.132,'roofD')
    n=max(3,int((x1-x0)/(.35 if mode=='master' else .75 if mode=='lod0' else 1.47)))
    for i in range(n):
        a=x0+(x1-x0)*i/n+.006;b=x0+(x1-x0)*(i+1)/n-.007
        k=r.choice(['roof','roof','roof','roofL','roofD'])
        quad((a,y0+.017,z0),(b,y0+.017,z0),(b,y1+.017,z1),(a,y1+.017,z1),k)
        bar3((a,y0+.024,z0),(a,y1+.023,z1),.043 if mode!='far' else .070,'roofD')
    bar3((x0,y1-.075,z1),(x1,y1-.075,z1),.156,'beam')
    for x in (x0,x1):bar3((x,y0-.075,z0),(x,y1-.075,z1),.137,'dark')
def front_glass(x,z,y,w,h,mode):
    cube(x,y,z,w+.15,h+.13,.16,'beam')
    cube(x,y,z+.09,w,h,.056,'pane')
    for u in [-.5,-.17,.17,.5]:
        cube(x+u*w,y,z+.131,.074,h+.084,.086,'dark')
    for v in [-.5,0,.5]:
        cube(x,y+v*h,z+.134,w+.116,.094,.174,'rim')
    if mode!='far':
        for u,off in [(-.32,.08),(.06,.095),(.40,.072)]:
            cube(x+u*w,y+off,z+.123,.098,h*.78,.019,'greenD')
def jar(x,y,z,s,mode,mat='fat'):
    N=14 if mode=='master' else 9 if mode=='lod0' else 6
    shape=[(.56,0),(.69,.10),(.86,.36),(.81,.73),(.59,.93),(.40,1.0),(.40,1.10),(.47,1.12)]
    p=[(x+r*s*cos(2*pi*k/N),y+d*s,z+r*s*sin(2*pi*k/N)) for r,d in shape for k in range(N)]
    for i in range(len(shape)-1):
        mesh(p[i*N:(i+2)*N],[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)],mat if i<3 else 'jarD')
    cylinder(x,y+s*1.14,z,.39*s,N,.082*s,'dark')
def lozenge(x,y,z,s,mode,k):
    n=10 if mode=='master' else 7 if mode=='lod0' else 5
    levels=[(.64,0),(.96,.16),(1.16,.6),(.87,1.11),(.46,1.24)]
    p=[(x+r*s*cos(2*pi*j/n),y+h*s,z+(r*.81)*s*sin(2*pi*j/n)) for r,h in levels for j in range(n)]
    mesh(p,[tuple(range(n-1,-1,-1)),tuple(range((len(levels)-1)*n,len(levels)*n))]+[
        (i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(levels)-1) for j in range(n)],k)
    cube(x,y+1.25*s,z,.57*s,.14*s,.47*s,'shade')
def display_box(x,z,y,w,d,k,mode):
    cube(x,y+.22,z,w,.32,d,'wicker')
    cube(x,y+.393,z,w*.92,.055,d*.91,k)
    for sx in (-.5,.5):cube(x+sx*w,y+.39,z,.059,.075,d+.036,'rim')
    for sz in (-.5,.5):cube(x,y+.39,z+sz*d,w+.038,.087,.054,'rim')
    if k=='red':
        for i in range(6 if mode=='master' else 4 if mode=='lod0' else 0):
            u=x-w*.36+((i*5)%7)*w*.11;v=z-d*.36+((i*3)%7)*d*.115
            rad=.112+.011*(i%3)
            cylinder(u,y+.416,v,rad,8 if mode=='master' else 6,.106,'redL' if i%3==1 else 'red')
            if mode=='master':cube(u,y+.486,v,.023,.054,.024,'dark')
def emblem(cx,y,z,mode):
    q=[(-1.50,-.59),(1.50,-.59),(1.50,.41),(1.25,.62),(.65,.74),(0,.94),(-.65,.74),(-1.28,.63),(-1.50,.41)]
    profile(q,cx,y,z,1.10,'rim');profile(q,cx,y,z+.057,1.025,'greenD')
    shape=[(-.30,-.43),(.30,-.43),(.435,-.14),(.394,.26),(.237,.52),(.23,.65),(-.23,.65),(-.237,.52),(-.394,.26),(-.435,-.14)]
    profile(shape,cx,y+.02,z+.124,.94,'cream')
    for s in (-1,1):
        for a,b in [((.30,.42),(.52,.41)),((.52,.41),(.59,.23)),((.59,.23),(.51,.056)),((.51,.056),(.373,.023))]:
            bar3((cx+s*a[0],y+a[1],z+.164),(cx+s*b[0],y+b[1],z+.164),.048,'gold')
        bar3((cx+s*.25,y-.522,z+.214),(cx+s*1.17,y+.203,z+.214),.026,'gold')
        for i in range(5 if mode!='far' else 3):
            f=i/(4 if mode!='far' else 2)
            u=cx+s*(.43+f*.529); v=y-.372+f*.405
            for p in (-1,1):
                du=s*(.152-p*.079);dv=.124+p*.078
                dx=-dv*.23;dy=du*.23
                z1=z+.245
                quad((u,v,z1),(u+du*.52+dx,v+dv*.52+dy,z1),
                     (u+du,v+dv,z1),(u+du*.56-dx,v+dv*.56-dy,z1),'gold')
def build(mode):
    verts.clear();faces.clear();mids.clear()
    near=mode!='far'; detailed=mode=='master'
    # Leave the walkable porch, steps, centre aisle and recessed door in their real positions.
    cube(0,.055,.01,13.73,.11,10.77,'stone')
    cube(0,.193,3.79,13.27,.129,2.65,'limestone')
    cube(0,.114,5.23,7.25,.10,.29,'chalk')
    cube(0,.130,2.07,4.10,.251,3.23,'limestone')
    if near:
        rr=random.Random('pantry staggered front pavers')
        for zi, (z,row) in enumerate([(5.017,17),(4.42,15),(3.67,17),(2.92,14)]):
            for i in range(row):
                x=-6.3+(i+.46+(-.18 if zi%2 else .09))*12.6/row
                dr=rr.uniform(-.07,.07)
                cube(x,.261,z+dr,12.4/row-.043,.030,.49+dr,rr.choice(['stone','mauve','chalk','limestone']))
        for i in range(6):
            for j in range(6):
                cube(-1.64+i*.65,.262,.86+j*.270,.628,.024,.247,['limestone','stone','chalk'][(i+j*3)%3])
    # Main side wings and a closed store-room beyond the open covered entrance.
    cube(-4.73,1.75,-.59,4.05,3.28,6.97,'stone')
    cube(4.74,1.75,-.50,4.0,3.28,7.08,'limestone')
    cube(0,1.81,-3.57,5.43,3.41,2.33,'stone')
    cube(0,3.15,-.24,4.32,.68,6.31,'dark')
    cube(0,3.287,.02,13.27,.429,8.32,'beam')
    for x in (-6.677,6.697):
        for z in (-3.89,.11,2.25):
            cube(x,1.78,z,.16,3.38,.191,'dark')
    for x in (-6.46,-2.411,2.48,6.47):
        cube(x,.577,4.574,.461,.652,.493,'stone')
        cube(x,1.976,4.575,.261,2.77,.274,'beam')
        if near:
            for sg in (-1,1):
                if (x<0 and sg>0) or (x>0 and sg<0):
                    bar3((x,2.47,4.57),(x+sg*.61,3.157,4.57),.145,'rim')
                    bar3((x,2.49,4.55),(x,3.09,3.98),.132,'beam')
    cube(0,3.248,4.574,13.22,.239,.292,'beam')
    cube(0,3.349,4.644,13.27,.098,.087,'rim')
    # Open aisle timbers, solid back door, shop glazing and covered shelves.
    for x in (-2.33,2.28):
        cube(x,1.57,1.41,.214,2.62,.391,'beam')
        for z in [2.48,.43,-1.15]:
            cube(x,2.98,z,.235,.225,.193,'dark')
    cube(-.14,1.52,-2.341,1.74,2.73,.178,'dark')
    for i in range(7 if near else 4):
        n=7 if near else 4
        cube(-.91+(i+.5)*1.54/n,1.51,-2.231,1.54/n-.013,2.45,.066,'door' if i%3 else 'rim')
    for y in (.37,.50,1.15,2.14,2.73):cube(-.14,y,-2.177,1.58,.089,.095,'beam')
    for i in (-1,0,1):
        cube(-.14+i*.273,2.22,-2.116,.170,.346,.029,'amber')
    ring(.412,1.26,-2.107,.069,.047,'iron',9)
    front_glass(4.455,3.094,1.937,3.18,1.81,mode)
    front_glass(-4.57,2.963,2.07,2.69,1.61,mode)
    if near:
        for u in (3.16,3.81,4.45,4.96,5.38):
            jar(u,1.02,3.202,.18+(int(u*10)%4)*.036,mode,'jar')
        for sg in (-1,1):
            for i in range(2):
                x=sg*2.506;z=-.23+i*.82
                jar(x,.287,z,.29+i*.077,mode,'terracotta')
    # Ochre standing seam roofs. Three tapered plaster clerestories create a readable stepped industrial roofline.
    roof(-6.91,6.91,-3.65,5.05,4.48,3.578,mode,13)
    roof(-6.92,6.91,-5.34,-3.58,3.84,4.481,mode,15)
    for i,(x0,x1,h) in enumerate([(-1.78,.89,5.57),(.93,3.57,5.41),(3.62,6.18,5.24)]):
        lo=h-.76;bt=h-1.034
        p0=[(x0,4.051),(x1,4.051),(x1,h),(x0,lo)]
        plate(p0,-3.64,-.365,'plaster')
        p=[];l=x0+.49;r=x1-.33
        top=lambda v:lo+(h-lo)*(v-x0)/(x1-x0)
        plate([(l,bt+.13),(r,bt+.13),(r,top(r)-.137),(l,top(l)-.137)],-.380,-.317,'pane')
        for x in (l,l+(r-l)*.25,l+(r-l)*.50,l+(r-l)*.75,r):
            y0=bt+.122;y1=top(x)-.110
            cube(x,(y0+y1)/2,-.292,.065,max(.10,y1-y0),.054,'beam')
        bar3((x0-.104,lo+.082,-.332),(x1+.118,h+.089,-.332),.133,'rim')
        bar3((x0-.090,lo+.077,-3.691),(x1+.118,h+.089,-3.691),.144,'rim')
        surface([(x0-.11,lo+.095,-3.75),(x1+.13,h+.105,-3.75),(x1+.13,h+.105,-.288),(x0-.11,lo+.095,-.288)],.119,'roofD')
    # Short timber gable and emblem, fitted into the seam roof rather than a generic front wall.
    g=[(-5.08,3.525),(-1.16,3.525),(-1.16,4.02),(-3.39,5.203),(-5.08,4.095)]
    plate(g,2.96,4.905,'dark')
    for j in range(16 if near else 7):
        n=16 if near else 7; x=-5.048+(j+.5)*3.842/n
        ym=5.203-(5.203-4.086)*abs(x+3.39)/(1.69 if x<-3.39 else 2.2)
        cube(x,(3.567+ym)/2,4.919,3.84/n-.020,ym-3.567,.037,'beam' if j%3!=2 else 'door')
    for a,b in [((-5.25,4.063),(-3.39,5.276)),((-3.39,5.276),(-.99,3.968))]:
        surface([(a[0],a[1],2.02),(b[0],b[1],2.02),(b[0],b[1],5.125),(a[0],a[1],5.125)],.117,'roof')
        bar3((a[0],a[1]-.069,5.147),(b[0],b[1]-.069,5.147),.145,'rim')
    emblem(-3.11,4.051,5.029,mode)
    # Two grain hoppers and sacks under the left canopy, never in the centre approach.
    for i,x in enumerate((-5.60,-4.02)):
        box=[(x-.58,2.40),(x+.58,2.40),(x+.55,1.486),(x+.22,1.240),(x-.23,1.240),(x-.53,1.486)]
        plate(box,3.281,4.131,'rim')
        for off in (-.52,.52):cube(x+off,1.343,4.124,.132,1.95,.191,'dark')
        for y in (1.519,1.803,2.120,2.425):cube(x,y,4.142,1.11,.083,.149,'beam')
        cube(x,1.17,4.156,.59,.121,.362,'door')
        lozenge(x-.28,.267,4.447,.412+i*.045,mode,'flax')
        lozenge(x+.28,.259,4.032,.36-i*.04,mode,'shade')
    # Recessed green produce counter and scalloped short canvas awning.
    cube(4.537,.706,4.045,3.29,.84,1.173,'green')
    cube(4.535,1.150,4.097,3.52,.132,1.325,'greenD')
    for i in range(3):
        cube(3.42+i*1.117,.71,4.654,1.048,.719,.037,'greenD')
        for x in (2.947+i*1.117,3.916+i*1.117):
            cube(x,.704,4.686,.064,.733,.051,'rim')
    for i,k in enumerate(('oat','oatGold','red')):
        display_box(3.36+1.12*i,4.239,1.190,.936,.782,k,mode)
    if near:
        for x,z,s,k in [(3.11,3.71,.27,'fat'),(3.54,3.72,.22,'jar'),(5.61,3.71,.275,'fat'),(6.32,4.93,.37,'fat'),(-6.10,3.47,.30,'terracotta')]:
            jar(x,1.193 if z<4 and x>0 else .266,z,s,mode,k)
    for i in range(4):
        l=2.71+i*.909;r=l+.899
        surface([(l,3.18,3.087),(r,3.18,3.087),(r,2.57,4.24),(l,2.57,4.24)],.037,'canvas')
        plate([(l,2.593),(r,2.593),(r,2.429),(l+.666,2.368),(l+.23,2.392),(l,2.456)],4.226,4.269,'canvas')
        if near:bar3((l,3.185,3.081),(l,2.578,4.247),.031,'linen')
    for x in (2.729,6.306):
        bar3((x,3.146,3.16),(x,2.58,4.217),.047,'iron')
        bar3((x,2.59,4.22),(x,2.25,3.18),.047,'iron')
    if near:
        for k in range(3):
            x=-1.58+k*1.34
            cube(x,2.93,1.65,.10,.5,.103,'iron')
            cube(x,2.672,1.65,.258,.301,.262,'amber')
            cube(x,2.515,1.65,.322,.052,.324,'dark')
            cube(x,2.842,1.65,.331,.058,.348,'dark')
    # Masonry vent and water pipe.
    cube(-5.39,4.413,-2.76,.632,2.24,.622,'stone')
    cube(-5.39,5.571,-2.76,.790,.131,.786,'dark')
    for x in (-5.62,-5.16):
        for z in (-2.98,-2.54):cube(x,5.774,z,.097,.327,.096,'beam')
    cube(-5.39,5.963,-2.76,.721,.124,.695,'roofD')
    bar3((6.65,3.51,4.68),(6.75,3.22,4.61),.114,'iron')
    bar3((6.75,3.22,4.61),(6.75,.40,4.61),.122,'greenD')
    if detailed:
        for l,r,z,base,rows in [(-6.45,-2.48,2.92,.25,3),(2.48,6.42,3.071,.25,3)]:
            rng=random.Random(str(l))
            for j in range(rows):
                for i in range(9):
                    w=(r-l)/9;v=l+(i+.5)*w
                    cube(v,base+.135+j*.194,z+.018+j*.005,w-.036,.159,.049,
                         rng.choice(['stone','limestone','mauve','chalk']))
        for x in (-6.46,-2.411,2.48,6.47):
            for y in (.88,1.46,2.14,2.92):
                for dx in (-.074,.078):cylinder(x+dx,y,4.719,.023,7,.023,'iron','Z')
    me=bpy.data.meshes.new('East Provisions Shop geometry '+mode)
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
            a,b=(x,y) if nz>.66 or k in ('roof','roofD','roofL','moss') else (y,z) if nx>ny else (x,z)
            q=2.72 if k in ('stone','mauve','limestone','chalk') else 1.94 if k in ('linen','shade','bag','bagL') else 2.83
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    ob=bpy.data.objects.new('Pioneer_East_Provisions_Shop_'+mode,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'eastpantry-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('eastpantry.glb' if level=='lod0' else 'eastpantry-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'eastpantry.glb'))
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
    bpy.ops.object.camera_add(location=(8.30,-30.5,10.8));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=17.25;aim(cam,(.03,-.48,2.68))
    s.render.engine='CYCLES';s.cycles.samples=104;s.cycles.adaptive_threshold=.016;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'eastpantry-render.png');bpy.ops.render.render(write_still=True)
