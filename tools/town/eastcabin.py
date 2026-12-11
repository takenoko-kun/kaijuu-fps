"""Northeast Cabin: GPT Image reference, embedded PBR and three levels.
GLB uses +Z front, Y up, metres and ground-centre origin.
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
    S=128; rng=random.Random('Pioneer Northeast Cabin '+k);px=array('f')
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
 'stone':('#797469',.99,0,'stone'),'chalk':('#908b78',.99,0,'stone'),
 'limestone':('#a8977c',.97,0,'stone'),'mauve':('#84766b',.98,0,'stone'),
 'flint':('#625e53',.99,0,'stone'),'mortar':('#998970',.99,0,'plaster'),
 'roof':('#555352',.96,0,'roof'),'roofD':('#494645',.98,0,'roof'),
 'roofL':('#646058',.94,0,'roof'),'moss':('#5f6341',.99,0,'roof'),
 'green':('#657053',.97,0,'wood'),'greenD':('#495141',.97,0,'wood'),
 'greenL':('#767d61',.97,0,'wood'),'leafD':('#4f5b36',.96,0,'plain'),
 'leafL':('#877f54',.97,0,'plain'),'glass':('#483b2e',.46,.15,'plain'),'glassWarm':('#65513a',.55,.11,'plain'),
 'ochre':('#a97740',.95,0,'clay'),'glaze':('#827e6f',.9,0,'clay')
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
# The house consists of four separate hipped roof planes. The shingle courses
# taper into the hips instead of hanging past them; caps hide the end grain.
def roof_face(base_l,base_r,top_l,top_r,mode,seed):
    a,b,c,d=map(Vector,(base_l,base_r,top_l,top_r))
    surface([a,b,d,c],.19,'roofD')
    rng=random.Random(seed)
    rows=round(((c+d-a-b)*.5).length/({'master':.30,'lod0':.44,'far':.89}[mode]))
    for row in range(rows):
        t=row/rows; T=min(1,(row+.99)/rows)
        l=a.lerp(c,t);r=b.lerp(d,t); L=a.lerp(c,T);R=b.lerp(d,T)
        n=max(1,round((r-l).length/({'master':.33,'lod0':.63,'far':1.40}[mode])))
        edges=[0]+[(j+rng.uniform(-.17,.17))/n for j in range(1,n)]+[1]
        for u,v in zip(edges,edges[1:]):
            off=min(.002,(v-u)*.06)
            p=l.lerp(r,u+off); q=l.lerp(r,v-off)
            B=L.lerp(R,v-off); A=L.lerp(R,u+off)
            moss=max(0,sin(seed*.8+.61*row+u*32)*cos(11*u-.38*row))
            green_patch=moss>.65 and rng.random()<.55
            k=rng.choices(('roofD','roof','roofL'),(13,71,16))[0]
            oy=rng.uniform(.002,.025)
            p.y+=.051+oy;q.y+=.051+oy;A.y+=.027;B.y+=.027
            quad(p,q,B,A,k)
            if mode!='far' and green_patch:
                # Irregular moss fringe along the wet edge, not a green tile.
                s=rng.uniform(.03,.34);e=rng.uniform(.66,.98)
                def at(u,v):
                    point=p.lerp(q,u).lerp(A.lerp(B,u),v)
                    point.y+=.007
                    return point
                poly=[at(s,.08),at(e,.06),at(e+.008,.20),at(e-.094,.23),
                      at(e-.12,.43),at(s+.21,.28),at(s+.13,.53),at(s+.05,.34)]
                mesh(poly,[(0,1,2,3,4,5,6,7)],'moss')
            if mode!='far':
                quad(p-Vector((0,.027,0)),q-Vector((0,.027,0)),q,p,'roofD')

def hip(mode):
    A=(-6.10,3.51,3.46);B=(6.10,3.51,3.46)
    C=(6.10,3.51,-4.57);D=(-6.10,3.51,-4.57)
    L=(-3.46,5.39,-.56);R=(3.48,5.39,-.56)
    for i,(a,b,c,d) in enumerate([(A,B,L,R),(B,C,R,R),(C,D,R,L),(D,A,L,L)]):
        roof_face(a,b,c,d,mode,81+23*i)
        bar3((a[0],a[1]-.155,a[2]),(b[0],b[1]-.155,b[2]),.178,'beam')
        if mode!='far':
            n=round((Vector(a)-Vector(b)).length/.70)
            for j in range(n):
                q=Vector(a).lerp(Vector(b),(j+.49)/n)
                cube(q.x*.977,q.y-.255,(q.z+.55)*.946-.55,.17,.151,.24,'rim',0)
    for a,b in [(A,L),(D,L),(B,R),(C,R),(L,R)]:
        bar3((a[0],a[1]+.034,a[2]),(b[0],b[1]+.034,b[2]),.138,'roof')
    # Fieldstone chimney, visible well to the left of the ridge.
    cube(-4.39,4.79,-2.13,.82,2.04,.87,'mortar')
    if mode!='far':
        for row in range(5 if mode=='lod0' else 8):
            n=5 if mode=='lod0' else 8
            y=4.14+(row+.5)*1.65/n
            for s in (-1,1):
                cube(-4.40,y,-2.13+s*.45,.88,1.50/n,.102,('stone','flint','limestone','mauve')[(row+s)%4])
                cube(-4.40+s*.418,y,-2.13,.102,1.50/n,.851,('flint','limestone','mauve','stone')[(row+s)%4])
    cube(-4.39,5.776,-2.13,1.03,.159,1.03,'flint')
    for x in (-4.76,-4.01):
        cube(x,5.929,-2.13,.181,.151,.642,'stone')
    cube(-4.39,6.03,-2.13,1.01,.144,.815,'chalk')

def fieldstone(u0,u1,y0,y1,depth,face,mode,seed):
    if mode=='far':
        return
    rng=random.Random(seed)
    aspect=.49 if mode=='lod0' else .33
    rows=max(1,round((y1-y0)/aspect)); h=(y1-y0)/rows
    for row in range(rows):
        u=u0
        while u<u1-.035:
            size=min(u1-u,rng.uniform(.68,1.44)*h*(1.38 if mode=='lod0' else 1.50))
            x0=u+.018;x1=u+size-.015;u+=size
            if (x1-x0)<.085:
                continue
            y=y0+row*h+.015
            Y=y0+(row+1)*h-.017
            w=x1-x0
            a=rng.uniform(.13,.33)*w;b=rng.uniform(.57,.84)*w
            t=h*rng.uniform(.10,.26)
            p=[(x0+a,y+rng.uniform(-.018,.032)),(x0+b,y+rng.uniform(-.016,.026)),(x1,y+t),
               (x1-rng.uniform(.00,.066),Y-t),(x0+b,Y+rng.uniform(-.031,.010)),
               (x0+a,Y+rng.uniform(-.029,.009)),(x0,Y-t),(x0+rng.uniform(.00,.058),y+t)]
            protrude=rng.uniform(.045,.093)
            def pos(a,b,d):
                if face=='front':return a,b,depth+d
                if face=='back':return a,b,depth-d
                return depth+(d if face=='right' else -d),b,a
            pts=[pos(x,y,.015) for x,y in p]+[pos(x0+w*rng.uniform(.44,.63),(y+Y)*.5,protrude)]
            color=rng.choices(('stone','flint','limestone','mauve','chalk'),(42,12,14,19,13))[0]
            mesh(pts,[(j,(j+1)%8,8) for j in range(8)],color)

def window(x,y,z,w,h,mode,shutters):
    cube(x,y,z+.023,w+.12,h+.13,.16,'dark')
    cube(x,y,z+.112,w,h,.040,'glass')
    if mode!='far':
        for j in (-1,0,1):
            cube(x+j*w/3,y-.253*h,z+.138,w/3-.048,h*.45,.019,'glassWarm')
    for s in (-1,1):
        cube(x+s*w*.50,y,z+.161,.115,h+.20,.15,'beam')
        cube(x,y+s*h*.50,z+.165,w+.30,.125,.19,'rim')
        if shutters:
            xx=x+s*(w*.5+.39)
            n={'master':6,'lod0':5,'far':2}[mode]
            for i in range(n):
                cube(xx+((i+.5)/n-.5)*.58,y,z+.193,.58/n-.008,h+.02,.10,('green','greenL','greenD')[i%3])
            for off in (-.32,.32):
                cube(xx,y+h*off,z+.251,.59,.082,.043,'rim')
    for a in (-1,1):
        cube(x+a*w/6,y,z+.152,.049,h-.12,.052,'rim')
    cube(x,y,z+.153,w-.085,.052,.047,'rim')
    cube(x,y-h*.545,z+.203,w+.44,.145,.366,'limestone')

def crock(x,y,z,r,h,mode,k):
    n={'master':14,'lod0':9,'far':6}[mode]
    rings=[(.00,.54),(.11,.80),(.38,1),(.66,.91),(.83,.69),(.96,.65),(1.,.72),(1.,.58),(.88,.53)]
    def pt(a,b,i):return x+r*b*cos(2*pi*i/n),y+h*a,z+r*b*sin(2*pi*i/n)
    for i,((a,b),(c,d)) in enumerate(zip(rings,rings[1:])):
        for j in range(n):
            quad(pt(a,b,j),pt(a,b,j+1),pt(c,d,j+1),pt(c,d,j),'dark' if i==7 else k)
    cylinder(x,y+.865*h,z,r*.54,n,.025,'dark')

def herbs(x,y,z,mode,seed,up=True):
    if mode=='far':
        return
    rng=random.Random(seed);sign=1 if up else -1
    count=12 if mode=='master' else 7
    for i in range(count):
        dx=rng.uniform(-.19,.19);dz=rng.uniform(-.10,.14); h=rng.uniform(.14,.35)*sign
        a=(x+dx*.26,y,z+dz*.25); b=(x+dx,y+h,z+dz)
        bar3(a,b,.017,'dark' if i%3==0 else 'leafD')
        for j in (1,2,3):
            t=j*.22;xx=x+dx*t;yy=y+h*t;zz=z+dz*t
            s=-1 if (i+j)%2==0 else 1
            quad((xx,yy,zz),(xx+s*.045,yy+.025*sign,zz+.023),
                 (xx+s*.095,yy+.076*sign,zz+.029),(xx+s*.040,yy+.016*sign,zz-.014),
                 'leafL' if (i+j)%3 else 'leafD')

def build(mode):
    verts.clear();faces.clear();mids.clear()
    near=mode!='far'
    cube(0,.140,-.56,12.01,.28,7.82,'mortar')
    cube(0,1.756,-.56,11.59,3.22,7.51,'mortar')
    for face,dep in [('front',3.199),('back',-4.318),('left',-5.796),('right',5.796)]:
        length=(-5.76,5.76) if face in ('front','back') else (-4.285,3.17)
        fieldstone(*length,.025,.313,dep,face,mode,104+9*len(face))
        spans=[(*length,.31,3.31)]
        if face=='front':
            # Keep the plaster joint pattern clear of the fitted door and lights.
            spans=[(-5.76,-4.3,.31,3.31),(-4.3,-1.7,.31,1.08),(-4.3,-1.7,2.83,3.31),
                   (-1.7,.37,.31,3.31),(.37,2.22,2.88,3.31),(2.22,3.553,.31,3.31),
                   (3.553,5.12,.31,1.24),(3.553,5.12,2.56,3.31),(5.12,5.76,.31,3.31)]
        for j,(l,r,b,t) in enumerate(spans):
            fieldstone(l,r,b,t,dep,face,mode,140+j*18+21*len(face))
    for x in (-5.71,5.71):
        cube(x,3.30,-.56,.185,.22,7.61,'beam')
        for z in (-4.286,3.178):
            cube(x,1.766,z,.252,3.14,.256,'rim')
    for z in (-4.31,3.208):
        cube(0,3.294,z,11.61,.234,.237,'beam')
    hip(mode)
    window(-2.995,1.970,3.215,1.40,1.42,mode,True)
    window(4.337,1.913,3.215,1.15,1.22,mode,False)
    # Short canopy and two-tier stone stoop, no new door or room interaction.
    dl,dr=.37,2.21
    cube(1.28,1.606,3.284,1.87,2.56,.142,'dark')
    n={'master':10,'lod0':8,'far':4}[mode]
    for j in range(n):
        cube(dl+(j+.5)*(dr-dl)/n,1.585,3.377,(dr-dl)/n-.009,2.43,.084,
             ('green','greenL','green','greenD')[j%4])
    for x in (dl-.062,dr+.058):
        cube(x,1.579,3.431,.176,2.68,.242,'rim')
    cube(1.28,2.897,3.433,2.08,.191,.224,'beam')
    cube(1.28,.31,3.438,1.86,.092,.234,'beam')
    for y in (.510,2.539):cube(1.28,y,3.433,1.79,.104,.052,'greenD')
    ring(1.88,1.37,3.47,.061,.043,'iron',8)
    cube(1.27,.088,4.78,3.16,.176,.51,'limestone')
    cube(1.27,.161,4.01,3.06,.322,1.65,'limestone')
    if near:
        for j in range(7 if mode=='master' else 5):
            n=7 if mode=='master' else 5
            x=-.27+(j+.5)*3.08/n
            cube(x,.158,4.79,3.08/n-.022,.049,.483,('stone','limestone','chalk')[j%3])
            cube(x,.309,4.453,3.08/n-.021,.043,.708,('limestone','chalk','stone')[j%3])
    for x,s in [(-.122,1),(2.651,-1)]:
        cube(x,.454,4.187,.437,.263,.46,'stone')
        cube(x,1.838,4.187,.224,2.523,.242,'rim')
        bar3((x,2.449,4.179),(x+s*.503,3.00,4.179),.115,'beam')
        bar3((x,2.568,4.177),(x,3.084,3.491),.123,'beam')
    cube(1.27,3.071,4.181,3.057,.163,.229,'beam')
    roof_face((-.338,3.203,4.47),(2.873,3.203,4.47),
              (-.338,3.554,3.11),(2.873,3.554,3.11),mode,233)
    # Low enclosure, herb rack and pots sit off to one side of the approach.
    cube(4.467,.485,3.77,2.47,.97,.419,'mortar')
    fieldstone(3.25,5.69,.04,.91,3.995,'front',mode,317)
    for i in range(5):
        cube(3.34+i*.56,.963,3.77,.537,.12,.52,('stone','chalk','limestone')[i%3])
    cube(3.075,2.53,3.343,.944,.129,.145,'beam')
    for j in range(3):
        x=2.791+j*.29
        cube(x,2.435,3.446,.061,.170,.048,'dark')
        herbs(x,2.397,3.48,mode,417+j,False)
    crock(-3.37,1.178,3.441,.194,.261,mode,'terracotta')
    herbs(-3.37,1.418,3.44,mode,441)
    for x,z,r,h,k in [(4.409,4.188,.347,.800,'ochre'),(5.261,4.205,.325,.608,'terracotta'),
                       (4.866,4.51,.254,.457,'glaze')]:
        crock(x,.010,z,r,h,mode,k)
    me=bpy.data.meshes.new('Northeast Cabin geometry '+mode)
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
    ob=bpy.data.objects.new('Pioneer_Northeast_Cabin_'+mode,me);bpy.context.collection.objects.link(ob)
    return ob,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'eastcabin-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('eastcabin.glb' if level=='lod0' else 'eastcabin-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'eastcabin.glb'))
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
    bpy.ops.object.camera_add(location=(-10.6,-27.5,8.00));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=16.50;aim(cam,(.14,-.03,2.82))
    s.render.engine='CYCLES';s.cycles.samples=52;s.cycles.adaptive_threshold=.019;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'eastcabin-render.png');bpy.ops.render.render(write_still=True)
