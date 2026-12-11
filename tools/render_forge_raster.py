"""Private visual pipeline: project existing game triangles into nonfunctional item thumbnails."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

out = Path(sys.argv[1])
items = json.load(sys.stdin)
W, H = 960, 480

def unit(x):
    return x / (np.linalg.norm(x) or 1)

camera = unit(np.array([.91, .34, .24]))
horizontal = unit(np.array([-camera[2], 0, camera[0]]))
vertical = unit(np.cross(horizontal, camera))
light = unit(np.array([.69, .92, -.46]))
rim = unit(np.array([-.44, .42, .84]))
xgrid, ygrid = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
halo = np.exp(-2.5*xgrid**2-2.2*ygrid**2)
base = np.clip(np.array([14., 26., 29.]) + halo[...,None]*np.array([19., 31., 29.]),0,255).astype('uint8')

def preview(model):
    raw=np.array([t[0] for t in model['triangles']])
    xy = raw @ np.array([horizontal, -vertical]).T
    left,top=xy.reshape((-1,2)).min(axis=0)
    right,bottom=xy.reshape((-1,2)).max(axis=0)
    scale=min(.76*W/(right-left),.69*H/(bottom-top))
    xy=(xy-[.5*(left+right),.5*(top+bottom)])*scale+[W/2,H*.48]
    depths=raw@camera
    image=np.zeros((H,W,3),dtype=np.uint8)
    zbuffer=np.full((H,W),-np.inf,dtype=np.float32)
    normals=np.cross(raw[:,1]-raw[:,0],raw[:,2]-raw[:,0])
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-10)
    normals*=np.where(normals@camera<0,-1,1)[:,None]
    daylight=.53+.60*np.maximum(0,normals@light)
    glow=np.maximum(0,normals@rim)*.18
    for i,(_, palette, bright) in enumerate(model['triangles']):
        (ax,ay),(bx,by),(cx,cy)=xy[i]
        denom=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(denom)<1e-5:continue
        x0=max(0,int(np.floor(min(ax,bx,cx))));x1=min(W,int(np.ceil(max(ax,bx,cx)))+1)
        y0=max(0,int(np.floor(min(ay,by,cy))));y1=min(H,int(np.ceil(max(ay,by,cy)))+1)
        if x1<=x0 or y1<=y0:continue
        XX,YY=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
        w0=((by-cy)*(XX-cx)+(cx-bx)*(YY-cy))/denom
        w1=((cy-ay)*(XX-cx)+(ax-cx)*(YY-cy))/denom
        w2=1-w0-w1
        d=w0*depths[i,0]+w1*depths[i,1]+w2*depths[i,2]
        area=zbuffer[y0:y1,x0:x1]
        mask=(w0>=0)&(w1>=0)&(w2>=0)&(d>area)
        if not mask.any():continue
        gray=255*np.array(palette)*(1.07 if bright else daylight[i])+glow[i]*np.array([63,159,165])+[4,7,9]
        image[y0:y1,x0:x1][mask]=np.clip(gray,0,255)
        area[mask]=d[mask]
    material=np.isfinite(zbuffer)
    alpha=Image.fromarray(material.astype('uint8')*255)
    shadow=Image.new('L',(W,H));shadow.paste(alpha,(7,12));shadow=shadow.filter(ImageFilter.GaussianBlur(14))
    scene=Image.fromarray(np.clip(base*(1-.58*np.array(shadow)[...,None]/255.),0,255).astype('uint8'))
    scene.paste(Image.fromarray(image),(0,0),alpha)
    scene.resize((640,320),Image.Resampling.LANCZOS).save(out/(model['id']+'.webp'),quality=87,method=6)
    print(f"{model['id']} {len(raw)} triangles")
for model in items:
    preview(model)
