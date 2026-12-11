"""North Street Home: architectural GPT Image reference, locally embedded PBR.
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
    S=128; rng=random.Random('Pioneer North Street Home '+k);px=array('f')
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
 'roof':('#805041',.97,0,'roof'),'roofD':('#654239',.98,0,'roof'),
 'roofL':('#8b5848',.96,0,'roof'),'slate':('#615b52',.94,0,'stone'),
 'blue':('#435b66',.92,0,'wood'),'blueD':('#304651',.93,0,'wood'),
 'blueL':('#536e79',.90,0,'wood'),'glass':('#645c50',.59,.12,'plain'),
 'cream':('#c4ab84',.96,0,'canvas'),'linen':('#b3a085',.98,0,'canvas'),
 'leafD':('#3f5337',.95,0,'plain'),'leafL':('#697448',.95,0,'plain'),
 'flower':('#ac6351',.88,0,'plain'),'blossom':('#d6c5a2',.90,0,'plain')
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
# Redistribute the count between the readable handmade roof, masonry and window furniture.
def shingled(a,b,v0,v1,mode,seed):
    x0,y0=a;x1,y1=b;mx=x1-x0;my=y1-y0
    surface([(x0,y0,v0),(x1,y1,v0),(x1,y1,v1),(x0,y0,v1)],.145,'roofD')
    n=max(3,round(math.hypot(mx,my)/(.36 if mode=='master' else .53 if mode=='lod0' else .93)))
    k=max(3,round((v1-v0)/(.50 if mode=='master' else .85 if mode=='lod0' else 1.50)))
    rng=random.Random(seed)
    upwards=my>0
    for i in range(n):
        a=i/n; b=(i+.997)/n
        for j in range(k+i%2):
            l=max(v0,v0+(j-.5*(i%2))*(v1-v0)/k+.014)
            r=min(v1,v0+(j+1-.5*(i%2))*(v1-v0)/k-.013)
            if r<=l+.024:continue
            m=rng.choices(['roof','roofD','roofL'],[77,9,14])[0]
            xx=x0+a*mx;yy=y0+a*my+.014;xx1=x0+b*mx; yy1=y0+b*my+.014
            p0=(xx,yy+(.018 if upwards else .045),l);p1=(xx1,yy1+(.045 if upwards else .018),l)
            p2=(p1[0],p1[1],r);p3=(p0[0],p0[1],r)
            quad(p0,p1,p2,p3,m)
            if mode!='far':
                u,v=(p1,p2) if upwards else (p0,p3)
                quad((u[0],u[1]-.048,u[2]),u,v,(v[0],v[1]-.048,v[2]),'roofD')
    for z in (v0,v1):
        bar3((x0,y0-.089,z),(x1,y1-.089,z),.163,'beam')
    if mode=='master':
        for t in (.18,.38,.59,.80):
            x=x0+t*mx;y=y0+t*my
            for z in (v0+.02,v1+.01):cube(x,y-.19,z,.129,.116,.37,'dark')

def rubble(x0,x1,z,v0,v1,mode,seed,side_axis=False):
    r=random.Random(seed);n=6 if mode=='master' else 3 if mode=='lod0' else 0
    for row in range(n):
        x=x0;rsize=.31 if mode=='master' else .56
        while x<x1-.048:
            a=x+.012;wid=min(x1-x,r.uniform(.72,1.53)*rsize);b=x+wid-.012;x+=wid
            if b-a<.083:continue
            y0=v0+(v1-v0)*row/n+.009;y1=v0+(v1-v0)*(row+1)/n-.010
            y0+=r.uniform(-.014,.014);y1+=r.uniform(-.013,.013)
            cut=min(.07,(b-a)*.27,(y1-y0)*.3);w=(a+b)/2
            points=[(a+cut,y0),(b-cut,y0),(b,y0+cut),(b,y1-cut),(b-cut,y1),(a+cut,y1),(a,y1-cut),(a,y0+cut)]
            if side_axis:vs=[(z,y,v) for v,y in points]+[(z+.071,(y0+y1)/2,w)]
            else:vs=[(v,y,z) for v,y in points]+[(w,(y0+y1)/2,z+.066)]
            mesh(vs,[(i,(i+1)%8,8) for i in range(8)],r.choice(['limestone','mauve','slate','stone']))
def blue_window(x,y,z,w,h,mode,shutters=True):
    cube(x,y,z,w+.25,h+.26,.16,'dark')
    cube(x,y,z+.10,w,h,.040,'glass')
    if mode!='far':
        for s in (-1,1):
            p=x+s*w*.49;q=x+s*w*.12
            plate([(p,y-h*.483),(p-s*w*.18,y-h*.473),
              (p-s*w*.077,y-h*.105),(q,y+h*.473),(p,y+h*.472)],z+.125,z+.144,'linen')
            for k in range(3 if mode=='lod0' else 6):
                a=(k+.45)/(3 if mode=='lod0' else 6)
                bar3((p+(q-p)*a,y+h*.43,z+.147),(p-s*w*.13*a,y-h*.32,z+.157),.021,'cream')
    for s in (-1,1):
        cube(x+s*w*.507,y,z+.153,.105,h+.155,.156,'beam')
        cube(x,y+s*h*.505,z+.158,w+.29,.121,.191,'rim')
        if shutters:
            xx=x+s*(w*.5+.29);zz=z+.187
            n=4 if mode!='far' else 2
            for j in range(n):
                cube(xx-.255+(j+.5)*.51/n,y,zz,.51/n-.008,h+.03,.103,
                     ('blue','blueL','blueD','blue')[j])
            for yy in (y-h*.314,y+h*.303):
                cube(xx,yy,zz+.061,.54,.093,.052,'blueD')
                cube(xx-s*.218,yy,zz+.10,.20,.061,.034,'iron')
    cube(x,y,z+.168,.059,h-.096,.06,'rim')
    cube(x,y+.01,z+.167,w-.066,.068,.062,'rim')
    cube(x,y-h*.55,z+.208,w+.34,.13,.325,'beam')
def stave_barrel(x,y,z,mode):
    n=14 if mode=='master' else 10 if mode=='lod0' else 7
    def shape(h,r):return [(x+r*cos(2*pi*k/n),y+h,z+r*sin(2*pi*k/n)) for k in range(n)]
    for i,(h,r,H,R) in enumerate([(0,.376,.13,.43),(.13,.43,.44,.487),(.44,.487,.83,.457),(.83,.457,.925,.405)]):
        a=shape(h,r);b=shape(H,R)
        for k in range(n):
            l=(k+1)%n
            quad(a[k],a[l],b[l],b[k],['beam','door','rim','bag'][k%4])
    for h,r in [(.138,.446),(.779,.463),(.913,.428)]:
        cylinder(x,y+h,z,r,n,.086,'iron','Y',r-.043)
    cylinder(x,y+.875,z,.396,n,.053,'beam','Y')
def clothes(x0,x1,y,z,mode):
    for u in (x0,x1): 
        cube(u,y-.870,z-.04,.14,2.08,.15,'beam')
        bar3((u,y-.199,z-.044),(u,y+.09,z+.28),.08,'rim')
    def line(x):return y-.13*sin(pi*(x-x0)/(x1-x0))
    u=x0
    for j in range(8):
        v=x0+(x1-x0)*(j+1)/8
        bar3((u,line(u),z+.20),(v,line(v),z+.20),.027,'dark');u=v
    for l,r,h,k in [(x0+.19,x0+.93,1.03,'cream'),(x0+1.03,x0+1.50,.60,'linen'),(x0+1.72,x1-.15,.71,'blueL')]:
        jn=9 if mode=='master' else 5 if mode=='lod0' else 2
        for j in range(jn):
            a=l+(r-l)*j/jn;b=l+(r-l)*(j+1)/jn
            za=z+.213+.083*sin(j*pi*.83); zb=z+.213+.083*sin((j+1)*pi*.83)
            q=(a,line(a),za);w=(b,line(b),zb)
            e=(b+.017,line(b)-h,zb+.057);t=(a+.017,line(a)-h,za+.057)
            quad(q,w,e,t,k);quad(w,q,t,e,k)
            if l==x0+.19 and mode!='far':
                for f in (.835,.915):
                    yy=lambda p,q,t:p+(q-p)*t
                    quad((a+.013,yy(q[1],t[1],f),yy(za,t[2],f)+.008),(b+.013,yy(w[1],e[1],f),yy(zb,e[2],f)+.008),
                        (b+.014,yy(w[1],e[1],f+.027),yy(zb,e[2],f+.027)+.008),(a+.014,yy(q[1],t[1],f+.027),yy(za,t[2],f+.027)+.008),'blueL')
        for u in (l+.07,r-.07):cube(u,line(u)+.025,z+.215,.055,.12,.052,'beam')

def build(mode):
    verts.clear();faces.clear();mids.clear()
    near=mode!='far';master=mode=='master'
    # Ground contact and the small two-stage stone stoop. No walkable indoor rooms.
    cube(0,.03,-.04,12.88,.06,9.12,'stone')
    cube(-3.065,.302,-.36,6.10,.61,7.83,'slate')
    cube(4.191,.302,-.44,4.18,.61,7.54,'slate')
    cube(1.029,.301,-.849,2.148,.61,6.75,'slate')
    cube(-3.06,2.01,-.371,6.07,3.01,7.82,'plaster')
    g=[(-6.095,3.473),(-6.095,3.878),(-3.20,7.458),(-.036,3.818),(-.036,3.473)]
    plate(g,-4.25,3.535,'plaster')
    # Side wing with damp limewash and a lowered wood bay open only from the front.
    plate([(-.101,.555),(5.063,.555),(5.063,2.974),(-.101,4.16)],-4.25,2.625,'plaster')
    plate([(2.05,2.465),(5.13,2.37),(5.13,2.974),(2.05,3.63)],2.60,3.21,'plaster')
    cube(3.582,1.401,3.065,3.066,1.68,.37,'plaster')
    cube(5.652,1.14,-.246,1.31,1.88,4.90,'dark')
    cube(6.278,1.243,2.046,.22,2.112,2.88,'dark')
    cube(5.64,1.403,1.15,1.24,2.21,.174,'beam')
    # Frame the main gable and the right-hand entry. The front leaves a covered pocket.
    for z in (-4.262,3.577):
        cube(-3.065,.635,z,6.12,.24,.222,'beam')
        cube(-3.053,3.126,z,6.12,.197,.255,'beam')
        cube(-3.064,4.049,z,6.14,.15,.165,'dark')
        for u in (-5.982,-.160):cube(u,2.344,z,.236,3.63,.278,'dark')
        for u in (-4.492,-1.905):cube(u,4.16,z,.13,1.88,.158,'beam')
        for x,y,U,Y in [(-6.007,3.852,-3.2,7.446),(-3.2,7.446,-.121,3.855),
                (-5.81,3.23,-4.98,4.66),(-1.259,4.60,-.29,3.24),
                (-5.82,1.603,-4.855,3.02),(-.195,1.673,-1.38,3.02),
                (-3.193,5.72,-3.192,7.29),(-4.248,5.79,-2.111,5.79)]:
            bar3((x,y,z),(U,Y,z),.159,'beam')
    for x in (-6.103,-.035):
        cube(x,1.771,-.41,.182,2.26,.218,'beam')
        cube(x,3.127,-.45,.175,.219,7.72,'dark')
        cube(x,.610,-.43,.193,.167,7.74,'beam')
    for x in (.033,2.104,5.09,6.31):
        h=3.49 if x<2.2 else 2.58 if x<5.2 else 2.08
        cube(x,(.36+h)*.5,3.177,.22,h-.36,.235,'beam')
        if near:bar3((x,h-.58,3.19),(x-.42,h-.10,3.19),.114,'rim')
    for x in (.018,2.090):
        cube(x,.425,4.121,.355,.34,.377,'limestone')
        cube(x,1.896,4.121,.219,2.74,.234,'beam')
        if near:
            bar3((x,2.74,4.126),(x+(.43 if x<1 else -.43),3.17,4.126),.118,'beam')
            bar3((x,2.75,4.12),(x,3.29,3.59),.117,'beam')
    cube(1.052,3.27,4.131,2.386,.202,.213,'beam')
    cube(1.006,.123,3.685,2.42,.246,1.69,'limestone')
    cube(1.006,.069,4.64,2.65,.138,.465,'stone')
    if near:
        for j in range(5):
            cube(-.014+j*.512,.242,4.42,.48,.085,.240,['mauve','slate','limestone'][j%3])
        rubble(-5.96,-.152,3.552,.081,.616,mode,7)
        rubble(2.10,5.06,3.258,.082,.617,mode,17)
        rubble(-4.22,3.25,6.281,.079,.581,mode,43,True)
        rubble(-6.05,6.19,-4.272,.076,.621,mode,49)
        # Limewash has thinned over hand-laid stone on two exposed lower corners.
        for x,y,v,k in [(-5.59,.822,.19,'mauve'),(-5.69,1.042,.163,'limestone'),
                         (-5.83,1.247,.115,'stone'),(-.43,.827,.14,'stone'),
                         (-.51,1.032,.175,'limestone'),(-4.92,.789,.13,'mauve')]:
            zz=3.555
            plate([(x-v,y),(x-v*.72,y-v*.54),(x+v*.66,y-v*.44),
                   (x+v,y+v*.02),(x+v*.58,y+v*.57),(x-v*.32,y+v*.64)],zz,zz+.009,k)

    cube(.93,1.388,2.658,1.445,2.449,.169,'dark')
    for j in range(8 if mode=='master' else 6 if near else 4):
        n=8 if mode=='master' else 6 if near else 4
        cube(.293+(j+.5)*1.274/n,1.371,2.760,1.274/n-.009,2.249,.075,
             'door' if j%3!=1 else 'rim')
    for u in (.252,1.618):cube(u,1.405,2.798,.151,2.515,.228,'rim')
    for y in (2.65,.248):cube(.934,y,2.803,1.55,.145,.228,'beam')
    for y in (.52,2.20):
        cube(.629,y,2.817,.53,.072,.052,'iron')
        if near:
            for j in range(3):cylinder(.45+j*.165,y,2.863,.019,6,.026,'brass','Z')
    ring(1.302,1.255,2.841,.071,.045,'iron',9)
    blue_window(-3.148,1.84,3.572,1.26,1.26,mode)
    blue_window(-3.148,4.79,3.557,1.12,1.13,mode)
    blue_window(3.084,1.904,3.241,.61,.80,mode,False)
    blue_window(-3.115,1.97,-4.299,.92,1.09,mode,False)
    # Large roof surfaces are custom red-brown shingle courses, with distinct roof pitches.
    shingled((-6.37,3.694),(-3.204,7.571),-4.47,3.987,mode,91)
    shingled((-3.204,7.571),(.98,3.694),-4.47,3.987,mode,121)
    shingled((-.82,4.361),(5.566,2.991),-4.49,3.723,mode,152)
    shingled((-.114,3.941),(2.247,3.421),2.80,4.451,mode,184)
    shingled((4.91,3.132),(6.548,2.473),-4.36,3.704,mode,202)
    bar3((-3.204,7.548,-4.56),(-3.204,7.548,4.04),.157,'roofD')
    # Flower trough, rain barrel, washing line and split logs are the house tell.
    cube(-3.148,4.034,3.935,1.525,.233,.381,'terracotta')
    cube(-3.148,4.157,3.942,1.62,.098,.448,'rim')
    if near:
        cube(-3.144,4.211,3.941,1.41,.026,.31,'soil')
        rng=random.Random(174)
        for i in range(27 if master else 15):
            x=-3.78+rng.random()*1.31;z=3.83+rng.random()*.30
            u=rng.uniform(.046,.098);h=rng.uniform(.106,.28); a=rng.uniform(-.132,.131)
            bar3((x,4.19,z),(x+a,4.19+h,z+.025),.027,'leafD')
            for j in range(3):
                sgn=-1 if j%2 else 1;y=4.23+h*(j+.5)/4
                quad((x,y,z),(x+sgn*u*.31,y+.059,z+.036),(x+sgn*u,y+.088,z+.021),(x+sgn*u*.43,y+.013,z+.069),'leafL')
            if i%4!=3:cylinder(x+a,4.20+h,z+.027,u*.57,6,.029,'flower' if i%3 else 'blossom','Y')
    stave_barrel(2.79,.083,3.687,mode)
    for a,b in [((2.79,3.33,3.621),(5.46,2.782,3.623)),
               ((2.79,3.33,3.621),(2.64,3.081,3.593)),((2.64,3.081,3.593),(2.66,1.27,3.587)),
               ((2.66,1.27,3.587),(2.79,1.022,3.707))]:
        bar3(a,b,.118,'iron')
    clothes(3.471,5.082,2.179,3.521,mode)
    cube(5.68,.261,3.060,1.237,.151,1.19,'beam')
    cube(5.68,1.03,3.059,1.237,.15,1.19,'rim')
    rng=random.Random(222)
    for base in (.356,1.123):
        for j in range(3 if master else 2):
            for i in range(5 if near else 3):
                x=5.169+.226*i+(.053 if j%2 else 0);y=base+j*.221
                rr=rng.uniform(.086,.115)
                cylinder(x,y+.109,3.394,rr,6 if near else 5,.54,'dark','Z')
                cylinder(x,y+.109,3.667,rr*.91,6 if near else 5,.016,'shade','Z')
    cube(.378,2.423,2.994,.18,.292,.194,'amber')
    cube(.378,2.572,2.981,.239,.056,.221,'iron')
    cube(.378,2.270,2.981,.225,.065,.226,'iron')
    if near:
        for x in (.292,.467):
            for z in (2.887,3.086):cube(x,2.422,z,.024,.32,.028,'iron')
        bar3((.378,2.595,2.990),(.378,2.731,2.990),.035,'iron')
        bar3((.378,2.731,2.990),(.378,2.731,2.75),.035,'iron')
    me=bpy.data.meshes.new('North Street Home geometry '+mode)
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
    ob=bpy.data.objects.new('Pioneer_North_Street_Home_'+mode,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'northhome-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('northhome.glb' if level=='lod0' else 'northhome-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'northhome.glb'))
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
    bpy.ops.object.camera_add(location=(8.1,-27.5,9.15));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=15.95;aim(cam,(-.06,-.31,3.55))
    s.render.engine='CYCLES';s.cycles.samples=90;s.cycles.adaptive_threshold=.019;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'northhome-render.png');bpy.ops.render.render(write_still=True)
