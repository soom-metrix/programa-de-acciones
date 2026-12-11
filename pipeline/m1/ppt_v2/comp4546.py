from PIL import Image
import numpy as np
from scipy import ndimage
SH={45:{'g':(1,-5),'c1':(-20,2),'c2':(55,2)},46:{'g':(1,0),'c1':(-20,1),'c2':(55,1)}}
def shift(arr,dx,dy):
    out=np.zeros_like(arr); H,W=arr.shape[:2]
    ys=slice(max(0,dy),min(H,H+dy)); xs=slice(max(0,dx),min(W,W+dx))
    ys2=slice(max(0,-dy),min(H,H-dy)); xs2=slice(max(0,-dx),min(W,W-dx))
    out[ys,xs]=arr[ys2,xs2]; return out
for n,s in SH.items():
    new=np.array(Image.open(f'r_es_{n}.png').convert('RGB').resize((1600,900)))
    en=np.array(Image.open(f'/home/claude/programa-de-acciones/img/m1/en/s{n}.jpg').convert('RGB'))
    out=new.copy()
    g=shift(en,*s['g']); out[0:225]=g[0:225]
    cy=(np.abs(new[...,0].astype(int)-30)<40)&(np.abs(new[...,1].astype(int)-185)<35)&(new[...,2]>200)
    for key,(x0,x1) in (('c1',(380,780)),('c2',(840,1260))):
        m=np.zeros(cy.shape,bool); m[250:820,x0:x1]=cy[250:820,x0:x1]
        lab,k=ndimage.label(m); sizes=ndimage.sum(m,lab,range(1,k+1)); m=lab==(np.argmax(sizes)+1)
        m=ndimage.binary_fill_holes(m); m=ndimage.binary_erosion(m,iterations=4)
        ys=np.where(m.any(1))[0]; m[:ys[0]+14]=False; m[ys[-1]-16:]=False
        src=shift(en,*s[key]); out[m]=src[m]
    Image.fromarray(out).save(f'en_{n}.png')
