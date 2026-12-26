# try.py out "loc:cam,loc:cam:frac..." [w h]: quick stills of single shots without the final spec
import json,sys,subprocess,glob,os,shutil
from PIL import Image
o=sys.argv[1]; L=[x.split(':') for x in sys.argv[2].split(',')]; w,h=(sys.argv[3:5] if len(sys.argv)>3 else ('432','768')); cols=int(sys.argv[5]) if len(sys.argv)>5 else 5
S=[dict(t0=i*2+float(x[3] if len(x)>3 else 0),t1=i*2+float(x[3] if len(x)>3 else 0)+1.2,mod='storm',variant=x[0],cam=x[1],nohud=1,nocap=1,alarm=1 if x[0]=='pit' else 0,frost=.75 if x[1]=='frost' else 0,f=float(x[2]) if len(x)>2 else .6) for i,x in enumerate(L)]; json.dump(S,open('www/try.json','w'))
shutil.rmtree('/tmp/claude-0/s/807067845185/scratchpad/tryw',True); g={}
for i,s in enumerate(S): g.setdefault(s['variant'],[]).append(i)
Q=[[],[],[],[]]
for v in sorted(g,key=lambda v:-len(g[v])): min(Q,key=lambda l:sum(len(x)+4 for x in l)).append(g[v])
P=[subprocess.Popen(['bash','-c',';'.join('node still.mjs try.json %d %s /tmp/claude-0/s/807067845185/scratchpad/tryw %s %s'%(i,S[i]['f'],w,h) for x in l for i in x) if len(l)<1 else ';'.join('node still.mjs try.json %s %s /tmp/claude-0/s/807067845185/scratchpad/tryw %s %s'%(','.join(map(str,[i for i in x if S[i]['f']==f])),f,w,h) for x in l for f in sorted({S[i]['f'] for i in x}))],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) for l in Q if l]
for p in P:
    for q in p.communicate()[0].splitlines():
        if 'ERR' in q or 'LOG' in q or 'rror' in q or 'ms' in q and int(q.split()[-1][:-2])>6000: print(q[:400])
f=sorted(glob.glob('/tmp/claude-0/s/807067845185/scratchpad/tryw/*')); ims=[Image.open(p) for p in f]; W,H=ims[0].size; X=Image.new('RGB',(W*min(cols,len(ims)),H*((len(ims)+cols-1)//cols)))
for i,m in enumerate(ims): X.paste(m,(i%cols*W,i//cols*H))
X.save(o,quality=88)
