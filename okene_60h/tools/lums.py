"""lums.py NAMES ... mean brightness of every frame of the finished films: it must be steady unless fire or lightning explains it"""
import subprocess, numpy as np, sys, os
D = os.path.dirname(os.path.abspath(__file__)) + '/../out/shots/'
for n in sys.argv[1:]:
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',D+n+'.mp4','-vf','scale=54:96','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout; a=np.frombuffer(r,np.uint8).reshape(-1,96,54).mean((1,2))/255
    d=np.abs(np.diff(a,2))/2; print(n,'mean',a.mean().round(3),'jitter % mean',(100*d.mean()/a.mean()).round(1),'max',(100*d.max()/a.mean()).round(1),' '.join(f'{100*v:.0f}' for v in a))
