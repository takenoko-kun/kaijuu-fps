#!/usr/bin/env python3
"""Build the moss-covered eight-legged forest spider and a flying stinger wasp.
Distinct geometry, welded component normals, PBR maps, and articulated LODs.
"""
from pathlib import Path
import math,random,sys,json
from create_grassland_boss import (
    Glb,TAU,axisq,inv,align,mul,add,sub,dot,norm,unit,qmul,soften,rotate,mix,
    plate,loft,surface,texset,png,
)

def leg_angles(hip,target,u,l):
    v=sub(target,hip);axis=unit(v);a0,b0=norm(u),norm(l)
    d=max(abs(a0-b0)+.0005,min(norm(v),a0+b0-.0005))
    pole=unit(sub(u,mul(axis,dot(u,axis))))
    along=(a0*a0-b0*b0+d*d)/(2*d)
    up=add(mul(pole,math.sqrt(max(0,a0*a0-along*along))),mul(axis,along))
    down=sub(mul(axis,d),up)
    a,b=align(u,up),align(l,down)
    return a,qmul(inv(a),b),inv(b)

def create_legs(g,s,body,origin,t,j,detail,colors,mats,which):
    arachnid=which=="spider"
    leg_specs=(
       [(.18,.312,.235,.385,.52,.48,.626,.018,.70),
        (.21,.305,.17,.48,.56,.23,.722,.018,.35),
        (.205,.297,.09,.48,.48,-.11,.737,.018,-.19),
        (.177,.278,.03,.388,.39,-.34,.61,.018,-.62)]
       if arachnid else
       [(.13,.417,.22,.25,.232,.41,.29,.025,.51),
        (.164,.419,.12,.27,.23,.075,.38,.025,.24),
        (.159,.398,.01,.235,.219,-.16,.326,.025,-.055)]
    )
    bark,olive,membrane,tip=colors; armor,edges,flex=mats
    legs=[]
    for side,tag in [(-1,"L"),(1,"R")]:
        for i,(x,y,z,kx,ky,kz,fx,fy,fz) in enumerate(leg_specs):
            names=("Front","FrontMid","RearMid","Rear") if arachnid else ("Front","Mid","Rear")
            hip,knee,foot=(side*x,y,z),(side*kx,ky,kz),(side*fx,fy,fz)
            u,l=sub(knee,hip),sub(foot,knee)
            femur=g.node(f"{tag}_{names[i]}_Femur",sub(hip,origin),body,"left" if side<0 else "right")
            tibia=g.node(f"{tag}_{names[i]}_Tibia",u,femur)
            end=g.node(f"{tag}_{names[i]}_Tarsus",l,tibia)
            legs.append((side,i,hip,foot,u,l,femur,tibia,end))
            r=.061 if arachnid else .025
            widths=[(r*a,r*b) for a,b in ((.74,.81),(1.27,1.07),(1,1.01),(.67,.68),(.52,.59))]
            g.geo(femur,[loft([mul(u,f) for f in (0,.22,.64,.88,1)],widths,t,j,bark,armor,.23)])
            p=[loft([mul(l,f) for f in (0,.16,.54,.84,1)],
              [(r*a,r*b) for a,b in ((.64,.61),(.80,.70),(.67,.61),(.47,.44),(.24,.26))],t,j,olive,armor,.24)]
            if detail:
                f=mul(l,.42)
                p.append(loft([f,add(f,(side*r*.75,.01,.02)),add(f,(side*r*1.05,.023,.03))],
                    [(.029,.03),(.018,.019),(.002,.003)],max(3,t-5),max(2,j-3),tip,edges,.12))
            g.geo(tibia,p)
            g.geo(end,[loft([(0,0,-.023),(side*r*.23,-.008,.039),(side*r*.39,-.019,.075)],
                            [(r*.47,r*.36),(r*.22,r*.22),(.002,.002)],max(3,t-4),1 if t==3 else max(2,j-3),tip,armor,.10)])
    return legs

def make_wing(side,small,n,k,col,mat):
    # Shape in the local x/z wing plane. The wings have a transparent film and branched thick veins.
    L=.60 if small else .86; width=.115 if small else .145
    def point(v,u):
        x=side*L*v
        z=-(.35 if small else .245)*v+width*math.sin(math.pi*v**.76)*(u*2-1)*(1-.13*v)
        y=.034*math.sin(math.pi*v)-.014*u*v
        return (x,y,z)
    def op(a,b):
        strength=.68+.19*math.sin(a*5.4+b*25)**2+.34*(abs(a-.5)*2)**2
        return point(b,a),strength
    film=surface(n,k,op,col,mat,side<0)
    return film,point

