"""alt.py [names]: light that jumps from frame to frame (every second frame darker or redder): per shot, in the finished films of the shots; also by area (6x10 blocks)"""
import sys, glob, os, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+os.environ.get('FILM','ankle')+'/out/shots/'
def one(f):
    W,H=12,20; p=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',f,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    F=np.frombuffer(p,np.uint8).reshape(-1,H,W,3).astype(np.float32); n=len(F); m=F.mean((1,2)); d=m[1:-1]-(m[:-2]+m[2:])/2; s=np.abs(m[2:]-m[:-2])/2; z=np.abs(d).max(1)-s.max(1)
    D=F[1:-1]-(F[:-2]+F[2:])/2; S=np.abs(F[2:]-F[:-2])/2; Z=(np.abs(D).max(3)-S.max(3)).reshape(n-2,-1); q=np.sort(Z,1)[:,::-1][:,int(W*H*.12)]
    # alternating: sign changes of d
    sg=np.sign(d.mean(1))*(np.abs(d).max(1)>1.2); run=0; best=0
    for i in range(1,len(sg)):
        run=run+1 if sg[i]*sg[i-1]<0 else 0; best=max(best,run)
    return os.path.basename(f)[:-4],n,float(z.max()),int(z.argmax()+1),float(q.max()),int(q.argmax()+1),best
N=sys.argv[1:]; L=[R+n+'.mp4' for n in N] if N else sorted(glob.glob(R+'*.mp4'))
with TP(4) as ex: O=list(ex.map(one,L))
for o in sorted(O,key=lambda o:-(o[6]*3+o[2])): 
    if o[2]>1.5 or o[6]>=3 or o[4]>6 or N: print('%-4s n %2d  whole picture %.1f (frame %d)  12%% of blocks %.1f (frame %d)  alternating run %d'%o)
