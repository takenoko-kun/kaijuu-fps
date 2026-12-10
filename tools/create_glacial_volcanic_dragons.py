#!/usr/bin/env python3
"""Two colossus-scale dragons with independently skinned wings and exact LOD timelines."""
import json
import math
from pathlib import Path
import random
import struct
import sys

from create_city_desert_bosses import Bench
from create_forest_creatures import leg_angles
from create_grassland_boss import TAU, add, sub, mul, mix, unit, rotate, inv, axisq, qmul, soften, png
from create_otherworld_creatures import crystal
from create_snow_creatures import weight_attr


def maps(ice):
    n=320; rng=random.Random(26180 if ice else 27260)
    hs=[]; rgb=[]; masks=[]
    for y in range(n):
        row=[]; colors=[]; molten=[]
        for x in range(n):
            a=x/n*TAU;b=y/n*TAU
            warp=2.15*math.sin(a+3*b)+.38*math.sin(9*a-7*b)
            veins=math.sin((21 if ice else 12)*a+(15 if ice else 17)*b+warp)
            seam=math.exp(-abs(veins)*(22 if ice else 17))
            patch=math.cos(4*a+b+1.3*math.sin(b))*math.sin(9*b-2*a)
            facets=.10*math.cos(2.6*warp-9*a-5*b)
            grit=(rng.random()-.5)*(.14 if ice else .22)
            h=.57+.116*patch+facets+grit-.328*seam
            v=145+118*h
            row.append(h)
            active=max(0,math.cos(4*a+6*b)+.29*math.sin(6*a-4*b))
            l=min(1,seam**1.12*active*.93)
            molten.append((int(240*l),int(57*l),int(13*l)))
            if ice: colors.append((v-16-14*patch,v+4-9*seam,v+22+14*patch))
            else: colors.append((v+33*seam+11*patch,v-15*seam+6*patch,v-17-36*seam))
        hs.append(row);rgb.append(colors);masks.append(molten)
    def c(v):return round(max(0,min(255,v)))
    def base(x,y):return tuple(c(v) for v in rgb[y][x])
    def normal(x,y):
        v=unit(((hs[y][(x-1)%n]-hs[y][(x+1)%n])*1.4,(hs[(y-1)%n][x]-hs[(y+1)%n][x])*1.4,1))
        return tuple(c((t+1)*127.5) for t in v)
    def rough(x,y):
        h=hs[y][x];return 255,c((222 if ice else 241)-53*h),c(162+70*h)
    return [png(n,f) for f in (base,normal,rough)] + ([] if ice else [png(n,lambda x,y:masks[y][x])])


def membrane(g,root,side,records,rays,div,mat,cold):
    """Bend the film along each wrist–knuckle–tip path, with identical cross-panel seam weights."""
    p=[]; uv=[]; idx=[]; colors=[]; ids=[]; weights=[]
    wrist=records[0][1]
    for strip,((i1,i2),(j1,j2)) in enumerate(zip(rays,rays[1:])):
        n0=len(p)
        for k in range(div+1):
            v=k/div
            for j in range(div+1):
                u=j/div
                # The rear edge is scalloped, but the membrane perimeter is bonded at every joint.
                notch=(.08 if strip==0 else .24 if cold else .33)*(math.sin(math.pi*u)**2)*v**3
                v0=v*(1-notch)
                blend=2*v0 if v0<.5 else 2*(v0-.5)
                if v0<.5:
                    a0,a1,b0,b1=0,i1,0,j1
                else:
                    a0,a1,b0,b1=i1,i2,j1,j2
                jnts=(a0,a1,b0,b1)
                w=((1-u)*(1-blend),(1-u)*blend,u*(1-blend),u*blend)
                q=(0.,0.,0.)
                for n,wt in zip(jnts,w):q=add(q,mul(records[n][1],wt))
                bend=math.sin(math.pi*u)*math.sin(math.pi*v)
                q=add(q,(0,-bend*(.043 if cold else .077),bend*.023))
                idx.append(jnts);weights.append(w);p.append(q);uv.append(((strip+u)/(len(rays)-1),v))
                ve=max(0,1-abs(math.sin(34*v+4.7*u+strip*.63))*8)**2
                border=.23*math.cos(math.pi*2*u)**8
                fade=.73+.20*v+border-.23*ve
                c=(.207,.379,.421) if cold else (.349,.111,.046)
                colors.append(tuple(x*fade for x in c))
        for k in range(div):
            for j in range(div):
                a=n0+k*(div+1)+j;b=a+1;c=a+div+1;d=c+1
                if k==0: ids.extend((b,d,c) if side=='L' else (b,c,d))
                else: ids.extend((a,b,c,b,d,c) if side=='L' else (a,c,b,b,c,d))
    assert wrist==records[0][1]
    nd=g.node(side+'_Wing_Web',(0,0,0),root,'wingL' if side=='L' else 'wingR')
    g.geo(nd,[(p,uv,ids,colors,mat)])
    bind_skin(g,nd,records,idx,weights,side+'_Wing_Dermis')


