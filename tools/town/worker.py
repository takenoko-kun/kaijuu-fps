"""Market Lane Home, based on its individual GPT Image reference.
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
 'brick':('#c0ac93',.96,0,'limeBrick'),'chimney':('#985d46',.95,0,'brick'),
 'darkBrick':('#765244',.96,0,'brick'),'stone':('#86796a',.98,0,'stone'),'darkStone':('#73695d',.98,0,'stone'),
 'step':('#a49680',.98,0,'stone'),'sill':('#a89a83',.98,0,'stone'),'roof':('#52584a',.96,0,'roof'),
 'cedar':('#5e6052',.96,0,'roof'),'moss':('#667052',.97,0,'roof'),'shale':('#565e56',.96,0,'roof'),
 'frame':('#65523a',.95,0,'wood'),'trim':('#877156',.96,0,'wood'),'shutter':('#586b53',.96,0,'wood'),
 'ochre':('#a98042',.95,0,'wood'),'ochreShade':('#8b6937',.95,0,'wood'),'iron':('#504a3c',.88,.31,'metal'),
 'glass':('#58533f',.49,.13,'plain'),'warmGlass':('#8e6746',.51,.15,'plain'),'warm':('#edaa61',.68,0,'glow'),
 'basket':('#987045',.98,0,'basket'),'rope':('#9e845d',.97,0,'canvas'),'planter':('#7a654c',.98,0,'wood'),
 'soil':('#665542',.99,0,'soil'),'produceA':('#a07842',.97,0,'plain'),'produceB':('#804f34',.97,0,'plain'),
 'sage':('#7d8a54',.98,0,'canvas'),'leaf':('#608443',.98,0,'canvas'),'leafShade':('#485d3d',.99,0,'canvas'),
 'lavender':('#9488a1',.97,0,'plain'),'flower':('#bec39e',.97,0,'plain')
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
    S=128; rng=random.Random('Pioneer Market Lane Home '+k);px=array('f')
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

def panel(top,bottom,mat):
    n=len(top)
    mesh(top+bottom,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
def win(x,y,z,w,h,sg,sh,detail,amber=False):
    cube(x,y,z,w+.19,h+.19,.20,'frame')
    cube(x,y,z+.114*sg,w,h,.065,'warmGlass' if amber else 'glass')
    for a in [-.245,.245]:
        cube(x,y+h*a,z+.157*sg,w,.057,.065,'frame')
    for b in [-.30,0,.30]:
        cube(x+w*b,y,z+.158*sg,.053,h,.068,'frame')
    cube(x,y-h/2-.095,z+.112*sg,w+.31,.155,.335,'sill')
    if sh:
        for k in [-1,1]:
            w1=w*.353
            cube(x+k*(w/2+w1*.51+.101),y,z+.08*sg,w1,h+.042,.109,'shutter')
            if detail:
                for yy in [-.32,.30]:
                    cube(x+k*(w/2+w1*.51+.101),y+h*yy,z+.158*sg,w1,.072,.075,'trim')
                bar3((x+k*(w/2+w1*.12+.1),y-.302*h,z+.165*sg),(x+k*(w/2+w1*.89+.1),y+.299*h,z+.165*sg),.050,'shutter')
def stones(x0,x1,z,y,dep,rows,n,mix,seed):
    rr=random.Random(seed);w=(x1-x0)/n
    for j in range(rows):
      for i in range(n):
        x=x0+(i+.5)*w+rr.uniform(-.022,.022)
        cube(x,y+j*.219+rr.uniform(-.014,.014),z,w-.019,rr.uniform(.181,.213),dep+rr.uniform(-.019,.025),mix[(i+3*j)%len(mix)])
def shingledRoof(mode,orient,curves,pieces,seed):
    rnd=random.Random(seed);hi=mode=='master';det=mode!='far'
    # orient='x': pitch changes along x (high front gable); orient='z': lower cross roof.
    def pt(u,y,v):return (u,y,v) if orient=='x' else (v,y,u)
    for k,((a,b),(c,d)) in enumerate(zip(curves,curves[1:])):
        def py(t):return b+(d-b)*(t-a)/(c-a)
        for v0,v1 in pieces:
            surface([pt(a,py(a),v0),pt(c,py(c),v0),pt(c,py(c),v1),pt(a,py(a),v1)],.132,'roof')
            bar3(pt(a,py(a)-.04,v0),pt(c,py(c)-.04,v0),.153,'frame')
            bar3(pt(a,py(a)-.056,v1),pt(c,py(c)-.056,v1),.143,'trim')
            if not det:continue
            nu=(15 if hi else 7) if orient=='x' else (12 if hi else 6)
            nv=max(5,int((v1-v0)*(4.1 if hi else 1.60)))
            for i in range(nu):
                x=a+(c-a)*i/nu;y=a+(c-a)*(i+1)/nu
                for j in range(nv):
                    v=v0+((j+.25*(i%2))*(v1-v0)/nv)
                    vv=min(v1,v0+((j+.965+.25*(i%2))*(v1-v0)/nv))
                    if vv<=v:continue
                    if orient=='z' and v<-.46:continue
                    lift=.022+rnd.uniform(.0,.027);shape=['roof','cedar','roof','moss','shale','roof']
                    # Modest variation in surface colour, rather than striped roofs.
                    surface([pt(x,py(x)+lift,v),pt(y,py(y)+lift*.51,v),pt(y,py(y)+lift*.51,vv),pt(x,py(x)+lift,vv)],.016,shape[(j+3*i+k+rnd.randrange(5))%len(shape)])
            if hi:
                for j in range(nv):cube(*(pt(a,py(a)+.056,v0+(j+.5)*(v1-v0)/nv)),.045,.03,.045,'iron')
def basket(x,z,base,r,h,mode,contents=False):
    n=18 if mode=='master' else 11 if mode=='lod0' else 7
    pts=[(x+r*k*cos(2*pi*i/n),base+y,z+r*k*sin(2*pi*i/n)) for k,y in [(.65,.02),(.78,h*.11),(1,h*.76),(.98,h),(.81,h-.036),(.71,h*.23)] for i in range(n)]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(5*n,6*n))]
    faces.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(5) for i in range(n))
    mesh(pts,faces,'basket')
    rr=random.Random(round(x*200))
    if contents and mode!='far':
        for i in range(15 if mode=='master' else 6):
            rad=r*rr.uniform(.19,.55);a=rr.uniform(0,2*pi)
            cylinder(x+rad*cos(a),base+.92*h+rr.uniform(0,.02),z+rad*sin(a),r*.151,6,r*.22,'produceA' if i%3 else 'produceB')
    if mode!='far':
        cylinder(x,base+h,z,r*1.032,n,.064,'rope','Y',r*.869)
    if mode=='master':
        for i in range(1,5):
            cylinder(x,base+h*(.14+i*.142),z,r*(.735+i*.051),n,.021,'rope','Y',r*(.714+i*.049))
def leaves(x,y,z,s,rr,big=False):
    for i in range(7 if big else 4):
        angle=i*1.91+rr.uniform(-.37,.37)
        u=cos(angle)*s;v=sin(angle)*s
        t=1.5 if big else 1.0
        k=rr.uniform(.65,1.1)
        p=[(x,y,z),(x+.46*u-.23*v,y+s*.72*k,z+.46*v+.23*u),
           (x+u*t,y+s*.51*k,z+v*t),(x+.46*u+.24*v,y+s*.71*k,z+.46*v-.24*u),
           (x+.48*u,y+s*.91*k,z+.48*v)]
        mesh(p,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],['leaf','leafShade','sage'][i%3])
def herbs(x,y,z,mode,seed):
    rr=random.Random(seed);hi=mode=='master'
    bar3((x,y+.19,z),(x,y-.035,z),.025,'rope')
    for j in range(12 if hi else 6):
        ang=rr.uniform(0,2*pi);dx=rr.uniform(.028,.106)*cos(ang);dz=rr.uniform(.024,.10)*sin(ang);L=rr.uniform(.21,.44)
        bar3((x,y,z),(x+dx,y-L,z+dz),.015,'leafShade')
        for k in range(3 if hi else 2):
            l=y-L+(.042+k*.054)
            mesh([(x+dx*.72,l+.049,z+dz*.83),(x+dx*1.25+.021,l-.038,z+dz*1.19+.02),(x+dx*.88-.028,l-.044,z+dz*.89-.028)],[(0,1,2)],'lavender' if seed==2 and k==1 else 'sage')
def lantern(x,y,z,det,n):
    bar3((x-.11,y+.47,z-.35),(x,y+.47,z),.04,'iron')
    cylinder(x,y+.365,z,.188,n,.07,'iron')
    cylinder(x,y+.121,z,.124,n,.396,'warm')
    cylinder(x,y-.084,z,.143,n,.056,'iron')
    if det:
        for i in range(6):
            a=i*2*pi/6
            bar3((x+.133*cos(a),y-.06,z+.133*sin(a)),(x+.135*cos(a),y+.335,z+.135*sin(a)),.025,'iron')
def build(mode):
    global verts,faces,mids
    verts=[];faces=[];mids=[]
    hi=mode=='master';det=mode!='far'
    # Left unit is steep-gabled; the low kitchen crosses it at the back,
    # leaving the entrance recessed between the two masonry masses.
    cube(-3.714,2.47,-.53,6.52,4.95,8.35,'brick')
    cube(-3.714,.34,-.53,6.60,.72,8.43,'stone')
    cube(3.12,2.03,-.69,7.29,4.01,8.10,'brick')
    cube(3.12,.29,-.68,7.36,.63,8.17,'stone')
    cube(4.81,1.79,2.945,4.15,3.54,1.54,'brick')
    cube(4.81,.34,2.962,4.21,.66,1.56,'stone')
    cube(4.81,3.758,3.604,4.15,.42,.211,'brick')
    mesh([(6.86,3.98,-4.72),(6.86,3.98,3.67),(6.86,5.72,-.24)],[(0,1,2)],'brick')
    for v in [-4.72,3.67]:
        bar3((6.87,3.97,v),(6.87,5.741,-.24),.218,'frame')
    bar3((6.87,3.98,-.24),(6.87,5.70,-.24),.135,'trim')
    # Green shingles on the upright gable, with real bracing.
    profile=[(-6.925,4.46),(-3.685,8.595),(-.50,4.46)]
    plate(profile,-4.75,3.68,'shutter')
    for v in [-4.77,3.707]:
        for [u0,y0],[u1,y1] in zip(profile,profile[1:]):
            bar3((u0,y0,v),(u1,y1,v),.22,'frame')
        cube(-3.71,4.51,v,6.56,.234,.24,'frame')
        cube(-3.685,7.42,v,.201,2.02,.206,'trim')
    for u in [-4.51,-3.03]:
        win(u,5.884,3.72,.865,1.23,1,False,det,True)
    # Open porch is home access only, and the locked ochre door remains a door.
    cube(.85,1.574,3.440,1.463,2.638,.201,'frame')
    cube(.85,1.586,3.553,1.268,2.531,.09,'ochre')
    for y in [.439,1.343,2.568]:
        cube(.85,y,3.623,1.24,.123,.077,'ochreShade')
    for u in [.315,1.38]:
        cube(u,1.561,3.616,.105,2.37,.043,'ochreShade')
    cylinder(1.29,1.32,3.674,.059,9 if det else 6,.074,'iron','Z')
    for u in [.23,1.48]:
        cube(u,1.493,3.645,.024,2.28,.052,'trim')
    win(-3.67,2.37,3.682,1.65,1.54,1,True,det)
    win(4.823,2.237,3.727,1.78,1.48,1,True,det)
    for z in [-2.95,-.33,1.94]:
        if z==-.33 and not det:continue
        cube(-6.991,2.40,z,.204,1.52,1.08,'frame')
        cube(-7.104,2.40,z,.061,1.262,.885,'glass')
        cube(-7.158,2.40,z,.06,1.29,.062,'frame')
        cube(-7.16,2.41,z,.065,.064,.912,'frame')
        cube(-7.11,1.651,z,.361,.123,1.18,'sill')
    win(4.08,2.14,-4.756,1.16,1.37,-1,False,det)
    # Courtyard paths are built on stone rather than painted over empty space.
    cube(.906,.103,5.313,2.145,.190,.543,'step')
    cube(.981,.084,5.659,2.45,.077,.352,'sill')
    cube(.971,.154,5.126,2.54,.208,.62,'sill')
    cube(1.021,.147,4.233,3.54,.295,1.475,'step')
    for u in [-.645,2.66]:
        cube(u,.271,4.782,.46,.52,.465,'sill')
        cube(u,1.857,4.782,.251,2.720,.252,'frame')
        bar3((u,2.35,4.782),(u,3.192,4.078),.15,'trim')
        bar3((u,2.477,4.782),(u+(.54 if u<0 else -.54),3.164,4.792),.133,'trim')
    cube(1,3.24,4.782,3.645,.183,.232,'trim')
    shingledRoof(mode,'x',[(-7.30,4.51),(-3.68,8.79),(-.145,4.515)],[(-5.02,3.884)],12)
    shingledRoof(mode,'z',[(-4.96,3.951),(-.24,5.84),(3.74,4.009)],[(-1.05,7.125)],16)
    surface([(-1.02,3.97,3.36),(3.08,3.97,3.36),(3.08,3.22,5.40),(-1.02,3.22,5.40)],.113,'roof')
    if det:
        n=25 if hi else 11
        for i in range(n):
            a=-1.02+i*4.10/n;b=a+4.03/n
            for j in range(4 if hi else 2):
                jn=4 if hi else 2;v=3.36+j*2.04/jn;w=v+2.02/jn
                surface([(a,3.995-(v-3.36)*.367,v),(b,3.995-(v-3.36)*.367,v),
                 (b,3.99-(w-3.36)*.367,w),(a,3.99-(w-3.36)*.367,w)],.023,'cedar' if (i+j)%3 else 'moss')
    cube(-3.69,8.791,-.60,.238,.091,8.58,'shale')
    cube(3.09,5.839,-.24,7.99,.114,.244,'moss')
    cube(1.03,3.164,5.389,4.13,.132,.157,'frame')
    # A real brick chimney sits on the kitchen roof with a roof flashing plinth.
    cube(4.55,5.226,-.734,1.232,1.08,1.188,'stone')
    cube(4.55,6.265,-.734,.995,2.42,.972,'chimney')
    cube(4.55,7.468,-.734,1.20,.17,1.177,'darkBrick')
    for u in [4.25,4.86]:cube(u,7.61,-.734,.134,.19,.604,'iron')
    cube(4.55,7.745,-.734,.878,.098,.846,'iron')
    if det:
        for z in [-.251,-1.217]:
            stones(4.051,5.046,z,5.59,.035,8 if hi else 5,4 if hi else 3,['chimney','chimney','darkBrick'],13)
        for u in [-6.51,-.58,6.68]:
            v=3.745
            bar3((u,3.84,v),(u,.34,v+.155),.076,'iron')
            bar3((u,.34,v+.155),(u,.14,v+.31),.079,'iron')
        stones(-6.90,-.49,3.665,.17,.19,2,15 if hi else 9,['stone','sill','stone','darkStone'],14)
        stones(2.76,6.873,3.766,.167,.174,2,12 if hi else 6,['stone','darkStone','sill'],18)
    lantern(1.85,2.41,4.012,det,12 if hi else 8)
    for i in range(3 if det else 1):herbs(2.05+i*.255,3.03,4.83,mode,i)
    basket(2.11,4.177,.295,.232,.405,mode,True)
    basket(1.72,4.273,.295,.166,.231,mode,True)
    basket(2.36,4.23,.295,.175,.312,mode,False)
    if det:
        # Boxed flowers and herb foliage reside completely within the property.
        rr=random.Random(56)
        cube(-3.67,1.399,3.947,1.83,.33,.465,'planter')
        for u in [-4.46,-2.91]:
            bar3((u,1.084,3.8),(u,1.33,4.12),.089,'frame')
        for i in range(14 if hi else 7):
            x=-4.47+i*(1.60/(13 if hi else 6))
            leaves(x,1.54,3.997,.15,rr)
            for j in range(2 if hi else 1):
                cylinder(x+rr.uniform(-.064,.067),1.69+rr.uniform(-.045,.06),4.023,.032,5,.038,'lavender' if i%3 else 'flower')
    # Small raised kitchen plot. Veggies match the household, not market stock.
    x=4.788;z=4.680;w=3.53;dp=1.56
    cube(x,.132,z,w,.257,dp,'soil')
    for u in [x-w/2,x+w/2]:
        cube(u,.176,z,.129,.314,dp+.14,'planter')
        for v in [z-dp/2,z+dp/2]:
            cube(u,.258,v,.141,.464,.153,'frame')
    for v in [z-dp/2,z+dp/2]:
        cube(x,.176,v,w,.303,.127,'planter')
    rr=random.Random(44)
    for k,u in enumerate([3.39,4.28,5.16,5.97]):
        for v in [4.164,4.677,5.161] if det else [4.28,4.88]:
            leaves(u+rr.uniform(-.055,.066),.265,v,.224+.014*k,rr,k>1)
        if det and k==0:
            for v in [4.02,5.25]:bar3((u,.30,v),(u+.35,1.22,z),.046,'trim')
            bar3((u+.35,1.22,z),(u+.94,1.25,z),.044,'trim')
    me=bpy.data.meshes.new('Market Lane Home | cross-gable, porch and kitchen garden')
    me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Metre finish mapping');ids={}
    for k in dict.fromkeys(mids):ids[k]=len(me.materials);me.materials.append(MAT[k])
    for i,p in enumerate(me.polygons):
        k=mids[i];p.material_index=ids[k];nx,ny,nz=map(abs,p.normal)
        for j in p.loop_indices:
            x,y,z=me.vertices[me.loops[j].vertex_index].co
            a,b=(x,y) if nz>.63 or k in ('roof','cedar','moss','shale') else (y,z) if nx>ny else (x,z)
            q=1.68 if k in ('brick','chimney','basket','soil') else 2.75 if k in ('stone','sill','darkStone','step') else 2.61
            uv.data[j].uv=(a/q,b/q)
    me.calc_loop_triangles()
    o=bpy.data.objects.new('Pioneer_Market_Lane_Home_'+mode,me)
    bpy.context.collection.objects.link(o)
    return o,len(me.loop_triangles)

def select(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
summary={}
for level in ('master','lod0','far'):
    ob,n=build(level);select(ob);summary[level]=n;print(level,n,flush=True)
    if level=='master':bpy.ops.wm.save_as_mainfile(filepath=str(dest/'worker-master.blend'))
    else:bpy.ops.export_scene.gltf(filepath=str(dest/('worker.glb' if level=='lod0' else 'worker-lod1.glb')),export_format='GLB',use_selection=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=90)
    bpy.data.objects.remove(ob,do_unlink=True)
(dest/'triangle-counts.json').write_text(json.dumps(summary,indent=2)+'\n')
if '--render' in sys.argv:
    def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.import_scene.gltf(filepath=str(dest/'worker.glb'))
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
    bpy.ops.object.camera_add(location=(-13,-29,13.1));cam=bpy.context.object
    s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=19.92;aim(cam,(.04,-.15,3.81))
    s.render.engine='CYCLES';s.cycles.samples=80;s.cycles.adaptive_threshold=.020;s.cycles.use_denoising=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x=1220;s.render.resolution_y=854;s.render.resolution_percentage=100
    s.render.filepath=str(dest/'worker-render.png');bpy.ops.render.render(write_still=True)
