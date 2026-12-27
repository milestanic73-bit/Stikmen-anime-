"""fr.py OUT W COLS name:frame[:x0,y0,x1,y1] ... frames of finished films (crop in 1080x1920)"""
import sys, cv2, numpy as np
o,W,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); A=[]
for q in sys.argv[4:]:
    p=q.split(':'); v=cv2.VideoCapture(f'out/shots/{p[0]}.mp4'); n=int(v.get(7)); f=min(int(p[1]),n-1); v.set(1,f); ok,im=v.read()
    if not ok: print('no',q); continue
    if len(p)>2: x0,y0,x1,y1=[int(a) for a in p[2].split(',')]; im=im[y0:y1,x0:x1]
    im=cv2.resize(im,(W,int(W*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{p[0]}:{f}/{n}',(6,20),0,.6,(0,255,255),2); A.append(im)
H=max(a.shape[0] for a in A); A=[np.vstack([a,np.zeros((H-a.shape[0],W,3),np.uint8)]) for a in A]
while len(A)%C: A.append(np.zeros_like(A[0]))
cv2.imwrite(o,np.vstack([np.hstack(A[i:i+C]) for i in range(0,len(A),C)]),[1,90])