def bind_skin(g,nd,records,idx,weights,name):
    prim=g.data['meshes'][g.data['nodes'][nd]['mesh']]['primitives'][0]
    prim['attributes']['JOINTS_0']=weight_attr(g,idx,joint=True)
    prim['attributes']['WEIGHTS_0']=weight_attr(g,weights)
    jb=[]
    for _,(x,y,z) in records:
        L=g.metres
        jb.extend((1,0,0,0,0,1,0,0,0,0,1,0,-x*L,-y*L,-z*L,1))
    vi=g.view(struct.pack('<'+'f'*len(jb),*jb))
    g.data['accessors'].append(dict(bufferView=vi,componentType=5126,count=len(records),type='MAT4'))
    skins=g.data.setdefault('skins',[])
    g.data['nodes'][nd]['skin']=len(skins)
    skins.append(dict(joints=[a for a,_ in records],inverseBindMatrices=len(g.data['accessors'])-1,name=name))


def sculpt(b,ice):
    g=b.g
    # Painted PBR factors, not a colour swap of the same surfaces.
    scale=(.216,.362,.489) if ice else (.158,.097,.081)
    edge=(.421,.641,.767) if ice else (.266,.136,.093)
    hide=(.127,.218,.334) if ice else (.122,.060,.048)
    talon=(.529,.631,.676) if ice else (.384,.230,.133)
    crystal_col=(.296,.637,.741) if ice else (.233,.121,.116)
    eye=(.247,.669,.901) if ice else (.853,.249,.046)
    core=(.299,.643,.736) if ice else (.723,.183,.035)
    for m,fac,rough in [(b.shell,(.47,.61,.78) if ice else (.186,.138,.128),.67 if ice else .91),
        (b.edge,(.62,.83,.96) if ice else (.32,.177,.116),.59 if ice else .82),
        (b.hide,(.33,.52,.66) if ice else (.16,.104,.086),.91),
        (b.bone,(.63,.69,.76) if ice else (.41,.24,.17),.79),
        (b.eye,(.1,.9,1.) if ice else (1.,.46,.08),.56),
        (b.core,(.2,.77,1.) if ice else (1.,.33,.05),.57)]:
        g.data['materials'][m]['pbrMetallicRoughness'].update(baseColorFactor=[*fac,1],roughnessFactor=rough)
    g.data['materials'][b.eye]['emissiveFactor']=[.038,.35,.53] if ice else [.61,.116,.019]
    g.data['materials'][b.core]['emissiveFactor']=[.042,.27,.40] if ice else [.49,.096,.013]
    membrane_mat=g.material('Pale blue etched translucent scales' if ice else 'Soot and thermally scarred wing hide',.018,.79 if ice else .92)
    g.data['materials'][membrane_mat]['pbrMetallicRoughness']['baseColorFactor'][:3]=(.65,.83,.89) if ice else (.47,.26,.14)
    ember=g.material('Pale crystalline facet' if ice else 'Dull red living fissure',.07,.62 if ice else .82,
                    (.017,.09,.115) if ice else (.23,.029,.006))
    if ice:g.data['materials'][ember]['pbrMetallicRoughness']['baseColorFactor'][:3]=(.44,.78,.94)
    else:
        g.data['textures'].append(dict(source=3))
        mat=g.data['materials'][membrane_mat]
        mat.update(emissiveTexture=dict(index=3),emissiveFactor=(.62,.37,.21))
    root=g.node('Glacial_Sovereign_Root' if ice else 'Caldera_Guardian_Root')
    o=(0,.381 if ice else .358,-.050); mass=g.node('Thorax_Weight',o,root); rump=g.node('Hind_Hinge',(0,-.027,-.268 if ice else -.255),mass)
    cA=(0,.044 if ice else .073,.155); chest=g.node('Chest_Wing_Frame',cA,mass); cw=add(o,cA)
    shell=g.node('Carapace',(0,.061 if ice else .109,-.089),chest,'shell')
    body=[b.tube([(0,-.016,-.439),(0,-.042,-.257),(0,-.031,-.059),(0,.022,.116),(0,.012,.288)],
                 [(.085,.059),(.183,.125),(.212,.135),(.200,.159),(.092,.094)] if ice else
                 [(.114,.103),(.253,.164),(.282,.176),(.265,.190),(.211,.142)],hide,b.hide,1)]
    belly=[]
    for j in range(8 if b.high else 5 if b.near else 3 if not b.far else 1):
        t=j/(7 if b.high else 4 if b.near else 2 if not b.far else 1)
        p0=(0,-.136+.073*t*t,.032+.211*t)
        belly.append(b.slab(p0,(.151+.045*t,.047+.036*t,.054+.021*t),edge if ice else hide,
                           b.edge,j,-1))
    g.geo(mass,body+belly)
    g.geo(rump,[b.tube([(0,.001,.140),(0,.005,.008),(0,-.008,-.132),(0,-.018,-.231)],
       [(.199,.105),(.175,.128),(.121,.092),(.082,.069)] if ice else
       [(.238,.147),(.245,.167),(.197,.140),(.122,.117)],hide,b.hide,1)])
    chest_pieces=[b.tube([(0,-.055,-.180),(0,-.008,-.096),(0,.034,.031),(0,.037,.150),(0,.027,.217)],
                  [(.131,.093),(.164,.121),(.173,.145),(.144,.121),(.086,.072)] if ice else
                  [(.228,.138),(.247,.177),(.269,.195),(.252,.163),(.182,.124)],scale,b.hide,1)]
    if not ice:
        for s in [-1,1]:
            for j in range(5 if b.detail else 3 if not b.far else 2):
                q=(s*(.064+.031*j),-.124+j*.022,.164+j*.003)
                chest_pieces.append(b.tube([q,add(q,(s*.022,-.006,.032)),add(q,(s*.049,.012,.023)),
                   add(q,(s*.071,.039,-.020))],[(.003,.003),(.011,.006),(.008,.007),(.002,.002)],
                   (.553,.146,.035),ember,-1))
    g.geo(chest,chest_pieces)
    plates=[b.tube([(0,-.012,-.457),(0,.016,-.287),(0,.039,-.075),(0,.006,.137),(0,-.006,.260)],
                   [(.064,.042),(.135,.077),(.197,.097),(.194,.098),(.089,.057)] if ice else
                   [(.089,.082),(.216,.118),(.288,.134),(.269,.131),(.178,.103)],scale,b.shell,1)]
    for s in (-1,1):
        for j in range(10 if b.high else 6 if b.near else 4 if not b.far else 2):
            n=10 if b.high else 6 if b.near else 4 if not b.far else 2
            v=j/(n-1)
            x=(.105 if ice else .157)+(.044 if ice else .065)*math.sin(math.pi*v)
            p=(s*x,.032+.018*math.sin(v*TAU),.162-v*.535)
            f=1-.38*v
            plates.append(b.slab(p,((.102 if ice else .139)*f,(.070 if ice else .136)*f,.131*f),edge if ice and j%3==2 else scale,b.shell,j+s,0,-s*.21))
            if b.detail:
                plates.append(b.slab(add(p,(s*.038,-.019,-.023)),(.083*f,.068*f,.105*f),scale,b.edge,j-4,-1,s*.33))
            if (j<5 if b.detail else j in (0,2) if not b.far else j==0):
                end=(s*(.067 if ice else .103),(.207 if ice else .107)*(1-.48*v),-.085-.050*v)
                pt=add(p,(-s*.008,.033,-.022))
                if ice:plates.append(crystal(pt,end,.044 if j%2 else .058,crystal_col,ember,3*j+s,.9,5 if not b.far else 4))
                else:plates.append(b.slab(add(pt,mul(end,.46)),(.082,.101*f,.131*f),scale,b.edge,3*j+s,-1,s*.31))
            if not ice and (b.detail or not b.far and j%2==0):
                q=add(p,(s*.041,.056,-.027))
                plates.append(b.tube([add(q,(-s*.062,.051,.043)),q,add(q,(s*.048,-.044,-.060))],
                        [(.004,.003),(.009,.009),(.002,.003)],(.435,.100,.036),ember,-1))
    if not ice:
        for j in range(10 if b.high else 6 if b.near else 4 if not b.far else 3):
            q=(.018*(-1)**j,.106-.009*j,.128-.078*j)
            d=(.058*(-1)**j,.172-.009*j,-.087)
            plates.append(b.tube([q,add(q,mul(d,.28)),add(q,mul(d,.72)),add(q,d)],
            [(.085,.070),(.077,.064),(.044,.033),(.003,.002)],scale,b.shell,-1 if b.far else 0))
    g.geo(shell,plates)
    c=g.node('Exposed_Core',sub((0,.52,-.10),o),mass,'core')
    g.geo(c,[b.oval((0,.01,0),(.141,.130,.157),core,b.core,1),
             b.oval((0,.062,-.091),(.091,.070,.104),core,b.core,0)])
    # S-shaped, long ice neck; separate flared short lava neck pieces.
    neck=[]; binds=[(chest,cw)]
    start=(0,.053,.133) if ice else (0,.038,.152); nd0=chest
    neck_seg=[(0,.173,.089),(0,.150,.031),(0,.117,-.043),(0,.068,.045)] if ice else [
         (0,.028,.072),(0,.036,.075),(0,.018,.058)]
    widths=[.114,.103,.085,.072,.059] if ice else [.194,.174,.149,.112]
    neck_pos=add(cw,start)
    for i,d in enumerate(neck_seg):
        nd=g.node('Neck_Ring_'+str(i+1),start if i==0 else neck_seg[i-1],nd0)
        r,w=widths[i:i+2]
        parts=[] if ice else [b.link(d,r,w,hide if i%2 else scale,b.hide,1 if b.high else 0)]
        if ice:
            binds.append((nd,neck_pos)); neck_pos=add(neck_pos,d)
        for s in (-1,1):
            for j in range(5 if b.high else 3 if b.near else 2 if not b.far else 1):
                p=add(mul(d,.18+j*.14),(s*r*(.73 if ice else .56),.018,-r*.38))
                parts.append(b.slab(p,(r*(.44 if ice else .60),r*.48,r*.65),scale if j%3 else edge,b.shell,3*i+j,-1 if b.far else 0,-s*.22))
                if ice and (b.high or b.near and j<2 or not b.far and j==0):
                    parts.append(crystal(add(p,(s*.014,.012,-.023)),(s*.047,.027,-.098),r*.30,crystal_col,ember,i*s+j,.86,5))
        g.geo(nd,parts);neck.append(nd);nd0=nd
    h=g.node('Skull_Hinge',neck_seg[-1],neck[-1])
    if ice:
        binds.append((h,neck_pos))
        pos=[xyz for _,xyz in binds];pos[0]=add(cw,(0,-.019,.052))
        geo=b.tube(pos,[(.116,.105),(.116,.104),(.097,.085),(.078,.068),(.066,.058),(.055,.050)],
                   hide,b.hide,1)
        jnts=[]; wg=[]
        for _,v in geo[1]:
            t=min((len(binds)-1)-1e-7,v*(len(binds)-1))
            j=int(t); f=t-j
            jnts.append((j,j+1,0,0));wg.append((1-f,f,0,0))
        nd=g.node('Glacial_Neck_Membrane',(0,0,0),root)
        g.geo(nd,[geo]);bind_skin(g,nd,binds,jnts,wg,'Glacial_Continuous_Neck')
    hp=g.node('Head_Armor',(0,0,0),h,'head')
    jm=g.node('Lower_Jaw',(0,-.044 if ice else -.073,.019),h)
    skull=[b.tube([(0,-.021,-.069),(0,.011,-.006),(0,-.008,.071),(0,-.028,.152 if ice else .132),(0,-.035,.194 if ice else .167)],
             [(.067,.047),(.079,.054),(.063,.046),(.043,.028),(.015,.013)] if ice else
             [(.121,.078),(.162,.109),(.169,.085),(.138,.061),(.105,.046)],hide,b.hide,1)]
    helm=[b.slab((0,.027,.044),(.095,.056,.130) if ice else (.176,.087,.143),scale,b.shell,2,1)]
    jaw=[b.tube([(0,0,-.045),(0,-.013,.008),(0,-.016,.070),(0,-.006,.126)],
             [(.061,.031),(.067,.039),(.049,.028),(.022,.014)] if ice else
             [(.138,.051),(.151,.056),(.133,.042),(.084,.025)],edge if ice else hide,b.hide,1)]
    for s in (-1,1):
        x=.072 if ice else .152
        skull.append(b.oval((x*s,.007,.071),(.014,.012,.022) if ice else (.017,.014,.020),eye,b.eye))
        helm.append(b.slab((s*(x*.76),.029,.075),(.051,.034,.066) if ice else (.081,.053,.113),edge if ice else scale,b.edge,5*s,-1 if b.far else 0))
        horns=[
            ((s*.054,.049,-.045),(s*.095,.141,-.180),(s*.108,.160,-.299)),
            ((s*.077,.027,-.005),(s*.128,.097,-.140),(s*.132,.102,-.222))
        ] if ice else [
            ((s*.132,.057,-.040),(s*.172,.090,-.131),(s*.213,.108,-.206)),
            ((s*.152,.028,.015),(s*.195,.033,-.044),(s*.224,.018,-.103))
        ]
        for j,(p,q,r) in enumerate(horns):
            helm.append(b.tube([p,mix(p,q,.40),q,mix(q,r,.74),r],
               [(.033,.025),(.039,.022),(.025,.018),(.014,.010),(.001,.001)] if ice else
               [(.056,.051),(.061,.049),(.043,.030),(.019,.015),(.002,.002)],
               edge if ice else talon,b.edge if ice else b.bone))
        for j in range(9 if b.high else 5 if b.near else 3 if not b.far else 1):
            p=(s*(.055-.004*j if ice else .147-.006*j),.017,.035+j*.012)
            jaw.append(b.tube([p,add(p,(s*.003,.022,.008)),add(p,(-s*.011,.048 if ice else .052,.018))],
                 [(.013,.011),(.010,.007),(.001,.001)],talon,b.bone,-1))
        if not ice:
            p=(s*.131,.023,.105)
            jaw.append(b.tube([p,add(p,(s*.027,.046,.005)),add(p,(s*.027,.094,-.004)),add(p,(s*.002,.137,-.029))],
                   [(.034,.027),(.032,.023),(.018,.014),(.001,.001)],talon,b.bone))
    g.geo(h,skull);g.geo(hp,helm);g.geo(jm,jaw)
    tail=[]
    seg=[(0,-.057,-.181),(0,-.074,-.157),(0,-.073,-.149),(.009,-.039,-.142),(.020,-.008,-.119),
         (.018,.010,-.107),(.021,.021,-.098),(.028,.024,-.087)] if ice else [
         (0,-.054,-.164),(0,-.051,-.146),(0,-.046,-.136),(.013,-.030,-.119),(.015,-.025,-.100),
         (.019,.008,-.091),(.020,.012,-.083)]
    w=[.103,.088,.077,.063,.051,.041,.027,.014,.002] if ice else [.143,.130,.118,.097,.077,.055,.039,.018]
    parent=rump
    for i,d in enumerate(seg):
        nd=g.node('Tail_Armor_'+str(i+1),(0,-.011,-.154) if i==0 else seg[i-1],parent,'tail' if i==0 else None)
        ra,rb=w[i:i+2];q=mul(d,.41)
        pg=[b.link(d,ra,rb,hide,b.hide,1 if b.high and i<4 else 0)]
        if i<5 or not b.far:
            pg.append(b.slab(add(q,(0,ra*.45,-.017)),(ra*.97,ra*(.65 if ice else 1.08),abs(d[2])*.61),scale,b.shell,i,-1 if b.far else 0))
        if ice and i%3==1 or b.detail:
            v=add(q,(0,ra*.73,-.013))
            if ice:pg.append(crystal(v,(.009*i,.12-i*.009,-.059),ra*.61,crystal_col,ember,i,1,4 if b.far else 5))
            elif i<5:pg.append(b.slab(v,(ra*.71,ra*.71,abs(d[2])*.67),scale,b.edge,i,-1))
        g.geo(nd,pg);tail.append(nd);parent=nd
    wings=[]
    for s,k in [(-1,'L'),(1,'R')]:
        leg_specs=([(.131,.444,.243,.217,.242,.284,.183,.038,.336),
                    (.150,.366,-.219,.224,.205,-.158,.212,.039,-.244)] if ice else
                   [(.211,.459,.219,.308,.236,.214,.310,.045,.310),
                    (.181,.364,-.222,.272,.218,-.160,.279,.044,-.253)])
        for i,(hx,hy,hz,kx,ky,kz,fx,fy,fz) in enumerate(leg_specs):
            H=(s*hx,hy,hz);K=(s*kx,ky,kz);F=(s*fx,fy,fz)
            ra,rb,rc=(.085,.067,.047) if ice else (.142,.101,.074)
            b.leg(mass,o,s,i,H,K,F,(ra,rb,rc),(hide,scale,edge,talon),True)
        shoulder=add(cw,(s*(.145 if ice else .193),.091 if ice else .091,-.008))
        elbow=add(shoulder,(s*(.204 if ice else .212),.200 if ice else .203,-.096 if ice else -.075))
        wrist=add(elbow,(s*(.304 if ice else .247),.076 if ice else .061,.031 if ice else .083))
        A=sub(elbow,shoulder);B=sub(wrist,elbow)
        tag='wingL' if s<0 else 'wingR'
        sh=g.node(k+'_Wing_Shoulder',sub(shoulder,cw),chest,tag)
        el=g.node(k+'_Wing_Elbow',A,sh)
        wr=g.node(k+'_Wing_Wrist',B,el)
        g.geo(sh,[b.link(A,.068 if ice else .093,.039 if ice else .062,scale,b.hide),
                  b.slab(mul(A,.40),(.073,.088,.087) if ice else (.109,.114,.105),edge if ice else scale,b.shell,s)])
        g.geo(el,[b.link(B,.044 if ice else .065,.023 if ice else .039,scale,b.edge)])
        wclaw=b.tube([(0,0,0),(s*.011,.048,.017),(s*.005,.074,.067),(s*.008,.047,.101)],
                      [(.028,.029),(.031,.025),(.025,.016),(.001,.001)],edge if ice else talon,b.bone)
        g.geo(wr,[b.oval((0,0,0),(.057,.051,.050) if ice else (.074,.065,.071),hide,b.hide),wclaw])
        records=[(wr,wrist),(el,elbow),(sh,shoulder)]
        rays=[(1,2)];digits=[]
        specs=[(.649,.066,-.085),(.566,-.048,-.433),(.366,-.124,-.592),(.163,-.193,-.685),(-.046,-.203,-.693)] if ice else [
               (.432,.110,-.026),(.421,.025,-.335),(.256,-.101,-.570),(.032,-.176,-.671)]
        for j,(x,y,z) in enumerate(specs):
            D=(s*x,y,z);mid=mul(D,.52)
            f=g.node(f'{k}_Wing_Finger_{j+1}',(0,0,0),wr)
            m=g.node(f'{k}_Wing_Knuckle_{j+1}',mid,f)
            t=g.node(f'{k}_Wing_Tip_{j+1}',sub(D,mid),m)
            digits.append((f,m))
            g.geo(f,[b.link(mid,(.033 if ice else .047)-.003*j,.018 if ice else .024,edge if ice else hide,b.edge)])
            v=sub(D,mid)
            g.geo(m,[b.tube([(0,0,0),mul(v,.38),mul(v,.74),v],
                 [(.019,.018),(.016,.014),(.010,.009),(.001,.001)] if ice else
                 [(.025,.024),(.022,.016),(.011,.010),(.001,.001)],scale,b.edge)])
            p=add(wrist,mid)
            rays.append((len(records),len(records)+1))
            records.extend(((m,p),(t,add(wrist,D))))
        join=g.node(k+'_Wing_Rear_Anchor',(s*.087,-.016,-.136) if ice else (s*.142,-.022,-.150),chest)
        rr=add(cw,(s*.087,-.016,-.136) if ice else (s*.142,-.022,-.150))
        rays.append((len(records),len(records)));records.append((join,rr))
        div=(31 if ice else 32) if b.high else (10 if ice else 11) if b.near else (5 if ice else 6) if not b.far else 2
        membrane(g,root,k,records,rays,div,membrane_mat,ice)
        wings.append((s,sh,el,wr,digits))
    return dict(o=o,mass=mass,chest=chest,rump=rump,neck=neck,head=h,jaw=jm,tail=tail,wings=wings)


