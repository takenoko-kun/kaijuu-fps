"""Add an articulated, ground-contact gait to the six CC0 town GLBs.
The original positions, indices, normals, UVs and packed texture bytes are retained.
"""
import hashlib,json,math,statistics,struct,sys
from pathlib import Path

src,dst=map(Path,sys.argv[1:3])
dst.mkdir(parents=True,exist_ok=True)
manifest=json.loads((src/'manifest.json').read_text())
manifest['version']=2
stride=.95
T=math.tau
def slide(a,b,t): return a+(b-a)*t
def smooth(a,b,v):
    t=max(0,min(1,(v-a)/(b-a)))
    return t*t*(3-2*t)
def hsh(b):return hashlib.sha256(b).hexdigest()
def quat(a,axis=0):
    q=[0,0,0,math.cos(a*.5)];q[axis]=math.sin(a*.5);return q

for row in manifest['models']:
    p=src/row['filename'];raw=p.read_bytes()
    _,_,_,jl,_=struct.unpack_from('<4sIII4s',raw)
    g=json.loads(raw[20:20+jl]); data=bytearray(raw[28+jl:])
    prim=g['meshes'][0]['primitives'][0]
    def get(a):
        acc=g['accessors'][a];bv=g['bufferViews'][acc['bufferView']]
        assert acc['componentType']==5126 and acc['type']=='VEC3'
        offset=bv.get('byteOffset',0)+acc.get('byteOffset',0)
        step=bv.get('byteStride',12)
        return [struct.unpack_from('<fff',data,offset+n*step) for n in range(acc['count'])]
    pts=get(prim['attributes']['POSITION'])
    assert not g.get('skins') and len(g['nodes'])==1 and 'matrix' not in g['nodes'][0]
    assert g['nodes'][0].get('translation',[0,0,0])==[0,0,0] and g['nodes'][0].get('rotation',[0,0,0,1])==[0,0,0,1]
    def put(values,fmt,atype,ctype,attrs=None):
        data.extend(bytes(-len(data)%4)); offset=len(data)
        for v in values:data.extend(struct.pack('<'+fmt,*v))
        bv=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=offset,byteLength=len(data)-offset,**(attrs or {})))
        acc=len(g['accessors']);g['accessors'].append(dict(bufferView=bv,componentType=ctype,count=len(values),type=atype))
        return acc
    h=row['height']; elder=row['id']=='elder'; coat=row['id']=='medic'
    hip=h*(.521 if elder else .516); knee=h*.277; ankle=h*.055
    hips=[0,hip,0]
    skeleton=[];pose=[]
    def bone(name,pos,parent=None):
        index=len(g['nodes']);world=list(pos)
        local=world if parent is None else [v-u for v,u in zip(world,pose[parent-1])]
        g['nodes'].append(dict(name=row['id']+'_'+name,translation=local))
        skeleton.append(index);pose.append(world)
        if parent is None:g['scenes'][0]['nodes'].append(index)
        else:g['nodes'][parent].setdefault('children',[]).append(index)
        return index
    pelvis=bone('Pelvis',hips)
    torso=bone('Torso',[0,h*.65,0],pelvis)
    head=bone('Head',[0,h*.84,0],torso)
    legs=[]
    for s,n in [(1,'L'),(-1,'R')]:
        shoe=[p for p in pts if p[1]<ankle*.98 and p[0]*s>.017]
        x=statistics.median(p[0] for p in shoe)
        z=statistics.median(p[2] for p in shoe)-.034
        thigh=bone(n+'_Thigh',[x,hip,z],pelvis)
        shin=bone(n+'_Shin',[x,knee,z],thigh)
        foot=bone(n+'_Foot',[x,ankle,z],shin)
        legs.append((thigh,shin,foot))
    weights=[]; joints=[]
    for x,y,z in pts:
        leg=smooth(h*.65,h*.49,y)
        # Doctors' long coat follows the hips across the front centre instead
        # of behaving like two trouser legs; sleeves and hand tools stay with torso.
        if coat:
            centre=1-smooth(.045,.225,abs(x))
            leg*=1-.55*smooth(.029,.132,z)*centre*smooth(h*.24,h*.425,y)
        far_arm=smooth(h*.133,h*.208,abs(x))*smooth(h*.31,h*.40,y)
        leg*=1-far_arm
        w={}
        w[pelvis]=(1-leg)*(1-smooth(h*.555,h*.705,y))*(1-far_arm)
        w[head]=(1-leg)*smooth(h*.83,h*.89,y)
        w[torso]=max(0,1-leg-w[pelvis]-w[head])
        left=smooth(-.065,.065,x)
        for mix,(thigh,shin,foot) in zip([left,1-left],legs):
            low=smooth(knee+.067,knee-.067,y);toe=smooth(ankle+.038,ankle-.023,y)
            w[thigh]=leg*mix*(1-low)
            w[shin]=leg*mix*low*(1-toe)
            w[foot]=leg*mix*low*toe
        upto=sorted(w.items(),key=lambda e:-e[1])[:4]
        total=sum(v for k,v in upto)
        joints.append(tuple(k-1 for k,v in upto))
        weights.append(tuple(v/total for k,v in upto))
    prim['attributes']['JOINTS_0']=put(joints,'4B','VEC4',5121,dict(target=34962))
    prim['attributes']['WEIGHTS_0']=put(weights,'4f','VEC4',5126,dict(target=34962))
    inv=[(1,0,0,0,0,1,0,0,0,0,1,0,-x,-y,-z,1) for x,y,z in pose]
    g['skins']=[dict(name='Pioneer resident joints',joints=skeleton,inverseBindMatrices=put(inv,'16f','MAT4',5126),skeleton=pelvis)]
    g['nodes'][0]['skin']=0
    ticks=32
    time=put([(i/ticks,) for i in range(ticks+1)],'f','SCALAR',5126)
    g['accessors'][time].update(min=[0],max=[1])
    a=dict(name='Walk',samplers=[],channels=[])
    def track(node,path,samples):
        out=put(samples,'4f' if path=='rotation' else '3f','VEC4' if path=='rotation' else 'VEC3',5126)
        a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=node,path=path)))
        a['samplers'].append(dict(input=time,output=out,interpolation='LINEAR'))
    # In the stance half the contact point moves steadily backwards by
    # half a stride per foot, cancelling world translation. Lift only the
    # foot that is recovering. The two-link chain solves point-to-point.
    poses=[];lb=[[],[]]
    for i in range(ticks+1):
        t=i/ticks; wave=math.sin(T*t)
        py=hip-.045+.014*(1-math.cos(2*T*t))*.5
        poses.append((wave*.016,py,0))
        for j in (0,1):
            s=(t+j*.5)%1
            swing=max(0,(s-.54)/.46); lean=math.sin(math.pi*swing)
            z=slide(stride*.27,-stride*.27,s/.54) if s<.54 else slide(-stride*.27,stride*.27,smooth(0,1,swing))
            y=ankle+.093*lean**1.7
            l1=hip-knee;l2=knee-ankle
            d=min(l1+l2-.003,math.hypot(y-py,z))
            # Angle of the hip-to-foot vector about world X (Y up/Z forward).
            heading=math.atan2(-z,py-y)
            f=lambda u:math.acos(max(-1,min(1,u)))
            a1=heading-f((l1*l1+d*d-l2*l2)/(2*l1*d))
            a2=math.pi-f((l1*l1+l2*l2-d*d)/(2*l1*l2))
            heel=.13*math.sin(T*swing)*lean if swing else 0
            lb[j].append((a1,a2,heel-a1-a2))
    track(pelvis,'translation',poses)
    track(torso,'rotation',[quat(math.sin(T*i/ticks)*.064,1) for i in range(ticks+1)])
    track(head,'rotation',[quat(-math.sin(T*i/ticks)*.035,1) for i in range(ticks+1)])
    for leg,curves in zip(legs,lb):
        for n,bone_id in enumerate(leg):track(bone_id,'rotation',[quat(row[n]) for row in curves])
    g['animations']=[a]
    data.extend(bytes(-len(data)%4));g['buffers'][0]['byteLength']=len(data)
    g['asset']['extras']['processing']+='; nine-joint animated walk with grounded alternating steps'
    encoded=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    encoded+=b" "*(-len(encoded)%4)
    packed=struct.pack('<4sIII4s',b'glTF',2,28+len(encoded)+len(data),len(encoded),b'JSON')+encoded+struct.pack('<I4s',len(data),b'BIN\0')+data
    (dst/p.name).write_bytes(packed)
    row.update(bytes=len(packed),sha256=hsh(packed),joints=len(skeleton),animations=['Walk'])
    print(p.name,'joints=',len(skeleton),'channels=',len(a['channels']),'bytes=',len(packed))
(dst/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
