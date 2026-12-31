"""the simulated cloths -> one height map assets/sheet.npz: long folds of d, small creases of a and b
 cloth.py (inside Blender's Python) makes the four cloths: a GROW .09 BEND .6; b GROW .06 BEND 2.5; c BEND 10 SX .05 SY .012 END 100; d BEND 40 SX .06 SY .02 END 100
 python3 cloth_post.py DIR_WITH_a_b_c_d.npz"""
import os, sys
import numpy as np
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter, zoom
D=.05; X0,X1,Y0,Y1=-5.2,4.2,-5.8,4.2; xs=np.arange(X0,X1+D/2,D); ys=np.arange(Y0,Y1+D/2,D); G=np.meshgrid(xs,ys,indexing='ij')
def hm(f,s):
    v=np.load(os.path.join(sys.argv[1],f))['v'].astype(float); z=gaussian_filter(v[...,2],s); return griddata(np.stack([v[...,0].ravel(),v[...,1].ravel()],1),z.ravel(),(G[0],G[1]),'linear',fill_value=float(np.median(z)))
d=hm('d.npz',1.1); c=hm('c.npz',1.0); a=hm('a.npz',.9); b=hm('b.npz',1.0); print('d',d.min(),d.max(),'a',a.min(),a.max())
R=np.hypot(G[0]+.94,G[1]); hp=lambda q,s: q-gaussian_filter(q,s); near=np.clip((R-.45)/.6,0,1)
h=d+(.22*hp(a,8)+.30*hp(b,10))*near*.8; h=gaussian_filter(h,.8)
i,j=int((-.94-X0)/D),int((0-Y0)/D); print('under the heel',h[i-3:i+4,j-3:j+4].mean(),'around',h[(R>.7)&(R<1.2)].mean())
np.savez_compressed(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets/sheet.npz'),h=h.astype(np.float32),x=xs.astype(np.float32),y=ys.astype(np.float32))
