"""Pioneer tailor storefront, based on its individual GPT Image reference.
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
 'plaster':('#bbaa93',.96,0,'plaster'),'stone':('#857d6c',.98,0,'stone'),
 'wood':('#634936',.96,0,'wood'),'teal':('#3b5651',.92,0,'wood'),'tealLight':('#516f67',.91,0,'wood'),
 'iron':('#403b35',.88,.32,'metal'),'brass':('#c6a06a',.68,.54,'metal'),'brassDark':('#a47d50',.77,.48,'metal'),
 'copper':('#957461',.83,.27,'roof'),'copperShade':('#806159',.91,.32,'roof'),
 'roof':('#4e5760',.93,0,'clay'),'slate':('#595b5c',.94,0,'clay'),'slateBlue':('#545e6c',.95,0,'clay'),
 'glass':('#3c4b4d',.44,.14,'plain'),'lining':('#b9a07c',.96,0,'canvas'),
 'wool':('#a3855c',.98,0,'canvas'),'linen':('#cebc9d',.97,0,'canvas'),
 'cap':('#9b7853',.95,0,'wood'),'suede':('#716050',.96,0,'canvas'),
 'indigo':('#444e66',.96,0,'canvas'),'indigoDark':('#353d4f',.97,0,'canvas'),'wine':('#805255',.96,0,'canvas'),
 'weave':('#907a61',.97,0,'weave'),'awning':('#6c3e46',.97,0,'canvas')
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
    S=128; rng=random.Random('Pioneer Tailor Shop '+k);px=array('f')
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
        if kind=='weave':
            r=abs((a*4+b*6)%1-.5)+abs((a*4-b*6)%1-.5)
            n+=.063*cos(a*104*pi)*cos(b*141*pi)-.35*(r>.64)+.17*(r<.15)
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

def plank(x0,x1,z0,y0,z1,y1,t,m):
    surface([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],t,m)
def crossRoof(m,u0,y0,u1,y1,z0,z1,t):
    surface([(u0,y0,z0),(u1,y1,z0),(u1,y1,z1),(u0,y0,z1)],t,m)
def panel(poly,y0,y1,mat):
    n=len(poly)
    mesh([(x,y,z) for y in (y0,y1) for x,z in poly],
      [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
def side(x,c,y,m,z):
    cube(x,y,z,.123,1.62,1.27,'teal')
    cube(x+c*.076,y,z,.041,1.38,1.06,m)
    cube(x+c*.110,y,z,.074,1.43,.059,'teal')
    for a in (-.40,.39):
        cube(x+c*.110,y+a,z,.073,.049,1.083,'teal')
    cube(x+c*.087,y-.804,z,.238,.12,1.36,'wood')
def dress(x,z,base,mode,cloak):
    detail=mode!='far';high=mode=='master'; n=20 if high else 10 if detail else 7
    cols=['indigo','indigo','wine','wine','wool','wool','linen'] if cloak else ['suede','suede','wine','suede','suede','lining','lining']
    specs=[(.10,.48,.275),(.27,.46,.25),(.73,.32,.218),(1.01,.36,.25),(1.27,.43,.248),(1.52,.50,.216),(1.648,.224,.156),(1.71,.151,.115)]
    q=[]
    for i,(h,r,d) in enumerate(specs):
      for j in range(n):
        a=2*pi*j/n;v=h;rr=r
        if cloak:
            fold=(.021 if i>4 else .068)*sin(4*a+.61*i)+.023*sin(7*a)
            rr+=fold;s=d+fold
            if i<3:
                rr+=.26*(1-i*.25);s+=.048
                v+=.12*sin(2*a+.3)+.065*cos(3*a)*(i==0)
        else:s=d+.014*sin(3*a)
        q.append((x+rr*cos(a)+.045*h,v+base,z+s*sin(a)))
    mesh(q,[tuple(range(n-1,-1,-1))]+[tuple(range(n*7,n*8))],cols[-1])
    for row in range(7):
        for j in range(n):
            k=(j+1)%n
            cloth=cols[row]
            if cloak and 1<=row<=4:cloth=['indigo','indigo','indigoDark','weave','weave','indigo'][(j+(row==1))%6]
            if not cloak and row>1 and j==n//4:cloth='lining'
            mesh(q,[(row*n+j,row*n+k,(row+1)*n+k,(row+1)*n+j)],cloth)
    cylinder(x+.078,base+1.773,z,.135,n,.178,'linen')
    cylinder(x+.078,base+1.884,z,.118,n,.065,'cap')
    cylinder(x+.078,base+1.925,z,.076,9 if detail else 6,.061,'brass')
    cylinder(x,base-.292,z,.043,9 if detail else 5,.55,'wood')
    for i in range(3):
        a=i*2*pi/3
        bar3((x,base-.53,z),(x+.32*cos(a),base-.54,z+.32*sin(a)),.082,'wood')
    if detail:
        if cloak:
            cylinder(x+.078,base+1.48,z+.273,.103,11 if high else 7,.059,'brass','Z',.061)
            bar3((x-.29,base+1.51,z+.171),(x+.04,base+1.483,z+.29),.052,'wool')
            bar3((x+.39,base+1.51,z+.16),(x+.04,base+1.483,z+.29),.052,'wool')
        else:
            for k in range(5):
                h=base+.46+k*.207
                v=z+( .277 if k<1 else .238 if k<4 else .251)
                cylinder(x+.025,h,v,.026,7 if high else 5,.025,'brass','Z')
            for sn in [-1,1]:
                for i in range(3):
                    a=x+sn*(.21+.02*i)
                    bar3((a,base+.53+i*.04,z+.225),(a+sn*.115,base+.55+i*.036,z+.194),.018,'lining')

BAY=[(-6.69,2.80),(-6.69,3.76),(-6.08,4.55),(-2.12,4.55),(-1.54,3.81),(-1.54,2.80)]
def display(mode):
    high=mode=='master';detail=mode!='far'
    panel(BAY,-.052,.64,'stone')
    panel(BAY,.62,.87,'teal')
    panel(BAY,.85,.99,'wood')
    panel(BAY,3.83,3.96,'teal')
    pivot=(-4.12,4.46,3.274)
    for i,(a,b) in enumerate(zip(BAY,BAY[1:])):
        u,v=a;x,z=b
        if i in (0,4):continue
        cen=((u+x)*.5,(v+z)*.5);L=math.hypot(x-u,z-v)
        yaw=math.atan2(z-v,x-u)
        bar3((u,1.20,v),(x,1.20,z),.185,'teal')
        bar3((u,3.185,v),(x,3.185,z),.114,'teal')
        bar3((u,3.83,v),(x,3.83,z),.173,'teal')
        if detail:
            for j in range(2 if i==2 else 1):
                a1=(j+1)/(3 if i==2 else 2)
                bar3((u+(x-u)*a1,3.159,v+(z-v)*a1),(u+(x-u)*a1,3.87,v+(z-v)*a1),.073,'teal')
        mesh([(u,.928,v),(x,.928,z),(x,1.205,z),(u,1.205,v)],[(0,1,2,3)],'teal')
    for u,v in BAY:cube(u,2.215,v,.19,3.31,.188,'teal')
    if detail:
        for u in [-6.1,-2.11]:cube(u,.474,4.54,.225,.80,.23,'teal')
    ring=[(u,3.955,v) for u,v in BAY]
    for i in range(len(ring)):
        j=(i+1)%len(ring)
        mesh([ring[i],ring[j],pivot],[(0,1,2)],'copper' if i%2==0 else 'copperShade')
        if detail:bar3(ring[i],pivot,.042,'brassDark')
        bar3(ring[i],ring[j],.09,'teal')
    # The display uses open sashes rather than oversized mirror-like panes.
    dress(-5.15,3.90,1.50,mode,False)
    dress(-3.13,3.88,1.49,mode,True)

def clothAwning(mode):
    high=mode=='master';detail=mode!='far'
    x0,x1=1.66,6.40;zc=3.39
    w=x1-x0; n=60 if high else 40 if detail else 15
    p=[]
    for j in range(4):
        for i in range(n+1):
            f=i/n;u=x0+f*w;wave=abs(sin(f*10*pi))
            y=[4.14,3.86,3.52,3.375][j]
            zz=[3.04,3.70,4.29,4.305][j]
            if j>=2:y-=(.016 if j==2 else .115)*wave
            p.append((u,y,zz))
    mesh(p,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(3) for i in range(n)],'awning')
    for u in [x0+.055,x1-.055]:
        bar3((u,3.06,3.10),(u,3.56,4.27),.086,'wood')
        bar3((u,4.137,3.04),(u,3.52,4.28),.052,'iron')
    bar3((x0,3.52,4.27),(x1,3.52,4.27),.067,'wood')
    if detail:
        for i in range(n):
            q=3*(n+1)+i
            if high or i%2==0:bar3(p[q],p[q+1],.017,'lining')

def rolledFabric(x,y,z,r,d,m,mode):
    n=14 if mode=='master' else 9 if mode=='lod0' else 6
    cylinder(x,y,z,r,n,d,m,'X')
    cylinder(x+d/2+.014,y,z,r*.66,n,.028,'linen','X',r*.36)
    if mode=='master':cylinder(x+d/2+.030,y,z,r*.90,n,.011,'lining','X',r*.84)
def frontGable(mode):
    high=mode=='master';detail=mode!='far'
    Y=4.87;peak=7.65;z0=-.978;z1=4.33
    for u0,u1,h0,h1 in [(-2.30,.02,Y,peak),(.02,2.34,peak,Y)]:
        def h(u):return h0+(h1-h0)*(u-u0)/(u1-u0)
        def yAt(u,v):return h(u)-.62*max(0,1-(v-z0)/3.04)
        def valley(a,b,z,Z,thick,mat,lift=0):
            surface([(a,yAt(a,z)+lift,z),(b,yAt(b,z)+lift,z),
                     (b,yAt(b,Z)+lift,Z),(a,yAt(a,Z)+lift,Z)],thick,mat)
        for B,C in zip((z0,2.062),(2.062,z1)):
            valley(u0,u1,B,C,.138,'roof')
        if detail:
            for j in range(10 if high else 6):
                n=(10 if high else 6);a=u0+j*(u1-u0)/n
                b=a+(u1-u0)/n*.965
                for k in range(9 if high else 4):
                    nn=(9 if high else 4);z=z0+(k+((j%2)*.21))*(z1-z0)/nn
                    if z>=z1-.019:continue
                    valley(a,b,z,min(z1,z+(z1-z0)/nn*.98),.025,['slate','roof','roof','slateBlue'][(j+2*k)%4],.027)
        for z in (4.29,4.38):
            bar3((u0,h0-.08,z),(u1,h1-.07,z),.167,'teal')
    y1=6.18;y2=7.395
    mesh([(-2.02,4.827,4.187),(2.062,4.827,4.187),(.02,y2,4.187)],[(0,1,2)],'plaster')
    # Three inset lights in the central gable, with diagonal tie beams above them.
    for x in [-1.23,.02,1.27]:
        ww=1.11
        cube(x,4.965,4.20,ww,1.39,.126,'teal')
        cube(x,4.963,4.27,ww-.15,1.21,.042,'glass')
        for j in [-.26,.26]:
            cube(x+j,4.967,4.304,.053,1.23,.059,'teal')
        for j in [-.27,.23]:
            cube(x,4.965+j,4.308,ww-.10,.056,.067,'teal')
    cube(.02,5.725,4.23,3.58,.17,.156,'teal')
    cube(.02,6.43,4.23,.17,1.90,.18,'teal')
    for sn in [-1,1]:
        bar3((.02,5.80,4.24),(.02+sn*1.31,6.09,4.245),.15,'teal')
    cube(.02,4.234,4.20,4.00,.179,.28,'teal')
    for u in [-1.93,1.95]:cube(u,4.76,4.205,.22,1.22,.178,'teal')

def tailoringShears(mode):
    detail=mode!='far';s=4.70
    # Large clothing shears as the trade sign. Distinct finger loops, tapering points and hinge.
    for i,(ax,bx) in enumerate([(-.66,.702),(.65,-.65)]):
        za=s+(i*.035)
        cylinder(ax,4.90,za,.264,22 if mode=='master' else 13 if detail else 9,.077,'brass','Z',.194)
        bar3((ax*.83,4.72,za),(0,4.37,za),.118,'brassDark')
        x1=bx*.45
        k=[(-.13,4.455),( .124,4.403),(x1+(.117 if bx>0 else .012),4.00),(bx,3.75),(x1-.105,4.016)]
        plate(k,za-.048,za+.044,'brass' if i==0 else 'brassDark')
    cylinder(0,4.368,4.794,.096,12 if detail else 8,.104,'brass','Z')
    bar3((-.92,5.235,4.648),(.92,5.235,4.648),.107,'brassDark')
    for u in [-.66,.65]:
       bar3((u,5.25,4.636),(u,5.146,4.728),.044,'brass')
       bar3((u,5.25,4.63),(u,5.25,4.270),.062,'iron')

def mainRoof(mode):
    high=mode=='master';detail=mode!='far'
    planes=[(-5.17,4.80,-.97,7.06),(-.97,7.06,3.88,4.80)]
    for side,(z,y,z2,y2) in enumerate(planes):
        plank(( -7.09),7.09,z,y,z2,y2,.15,'roof')
        if detail:
            n=34 if high else 17;nr=12 if high else 8
            for j in range(nr):
                a=j/nr;b=(j+.92)/nr
                for i in range(n):
                    if side==1 and 2.3>abs(-7.03+(i+.5)*14.06/n):continue
                    x=-7.04+(i+.23*(j%2))*14.09/n
                    x2=min(7.07,x+14.09/n*.975)
                    if x2<=x:continue
                    t=(i+2*j)%7
                    plank(x,x2,z+(z2-z)*a,y+(y2-y)*a+.026,z+(z2-z)*b,y+(y2-y)*b+.029,.022,'slate' if t<=1 else 'slateBlue' if t==4 else 'roof')
        for x in [-7.09,7.09]:
            bar3((x,y-.062,z),(x,y2-.069,z2),.153,'wood')
    cube(0,7.066,-.97,14.13,.103,.286,'roof')
    for u in [-6.80,6.80]:
        mesh([(u,4.62,-4.79),(u,4.62,3.11),(u,7.00,-.97)],[(0,1,2)],'plaster')
        for sn in (-1,1):
            d=3.11 if sn>0 else -4.79
            bar3((u,4.62,d),(u,7.011,-.97),.18,'wood')
        bar3((u,4.58,-.97),(u,6.98,-.97),.14,'teal')
    for x in [i*1.34 for i in range(-5,6)]:
        if abs(x)>.85:
            bar3((x,4.518,3.163),(x,4.71,3.84),.155,'wood')
    bar3((-6.87,4.734,3.89),(6.85,4.734,3.89),.105,'copperShade')
    if detail:
        bar3((6.54,4.722,3.88),(6.58,4.58,3.35),.107,'copper')
        bar3((6.58,4.61,3.35),(6.58,.264,3.35),.108,'copperShade')
        bar3((6.58,.276,3.35),(6.60,.191,3.58),.108,'copper')
        for y in [.45,1.88,3.3,4.49]:cube(6.58,y,3.344,.166,.082,.156,'copper')

def build(mode):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    detail=mode!='far';high=mode=='master'
    # Structural masses follow walkable porch and actual cutout dimensions.
    cube(0,2.37,-1.998,13.61,4.70,5.64,'plaster')
    cube(-4.118,2.33,1.85,5.366,4.63,2.35,'plaster')
    cube(4.123,2.33,1.85,5.353,4.63,2.35,'plaster')
    for x in [-6.738,6.738]:
        cube(x,.305,-.912,.225,.642,7.89,'stone')
        cube(x,4.63,-.912,.181,.24,8.0,'wood')
        for z in [-4.769,.644,3.006]:cube(x,2.56,z,.222,4.204,.191,'wood')
        for z in [-3.34,-.57,1.91]:side(x+(1 if x>0 else -1)*.119,1 if x>0 else -1,2.06,'glass',z)
    cube(0,.31,-4.805,13.65,.651,.277,'stone')
    cube(0,4.64,-4.803,13.65,.222,.207,'wood')
    for u in [-4.78,.02,4.42]:
        cube(u,2.125,-4.85,1.20,1.60,.22,'teal')
        cube(u,2.126,-4.987,.99,1.38,.048,'glass')
        cube(u,2.126,-5.016,.069,1.4,.055,'teal')
        cube(u,2.126,-5.017,1.01,.064,.054,'teal')
    for x in [-1.429,1.447]:
        cube(x,2.21,2.62,.23,4.33,.29,'teal')
        bar3((x,3.10,3.0),(x+(.46 if x<0 else -.46),3.58,3.005),.14,'teal')
        for z in [1.14,2.67]:cube(x,2.08,z,.12,3.94,.17,'wood')
    cube(.01,4.117,2.40,3.078,1.141,3.31,'plaster') # ceiling and gable base above the recessed entrance
    cube(.01,3.665,2.90,3.078,.23,.191,'teal')
    cube(0,.074,3.284,2.78,.12,4.907,'stone')
    cube(0,.036,5.62,2.92,.072,.46,'stone')
    # The rear-bound door is a real door facade, not a collidable empty threshold.
    cube(.063,1.49,.844,1.184,2.54,.153,'wood')
    cube(.063,1.47,.941,1.037,2.37,.073,'teal')
    for y in [.47,1.151,2.18]:cube(.063,y,.997,.887,.113,.051,'tealLight')
    cylinder(.41,1.37,1.016,.056,10 if detail else 6,.082,'brass','Z')
    if detail:
        for j in range(12 if high else 5):
            u=-1.25+j*2.5/(11 if high else 4)
            bar3((u,.133,3.04),(u+.01,.133,5.69),.015,'wood')
        for i in range(5 if high else 3):
            x=-1.25;z=1.50+i*.237;j=i%3
            bar3((x,2.77,z),(x-.10,2.64,z),.037,'brassDark')
            mesh([(x,2.59,z-.084),(x,2.59,z+.074),(x-.09,1.92+.14*j,z+.091),(x-.032,1.94+.12*j,z-.078)],[(0,1,2,3)],['wool','linen','wine'][i%3])
    # Window openings are physically recessed in front of the main wall.
    cube(4.101,.519,3.233,5.27,1.05,.435,'plaster')
    cube(4.108,.25,3.469,5.33,.45,.13,'stone')
    cube(4.101,1.126,3.466,5.24,.159,.309,'teal')
    cube(4.109,3.679,3.428,5.20,.187,.248,'teal')
    for u in [1.55,3.92,6.60]:
        cube(u,2.45,3.252,.177,2.66,.220,'teal')
        cube(u,4.15,3.125,.226,1.02,.245,'wood')
    cube(4.095,3.165,3.410,5.06,.099,.155,'teal')
    for u in [2.69,5.16]:cube(u,3.433,3.39,.059,.54,.071,'teal')
    cube(5.12,1.461,3.36,1.83,.172,.65,'wood')
    for u in [4.38,5.89]:cube(u,1.28,3.35,.125,.35,.601,'teal')
    cube(2.75,1.389,3.392,1.77,.159,.641,'wood')
    for u in [2.16,3.34]:cube(u,1.270,3.355,.139,.22,.502,'teal')
    for j in range(4):
        y=1.557+j*.223
        rolledFabric(2.75,y,3.39,.099+(j%2)*.014,1.45-j*.14,['linen','wine','indigo','wool'][j],mode)
    if detail:
        for j in range(5):
            p=2.32+j*.232
            # Leaning textile sample rolls; ends are separately coloured in the master.
            bar3((p,1.761,3.290),(p-.35,2.75+(j%2)*.14,3.015),.169,['indigo','wool','wine','linen','lining'][j])
        for j in range(5 if high else 3):
            cube(5.50,1.56+j*.055,3.34,.78-.065*j,.060,.45-.030*j,['wool','wine','linen','indigo','lining'][j])
        if high:
            for j in range(12):
                cube(4.46+j*.052,1.559,3.541,.013,.018,.025,'brassDark')
    display(mode);clothAwning(mode);mainRoof(mode);frontGable(mode);tailoringShears(mode)
    me=bpy.data.meshes.new('Tailor | display bay, covered entry and awning')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Panel and textile grain');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k];nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.67 or k in ('roof','slate','slateBlue','awning','copper','copperShade') else (y,z) if nx>ny else (x,z)
            q=3.12 if k=='plaster' else 1.51 if k in ('weave','lining','suede','linen','wool','indigo') else 2.45
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_Tailor_'+mode,me)
    bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'tailor-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('tailor.glb' if level=='lod0' else 'tailor-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'tailor.glb'))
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
    bpy.ops.object.camera_add(location=(14,-31,12.65));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=19.32;aim(cam,(.04,.22,3.66))
    s.render.engine='CYCLES';s.cycles.samples=80;s.cycles.adaptive_threshold=.020;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'tailor-render.png');bpy.ops.render.render(write_still=True)