def animate(b,r,ice):
    g=b.g; o=r['o'];mass=r['mass']
    def qt(x=0,y=0,z=0):
        return qmul(qmul(axisq((0,0,1),z),axisq((0,1,0),y)),axisq((1,0,0),x))
    def peak_between(u,a,b,c):
        return soften((u-a)/(b-a))*(1-soften((u-b)/(c-b)))
    for name,duration in [('Idle',3.2 if ice else 3.95),('Walk',1.86 if ice else 2.19),('Run',1.24 if ice else 1.52),
           ('Attack',1.59),('Hit',.29),('Death',1.70),('Roar',1.63),
           ('Flight',1.62 if ice else 2.04),('Poison',1.61),('Shockwave',1.66),('Sweep',1.71)]:
        N=max(23,round(duration*40));t=[duration*i/N for i in range(N+1)];track={}
        for q in range(N+1):
            u=q/N;v=u*TAU
            walk=name in ('Walk','Run');run=name=='Run';fly=name=='Flight'
            stomp=name=='Attack';shot=name=='Poison';shock=name=='Shockwave';sweep=name=='Sweep';roar=name=='Roar'
            action=stomp or shot or shock or sweep or roar
            coil=peak_between(u,.022,.378,.61) if action else 0
            strike=peak_between(u,.422,.59,1) if action else 0
            cool=peak_between(u,.59,.832,1) if action else 0
            hit=math.sin(u*math.pi)**1.4 if name=='Hit' else 0
            fall=soften((u-.15)/.83) if name=='Death' else 0
            bias=math.sin(v)*(1-fall)
            alpha=(.022 if ice else .039)*math.cos(v-.7)*fly+.023*bias-.139*coil+.181*strike*stomp+.139*hit+.098*fall
            beta=.043*bias+(.199*coil-.255*strike)*sweep+.114*hit+.189*fall
            gamma=(.037 if ice else .049)*bias+.087*coil*stomp-.119*strike*stomp+.177*hit+(.44 if ice else .61)*fall
            h=(.027 if fly else .021 if run else .011 if walk else .007)*math.cos(v*2 if walk else v-.68)*(1-fall)
            h+=.081*coil*stomp-.026*strike*stomp-.041*shock*strike-.068*hit-(.246 if ice else .231)*fall
            dz=-.030*coil+.043*stomp*strike-.051*hit
            Q=qt(alpha,beta,gamma)
            def put(n,k,x):track.setdefault((n,k),[]).append(x)
            def rot(n,x=0,y=0,z=0):put(n,'rotation',qt(x,y,z))
            put(mass,'translation',add(o,(0,h,dz)));put(mass,'rotation',Q)
            rot(r['rump'],.037*math.cos(v-.5)*(1-fall)+.046*coil-.062*strike+.11*fall,
                -.49*beta+.054*math.sin(v-.8)*(1-fall),-.39*gamma)
            rot(r['chest'],.073*math.cos(v)*fly-.196*coil+(.113 if ice else .096)*strike*stomp-.038*shock+.109*hit+.114*fall,
                -.42*beta,.039*bias-.33*gamma)
            for j,n in enumerate(r['neck']):
                if ice:
                    # Higher joints lag the shoulder on each beat. The old projectile
                    # still originates at 0.5 x size; the long neck dips before release.
                    x=(.082 if fly else .039)*math.sin(v-j*.62)*(1-fall)-.105*coil+(.27-.030*j)*strike*shot
                    x+=.096*strike*stomp-.097*strike*roar+.113*hit-.113*fall
                else:
                    x=(.062 if fly else .022)*math.sin(v-j*.46)*(1-fall)-.081*coil+(.193-.018*j)*strike*shot
                    x+=.15*strike*stomp-.078*roar*strike+.133*hit-.081*fall
                rot(n,x,-beta*(.35-.055*j)+.036*math.sin(v-.54*j)*(1-fall),-.14*gamma)
            rot(r['head'],-.162*coil+(.21 if ice else .25)*strike*shot-.169*strike*roar+.077*hit+.22*fall,-.25*beta+.031*bias,.148*fall)
            rot(r['jaw'],.18*coil+(.69 if shot or roar else .225)*strike+.068*cool+.075*fall)
            for j,n in enumerate(r['tail']):
                snake=math.sin(v-j*(.67 if ice else .41))*(1-fall)
                rot(n,(.066 if ice else .041)*snake+(.080-.008*j)*coil-.073*strike*stomp+.046*fly-.022*fall,
                    (.137 if walk or fly else .056)*snake+
                    ((.265-.019*j)*coil-(.406-.028*j)*strike if sweep else 0)+.064*fall,
                    .030*snake+.041*gamma)
            for s,sh,e,wr,digits in r['wings']:
                wave=math.sin(v+(0.017*s if ice else .028*s))
                trailing=math.sin(v-(.54 if ice else .75))
                angle=(.64 if ice else .51)*wave+.060*math.sin(2*v) if fly else .047*bias
                # Lift and close the wings on the ground; sweep with inversion, not a rigid hinge.
                if ice and fly:
                    # The legacy dragon only hovers a few metres; retain a dramatic
                    # upstroke without driving the metre-scale tips into terrain.
                    angle=.214+(angle*.72 if angle<0 else angle)
                angle+=.147*coil-(.160 if ice else .235)*shock*strike-.123*hit-.485*fall
                rot(sh,-.064*fly*trailing-.105*coil+.132*shock*strike,
                    s*(-.078*fly*trailing+.166*coil-.074*strike+.21*fall),s*angle)
                rot(e,.152*fly*trailing-.053*coil+.088*strike*shot-.137*fall,
                    s*(-.124*fly*trailing+.166*coil-.056*strike+.32*fall),
                    s*((.228 if ice and trailing<0 else .287 if ice else .239)*trailing*fly-.105*coil+.156*shock*strike+.184*fall))
                rot(wr,-.121*fly*math.sin(v-1.13)+.103*coil+.066*shock*strike-.092*fall,
                    s*(.144*fly*math.cos(v-.77)+.13*fall),
                    s*((.211 if ice else .147)*fly*math.sin(v-1.06)-.089*coil+.123*shock*strike))
                for j,(f,m) in enumerate(digits):
                    ripple=math.sin(v-(.84+j*.23))*(1-fall)
                    rot(f,-.085*fly*ripple+.031*hit,s*(.047*ripple*(1 if fly else .19)+.059*j*fall+.050*coil),
                        s*((.138 if ice else .109)*ripple*(1 if fly else .23)-.121*fall-.078*shock*strike))
                    rot(m,.070*fly*math.sin(v-1.32-j*.19),s*.030*fly*ripple,
                        s*(.165*fly*math.sin(v-1.19-j*.51)+.047*cool+.088*fall))
            for s,i,H,F,A,B,f,k,p in b.legs:
                beat=((i+(s>0))%2)*.5 if run else (i*.25+(s>0)*.50)
                w=(u+beat)%1; duty=.60 if run else .73
                phase=w/duty if w<duty else 1-soften((w-duty)/(1-duty))
                arc=math.sin(math.pi*(w-duty)/(1-duty))**1.35 if w>duty else 0
                stride=(.24 if run else .145)*(1 if ice else .84)*(.50-phase) if walk else 0
                lift=(.117 if run else .060)*arc if walk else 0
                if fly:
                    gain=(.142 if ice else .104)+.024*math.sin(v-.77+.16*s)
                    lift=gain*(1 if i==0 else .75);stride=-.104 if i==0 else .028
                if stomp and i==0:
                    lift+=(.153 if ice else .198)*peak_between(u,.05,.38,.59)
                    stride-=.043*coil;stride+=.077*strike
                if shock:
                    lift+=(.079 if i==0 else .032)*coil
                    stride+=(.067 if i==0 else -.016)*strike
                fX=F[0]*(1+.151*shock*strike+.19*fall)-s*.071*fly
                want=(fX,F[1]+lift,F[2]+stride-.061*fall*(i-.50))
                local=add(o,rotate(sub(sub(want,(0,h,dz)),o),inv(Q)))
                aq,bq,cq=leg_angles(H,local,A,B)
                put(f,'rotation',aq);put(k,'rotation',bq)
                put(p,'rotation',qmul(cq,qt((-.66 if i==0 else .42)*fly+lift*1.12,.08*s*fly,.144*s*fall)))
        g.anim(name,t,[(n,k,l) for (n,k),l in track.items()])


if __name__=='__main__':
    p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
    for ice,stem,metres in [(True,'glacial_sovereign',180),(False,'caldera_guardian',260)]:
        tex=maps(ice)
        for lvl in ('highpoly','15000','5000','1000'):
            b=Bench(tex,metres,lvl,ice)
            if ice and lvl=="15000": b.t,b.j=8,4
            if ice and lvl=="5000": b.n,b.k=11,6
            r=sculpt(b,ice);animate(b,r,ice)
            b.g.write(p/(stem+'_'+lvl+'.glb'))
            print(json.dumps(dict(stem=stem+'_'+lvl,tris=b.g.tris,joints=len(b.g.data['nodes']),
                                  tracks=len(b.g.data['animations'][0]['channels']))),flush=True)
