# zoo.py out name[:jaw[:walk]] ... : contact sheet of model views
import json,sys,subprocess,os
from PIL import Image
o=sys.argv[1]; S=[]; V=[([0,.08],0),([.7,.15],0),([1.35,.1],0),([-2.4,.2],0),([.25,.05,2.4,.33,.12],0),([1.0,.0,2.6,.33,.12],0)]
for n in sys.argv[2:]:
    for i,(a,p) in enumerate(V): S.append(dict(t0=len(S),t1=len(S)+1,mod='zoo',variant=n,a=a,p=.1+i*.17,nohud=1,nocap=1))
json.dump(S,open('www/zoo.json','w')); os.makedirs('/tmp/zoo',exist_ok=True)
r=subprocess.run(['node','still.mjs','zoo.json',','.join(map(str,range(len(S)))),'0.5','/tmp/zoo','640','640'],capture_output=True,text=True); print(r.stdout[-600:],r.stderr[-600:])
import glob; f=sorted(glob.glob('/tmp/zoo/*'),key=os.path.getmtime)[-len(S):]; w=640; X=Image.new('RGB',(w*3,w*(len(S)//3)))
for i,p in enumerate(sorted(f)): X.paste(Image.open(p).resize((w,w)),((i%3)*w,(i//3)*w))
X.save(o,quality=88)
