"""Deterministic PBR maps for the fictional Ember-Heart armour relic."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT=Path(__file__).parent
N=1024
def save(name,p):
    p=np.repeat(p[:,:,None],3,axis=2) if p.ndim==2 else p
    Image.fromarray(np.uint8(np.clip(p,0,255)),"RGB").save(ROOT/(name+'.png'),optimize=True)
def noise(seed,size,shapen=None):
    a=np.random.default_rng(seed).random(shapen or (size,size))
    im=Image.fromarray(np.uint8(a*255))
    return np.float32(im.resize((N,N), Image.Resampling.BICUBIC))/255

y,x=np.mgrid[0:1:complex(N),0:1:complex(N)].astype('float32')
rng=np.random.default_rng(495)
n1,n2,n3,n4=[noise(i,j) for i,j in enumerate((6,32,125,390),20)]
grain=rng.random((N,N)).astype('f')
broad=.54*n1+.25*n2+.15*n3+.06*n4
lines=np.power(np.abs(np.sin((x+0.035*n1+.015*n2+.024*np.sin(5*y))*115)),10)
mineral=.6*broad+.15*n3+.12*lines+.13*n4
rib=.5+.5*np.cos((y+.025*n1)*np.pi*9)
red=(np.clip((.16-y)*3.8,0,1)+np.clip((y-.88)*4.5,0,1))*(.22+.55*noise(55,18))
p=np.stack([17+50*mineral+73*red,9+25*mineral+15*red,15+38*mineral+10*red],-1)
save('chitin-base',p)
save('chitin-rough',np.clip(105+75*n2-35*red+15*mineral,0,255))

def normal(name,height,amount):
    dy,dx=np.gradient(gaussian_filter(height,.60))
    n=np.stack([-dx*amount,dy*amount,np.ones_like(dx)],-1)
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    save(name,(n*.5+.5)*255)
normal('chitin-normal',.4*n2+.3*n3+.13*n4+.17*lines,6.2)

leather=.36*n1+.23*n2+.2*n3+.21*n4
grit=.5*noise(100,220)+.5*n4
rim=np.clip((.14-y)*5,0,1)+np.clip((y-.88)*5,0,1)
p2=np.stack([33+49*leather+43*rim,20+33*leather+28*rim,16+24*leather+17*rim],-1)
save('wrap-base',p2)
save('wrap-rough',165+44*grit)
normal('wrap-normal',.28*n2+.28*n3+.27*n4+.17*grit,9)

# Edges of randomized Voronoi chambers, mixed with slow clouds in the crystal.
pts=rng.uniform(-.08,1.08,(31,2))
d1=np.full_like(x,10); d2=d1.copy()
for u,v in pts:
    d=(x-u)**2+(y-v)**2
    d2=np.minimum(d2,np.maximum(d,d1));d1=np.minimum(d1,d)
vein=1.-np.clip((np.sqrt(d2)-np.sqrt(d1))/.027,0,1)
hot=np.clip(.08+.68*(1.0-n1)**2+.64*vein+.13*n2+.08*n3,0,1)
core=np.stack([90+148*hot,8+112*hot,1+39*hot**2],-1)
save('core-base',core)
save('core-glow',np.stack([63+192*hot,3+126*hot**1.3,0+41*hot**2.6],-1))