def build(output,tier,which,tex):
    spider=which=="spider"
    n,k,t,j,detail={
        "highpoly":(41,31,25,19,True),
        "4000":(16,12,8,6,True),
        "1500":(10,6,5,3,False),
        "400":(6,3,3,2,False),
    }[tier]
    far=tier=="400";high=tier=="highpoly"
    g=Glb(tex)
    armor=g.material("Dull weathered chitin",.12 if spider else .32,.90 if spider else .75)
    edges=g.material("Oxidized armored edges",.25,.77)
    flex=g.material("Soft joint membranes",.02,.94)
    eye=g.material("Compound eyes",.18,.53,(.076,.041,.010) if spider else (.088,.017,.030))
    luminous=g.material("Stinger tip",.08,.64,(.075,.16,.012))
    wing=g.material("Wing membrane",.12,.63)
    g.data["materials"][wing]["alphaMode"]="BLEND"
    g.data["materials"][wing]["pbrMetallicRoughness"]["baseColorFactor"][-1]=.63
    root=g.node("Forest_Spider_Root" if spider else "Venom_Wasp_Root")
    origin=(0,.35 if spider else .36,0);body=g.node("Body_Rig",origin,root)
    shell=g.node("Carapace",(0,.035 if spider else .017,-.175),body,"shell")
    head=g.node("Head_Rig",(0,-.019,.269),body,"head")
    if spider:
        bark=(.063,.049,.032); olive=(.062,.083,.040); membrane=(.033,.031,.024);tip=(.126,.091,.049)
        def ab(a,b):
            theta=a*TAU; phi=(b-.5)*math.pi; h=math.sin(phi)
            band=(1+.10*math.cos(theta*4+phi*1.7)+.025*math.cos(theta*16))
            r=max(.001,math.cos(phi)); x=r*math.cos(theta)*.276*band; z=r*math.sin(theta)*.348*band
            y=h*.265*band+.025*r*math.sin(theta*3)
            sh=.65+.22*max(0,h)+.22*max(0,math.sin(theta*13+phi*7)*math.sin(theta*4-phi*9))+.11*math.sin(phi*21+theta*4)
            return (x,y,z),sh
        g.geo(body,[plate((0,-.045,.075),(.245,.159,.283),n,k,bark,armor,2)])
        green=(.091,.124,.045);cover=[surface(n,k,ab,bark,armor,True)]
        # Moss clusters are sculpted shallow relief, not detached billboards.
        patches=[(-.132,.179,-.131),(-.06,.224,-.183),(.042,.232,-.191),(.135,.181,-.084),(.115,.202,.038),(-.103,.212,.081),(.02,.23,.117)]
        if not far:
            for a,(x,y,z) in enumerate(patches[:7 if detail else 3]):
                cover.append(plate((x,y,z),(.079,.062,.105),max(5,t-1),max(3,j-1),green if a%2 else olive,armor,2))
                if high:
                    cover.append(loft([(x-.04,y,z),(x-.025,y+.09,z+.01),(x+.06,y+.068,z+.036)],
                        [(.015,.019),(.011,.014),(.001,.002)],max(7,t-10),max(6,j-8),green,edges,.19))
        g.geo(shell,cover)
        hs=[plate((0,.016,.045),(.155,.120,.142),n,k,bark,armor,2)]
        for k0 in range(2 if far else 4):
            for a in [-1,1]:
                x=a*(.026+.024*k0);z=.15-.015*k0;y=.063+.009*(k0%2)
                rr=.026-.003*k0
                hs.append(plate((x,y,z),(rr,rr,rr),max(4,t-3),max(3,j-2),(.31,.35,.08),eye))
        g.geo(head,hs)
    else:
        bark=(.059,.042,.050);olive=(.060,.046,.063);membrane=(.033,.028,.041);tip=(.209,.119,.025)
        g.geo(body,[plate((0,.009,.083),(.193,.176,.251),n,k,bark,armor,2),
            plate((0,-.027,-.132),(.086,.078,.19),max(4,t),max(3,j),membrane,flex)])
        # Tapered continuous abdomen; color bands follow its longitudinal cross-section.
        profile=[((.0,.045,.048),(.042,.044)),((0,.044,-.093),(.166,.164)),((0,.012,-.285),(.175,.156)),((0,-.026,-.47),(.106,.094)),((0,-.048,-.62),(.014,.021))]
        abd=loft([p for p,r in profile],[r for p,r in profile],n,k,(.27,.16,.043),edges,.09)
        pa,uv,tri,colors,mat=abd
        bands=[]
        for (u,v),c in zip(uv,colors):
            f=(v*4.25+.06*math.sin(u*TAU))%1
            stripe=soften((f-.26)*13)*(1-soften((f-.75)*13))
            gold=(.244,.153,.031);black=(.035,.028,.043)
            base=mix(gold,black,stripe)
            sh=.76+.30*math.cos(TAU*u-.72)**2
            bands.append(mul(base,sh))
        g.geo(shell,[(pa,uv,tri,bands,mat)])
        hs=[plate((0,.02,.076),(.131,.129,.151),n,k,bark,armor,2)]
        for d in [-1,1]:
            hs.append(plate((d*.108,.033,.148),(.057,.077,.055),max(5,t),max(3,j),(.226,.053,.090),eye,2))
        g.geo(head,hs)
    jaws=[]
    for sign,name in [(-1,"L"),(1,"R")]:
        node=g.node(name+"_Front_Mandible",(sign*.066,-.043,.138),head)
        jaws.append((sign,node))
        g.geo(node,[loft([(0,0,-.033),(sign*.02,-.029,.047),(sign*.008,-.089,.11),(sign*-.022,-.115,.114)],
            [(.039,.041),(.047,.036),(.028,.021),(.002,.003)],max(4,t-1),max(3,j),tip,edges,.15)])
    legs=create_legs(g,1,body,origin,t,j,detail,(bark,olive,membrane,tip),(armor,edges,flex),which)
    antenna=[];wings=[];stinger=None
    if not spider:
        for d,name in [(-1,"L"),(1,"R")]:
            node=g.node(name+"_Antenna",(d*.072,.092,.133),head)
            antenna.append((d,node))
            g.geo(node,[loft([(0,0,0),(d*.035,.064,.038),(d*.065,.097,.142),(d*.048,.110,.165)],
                [(.016,.015),(.016,.014),(.009,.010),(.001,.002)],max(3,t-2),max(3,j-1),membrane,flex)])
            wingBase=g.node(name+"_Wing_Hinge",(d*.151,.151,.079),body,"wingL" if d<0 else "wingR")
            for small in [False,True]:
                q=g.node(name+("_Hind_Wing" if small else "_Fore_Wing"),(0,-.013 if small else 0,-.144 if small else 0),wingBase)
                skin,f=make_wing(d,small,max(3,t+1),max(3,j+1),(.176,.198,.186) if small else (.208,.234,.201),wing)
                ps=[skin]
                veins=[(.12,.49,.84,.035, .29,.42),(.08,.44,.74,.06,.57,.87),(.17,.62,.97,.11,.39,.49)]
                for u,v,w,q0,q1,q2 in (veins if detail else veins[:2] if not far else []):
                    ps.append(loft([f(u,q0),f(v,q1),f(w,q2)],[(.008,.005),(.005,.003),(.001,.001)],max(3,t-4),max(2,j-2),(.079,.098,.074),edges))
                g.geo(q,ps)
                wings.append((d,small,q))
        stinger=g.node("Stinger_Rig",(0,-.037,-.539),shell)
        g.geo(stinger,[loft([(0,0,-.005),(0,-.005,-.076),(0,-.030,-.176)],
          [(.049,.046),(.032,.031),(.001,.001)],max(4,t),max(3,j),(.129,.244,.031),luminous,.13)])

    def sample(name,u):
        turn=u*TAU
        propel=(name=="Run");step=name in ("Walk","Run")
        rise=(.020 if propel else .012)*math.sin(turn*2) if step else .006*math.sin(turn)
        pitch=.025*math.cos(turn);yaw=.024*math.sin(turn);jaw=.025*math.sin(turn)
        tilt=0;spread=1
        if name=="Attack":
            prep=soften(u/.36)*(1-soften((u-.44)/.20));peak=soften((u-.34)/.22)*(1-soften((u-.68)/.25))
            rise=.082*prep-.043*peak;pitch=-.38*prep+.28*peak;yaw=.05*peak;jaw=.48*prep-.19*peak
        if name=="Hit":
            w=math.sin(math.pi*u)*(1-u);rise=-.073*w;pitch=.37*w;yaw=-.25*w;jaw=.29*w;tilt=.19*w
        if name=="Death":
            w=soften(u/.75);rise=-.229*w;pitch=.37*w;yaw=.20*w;jaw=.20*w;tilt=.31*w;spread=1-.17*w
        if name=="Flight":rise=.015*math.sin(turn*2);pitch=.08+.022*math.cos(turn)
        return rise,pitch,yaw,jaw,tilt,spread
    times=[("Idle",1.7),("Walk",.95),("Run",.63),("Attack",.90),("Hit",.22),("Death",1.17)]
    if not spider:times.append(("Flight",.22))
    for name,length in times:
        steps=max(18,round(length*50)); ts=[length*i/steps for i in range(steps+1)]; tracks={}
        for i in range(steps+1):
            u=i/steps; turn=TAU*u;rise,pitch,yaw,jaw,tilt,spread=sample(name,u)
            def p(x,k,a): tracks.setdefault((x,k),[]).append(a)
            p(body,"translation",add(origin,(0,rise,0)))
            p(body,"rotation",axisq((0,0,1),tilt))
            p(shell,"rotation",qmul(axisq((0,1,0),yaw*.47),axisq((1,0,0),-.15*pitch)))
            p(head,"rotation",qmul(axisq((0,1,0),yaw),axisq((1,0,0),pitch)))
            for a,node in jaws:p(node,"rotation",axisq((0,1,0),a*jaw))
            for a,node in antenna:p(node,"rotation",axisq((1,0,0),.17*math.sin(turn+a*.33)+pitch*.39))
            for a,small,node in wings:
                cycles=2 if name=="Flight" else max(1,round(length*9))
                fly=name in ("Flight","Run","Attack","Hit")
                amplitude=.85 if fly else .065 if name=="Idle" else .29
                if name=="Death":amplitude=.12*(1-u)
                flap=(math.sin(turn*cycles+(.65 if small else 0))*amplitude + (.22 if not fly else 0))
                p(node,"rotation",qmul(axisq((0,0,1),a*flap),axisq((0,1,0),a*.050*math.cos(turn*cycles))))
            if stinger is not None:
                p(stinger,"rotation",axisq((1,0,0),-.34*max(0,jaw)+.055*math.sin(turn)))
            for a,lid,hip,foot,upper,lower,h,k,f in legs:
                s=(u+(0.5 if (a<0)==(lid%2==0) else 0))%1
                stroll=s/.60 if s<.60 else 1-(s-.60)/.40
                up=0 if s<.60 else math.sin(math.pi*(s-.60)/.40)
                drag= (.30 if name=="Run" else .16) if name in ("Run","Walk") else 0
                swing=(.108 if name=="Run" else .076) if drag else 0
                # A prepared lunge or a takeoff changes the leg bend, not merely the body root.
                advance=.115*max(0,jaw) if name=="Attack" and lid==0 else 0
                tailUp=.105+.041*math.sin(2*turn+lid)
                if name not in ("Flight",) or spider: tailUp=0
                local=(foot[0]*spread,foot[1]+swing*up+tailUp+advance*.25,foot[2]+drag*(.5-stroll)+advance)
                adjusted=add(origin,rotate(sub(sub(local,(0,rise,0)),origin),axisq((0,0,1),-tilt)))
                r1,r2,r3=leg_angles(hip,adjusted,upper,lower)
                p(h,"rotation",r1);p(k,"rotation",r2);p(f,"rotation",r3)
        g.anim(name,ts,[(node,key,x) for (node,key),x in tracks.items()])
    g.write(output)
    print(json.dumps(dict(file=output.name,triangles=g.tris,nodes=len(g.data["nodes"]),tracks=len(g.data["animations"][0]["channels"]),clips=[a["name"] for a in g.data["animations"]])))

if __name__=="__main__":
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    t=texset()
    for species,name in [("spider","forest_spider"),("wasp","venom_wasp")]:
        for tier in ["highpoly","4000","1500","400"]:
            build(out/(name+"_"+tier+".glb"),tier,species,t)
