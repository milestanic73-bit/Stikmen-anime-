"""tear.py NAMES...: torn in-betweens = more fine detail in a small block than in the two traced key pictures beside it"""
import subprocess, numpy as np, sys, cv2, os, json
R = os.path.dirname(os.path.abspath(__file__)) + '/../out/'; W,H=540,960
for n in sys.argv[1:]:
    if not os.path.exists(R+f'shots/{n}.mp4'): continue
    m=json.load(open(R+f'seq/{n}/meta.json')); T=np.array(m['tt'] or [i/m['k'] for i in range(m['n'])] if m.get('tt') else [i/m['k'] for i in range(m['n'])])*30
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',R+f'shots/{n}.mp4','-vf',f'scale={W}:{H}:flags=area','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout; a=np.frombuffer(r,np.uint8).reshape(-1,H,W).astype(np.float32); E=[]
    for f in a: g=np.sqrt(f+4); h=np.abs(g-cv2.GaussianBlur(g,(0,0),1.0)); E.append(cv2.resize(h,(W//15,H//15),interpolation=cv2.INTER_AREA))
    E=np.stack(E); M=np.stack([cv2.dilate(e,np.ones((5,5),np.uint8)) for e in E]); N=len(E); out=[]; near=lambda t:int(np.clip(round(t),0,N-1))
    for f in range(N):
        i=int(np.clip(np.searchsorted(T,f+1e-6)-1,0,len(T)-2)); p,q=near(T[i]),near(T[i+1])
        if f in (p,q): continue
        s=np.clip(E[f]-1.15*np.maximum(M[p],M[q])-.02,0,None); y,x=np.unravel_index(s.argmax(),s.shape); out.append((float(np.sort(s.ravel())[-10:].sum()),f,x*15,y*15))
    o=sorted(out,reverse=True)[:5]; print(n,N,'keys',len(T),' '.join(f'f{f}:{v:.2f}@{x*2},{y*2}' for v,f,x,y in o),flush=True)
