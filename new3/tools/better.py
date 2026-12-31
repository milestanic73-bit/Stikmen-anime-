"""better.py [n1 ..]: for every calculated picture of a shot repaired by between.py: which version holds together better, the untouched or the repaired one (measure of novel.py: blocks found neither before nor after)? writes the film anew from the better pictures; keeps shots_raw. prints how many go back"""
import sys, os, json, glob, cv2, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor as PP
cv2.setNumThreads(1); R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+os.environ.get('FILM','ankle')+'/out/'; B=16; r=44
def read(p):
    c=cv2.VideoCapture(p); L=[]
    while True:
        k,a=c.read()
        if not k: return L
        L.append(a)
gr=lambda a: cv2.resize(cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(0,0),1.2),(540,960),interpolation=cv2.INTER_AREA)
def score(g,nb,mask):
    s_=[0.]*8
    for y in range(0,960-B+1,B):
        for x in range(0,540-B,B):
            if not mask[y//B,x//B]: continue
            b=g[y:y+B,x:x+B]; v=float(b.std()); 
            if v<4: continue
            y0,y1,x0,x1=max(0,y-r),min(960,y+B+r),max(0,x-r),min(540,x+B+r); e=min(float(cv2.matchTemplate(q[y0:y1,x0:x1],b,cv2.TM_SQDIFF).min()) for q in nb); s_.append(max(0,(e/(B*B))**.5-3)*min(1,v/14.))
    q=np.sort(np.array(s_))[::-1]; return float(q[:6].mean())
def one(n):
    a,b=read(R+f'shots_raw/{n}.mp4'),read(R+f'shots/{n}.mp4'); N=min(len(a),len(b)); m=json.load(open(R+f'seq/{n}/meta.json')); tt=m.get('tt'); real={round(t*30) for t in tt} if tt else {round(i*30/m['k']) for i in range(m['n'])}; back=[]; txt=[]
    for t in range(1,N-1):
        if t in real: continue
        d=cv2.resize(np.abs(a[t].astype(np.int16)-b[t]).max(2).astype(np.float32),(540,960),interpolation=cv2.INTER_AREA); q=d[:960,:528].reshape(60,16,33,16).max((1,3))>14
        if q.sum()<2: continue
        q=cv2.dilate(q.astype(np.uint8),np.ones((3,3),np.uint8))>0; q=np.pad(q,((0,0),(0,1))); nb=[gr(b[t-1]),gr(b[t+1])]; u,v=score(gr(a[t]),nb,q),score(gr(b[t]),nb,q); txt.append(f'{t}:{u:.0f}/{v:.0f}')
        if u<v*.9 and v-u>=1.: back.append(t)
    if back and '--dry' not in sys.argv:
        p=R+f'shots/{n}.mp4'; o=p+'.new.mp4'; h,w=b[0].shape[:2]; x=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','10','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for t in range(len(b)): x.stdin.write((a[t] if t in back else b[t]).tobytes())
        x.stdin.close(); x.wait(); os.replace(o,p); open(R+f'shots_raw/{n}.mp4.done','w').write(str(os.path.getmtime(p)))
    return f'{n:4s} back to untouched: {back}   (untouched/repaired: '+' '.join(txt)+')'
if __name__=='__main__':
    N=[a for a in sys.argv[1:] if a[0]!='-'] or sorted(os.path.basename(p)[:-4] for p in glob.glob(R+'shots_raw/*.mp4'))
    with PP(3) as ex: [print(q,flush=True) for q in ex.map(one,N)]
