"""novel.py OUT.jpg [n1 n2 ..]: torn places in calculated pictures. every 16x16 block (half size) of an in-between picture must be found somewhere near in the picture before or after it; a block that is found in neither is new = torn. only shots with calculated pictures; sheet: the worst places, (before | this | after)"""
import sys, os, json, glob, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor as PP
cv2.setNumThreads(1); R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+os.environ.get('FILM','ankle')+'/out/'
def read(n):
    c=cv2.VideoCapture(R+f'shots/{n}.mp4'); L=[]
    while True:
        k,a=c.read()
        if not k: return L
        L.append(a)
def one(n):
    m=json.load(open(R+f'seq/{n}/meta.json')); L=read(n); N=len(L); tt=m.get('tt'); real={round(t*30) for t in tt} if tt else {round(i*30/m['k']) for i in range(m['n'])}
    G=[cv2.resize(cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(0,0),1.2),(540,960),interpolation=cv2.INTER_AREA) for a in L]; o=[]; B=16; r=44
    for t in range(1,N-1):
        if t in real: continue
        g=G[t]; best=(0,0,0); s_=[]
        for y in range(0,960-B+1,B):
            for x in range(0,540-B,B):
                b=g[y:y+B,x:x+B]; v=float(b.std())
                if v<7: continue
                y0,y1,x0,x1=max(0,y-r),min(960,y+B+r),max(0,x-r),min(540,x+B+r); e=1e9
                for q in (G[t-1],G[t+1]):
                    e=min(e,float(cv2.matchTemplate(q[y0:y1,x0:x1],b,cv2.TM_SQDIFF).min()))
                    if e<B*B*36: break
                e=(e/(B*B))**.5; s=max(0,e-6)*min(1,v/20.); s_.append(s)
                if s>best[0]: best=(s,x*2,y*2)
        q=np.sort(np.array(s_ or [0]))[::-1]; o.append((n,t,best[0],float(q[:6].mean()),best[1],best[2]))
    return o
if __name__=='__main__':
    out=sys.argv[1]; N=sys.argv[2:]
    if not N:
        for d in sorted(glob.glob(R+'seq/*/meta.json')):
            m=json.load(open(d)); n=d.split('/')[-2]
            if (m['k']!=30 or m.get('tt')) and os.path.exists(R+f'shots/{n}.mp4'): N.append(n)
    with PP(3) as ex: O=sum(ex.map(one,N),[])
    O.sort(key=lambda a:-a[3]); print(len(O),'calculated pictures'); print(' '.join(f'{a[0]}:{a[1]}={a[3]:.0f}/{a[2]:.0f}' for a in O[:60])); r=[]; C={}
    for a in O[:24]:
        n,t=a[:2]; C.setdefault(n,read(n)); L=C[n]; x0=int(np.clip(a[4]+16-150,0,1080-300)); y0=int(np.clip(a[5]+16-150,0,1920-300)); q=np.hstack([L[i][y0:y0+300,x0:x0+300] for i in (t-1,t,t+1)]); cv2.putText(q,f'{n} f{t} {a[3]:.0f}',(6,24),0,.8,(0,255,0),2); r.append(cv2.copyMakeBorder(q,2,2,2,8,cv2.BORDER_CONSTANT))
    while len(r)%3: r.append(np.zeros_like(r[0]))
    cv2.imwrite(out,np.vstack([np.hstack(r[i:i+3]) for i in range(0,len(r),3)]),[1,84])
