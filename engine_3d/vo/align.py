import numpy as np, re, json, subprocess, soundfile as sf
def load(f):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.mp3','-ar','44100','-ac','1',f+'.wav'])
    a,sr=sf.read(f+'.wav'); return a,sr
def sentences(txt):
    txt=re.sub(r'\[[^\]]+\]\s*','',txt)
    paras=[p.strip() for p in txt.split('\n') if p.strip()]
    out=[]
    for pi,p in enumerate(paras):
        # split after . ! ? : (not inside numbers like 1.000 or 1,3) and also before quotes
        parts=re.split(r'(?<=[.!?:“])\s+(?=[A-ZÄÖÜ„0-9])',p)
        for s in parts:
            s=s.strip()
            if s: out.append({'text':s,'para':pi})
    return out
res={}
for part in ['p1','p2']:
    a,sr=load(part)
    sil=np.loadtxt(part+'.sil')
    sents=sentences(open(part+'.txt').read())
    n=len(sents); m=len(sil)
    chars=np.array([len(re.sub(r'[^\wäöüßÄÖÜ]','',s['text']))+3 for s in sents],float)
    T0=0.0; T1=len(a)/sr
    # leading/trailing silence
    if sil[0,0]<0.05: T0=sil[0,1]
    if sil[-1,1]>T1-0.05: T1=sil[-1,0]
    P=[(s0,s1) for s0,s1 in sil if s0>T0+0.05 and s1<T1-0.05]
    m=len(P)
    speech=(T1-T0)-sum(p[1]-p[0] for p in P)
    rate=speech/chars.sum()
    # DP over choosing n-1 pauses
    INF=1e18
    # cum speech time up to pause j start, minus pauses inside (approx: use time)
    pts=[T0]+[p[0] for p in P]  # segment ends candidates (pause starts)
    starts=[T0]+[p[1] for p in P]
    D=np.full((n,m+1),INF); back=np.zeros((n,m+1),int)
    def segcost(k,i,j,last):
        # sentence k spans from starts[i] to end (pts[j] or T1)
        st=starts[i]; en=T1 if last else pts[j]
        if en<=st: return INF
        inner=sum(P[q][1]-P[q][0] for q in range(i, (j-1) if not last else m) if q>=0 and P[q][0]>st and P[q][1]<en)
        dur=en-st-inner*0.7
        exp=rate*chars[k]
        c=((dur-exp)/max(exp,0.6))**2*4
        if not last: c-= min(P[j-1][1]-P[j-1][0],0.8)*3  # prefer long pauses as boundaries
        return c
    # D[k][j]: sentence k ends at pause index j (1..m) ; start index for k=0 is 0
    for j in range(1,m+1):
        D[0][j]=segcost(0,0,j,False)
    for k in range(1,n-1):
        for j in range(k+1,m+1):
            best=INF;bi=0
            for i in range(k,j):
                if D[k-1][i]>=INF: continue
                c=D[k-1][i]+segcost(k,i,j,False)
                if c<best: best=c;bi=i
            D[k][j]=best;back[k][j]=bi
    best=INF;bj=0
    for i in range(n-1,m+1):
        if D[n-2][i]>=INF: continue
        c=D[n-2][i]+segcost(n-1,i,m,True)
        if c<best: best=c;bj=i
    # backtrack
    ends=[bj]
    for k in range(n-2,0,-1):
        ends.append(back[k][ends[-1]])
    ends=ends[::-1]
    times=[]
    st=T0
    for k in range(n):
        if k<n-1:
            j=ends[k]; en=P[j-1][0]; nxt=P[j-1][1]
        else: en=T1; nxt=T1
        times.append((round(st,3),round(en,3)))
        st=nxt
    for s,(a0,a1) in zip(sents,times): s['t0']=a0; s['t1']=a1
    res[part]={'sents':sents,'dur':len(a)/sr,'sil':sil.tolist()}
    print(part,'rate',round(rate,4),'n',n,'m',m)
    for s in sents[:12]: print(f"{s['t0']:7.2f}-{s['t1']:7.2f} {s['text'][:70]}")
json.dump(res,open('align.json','w'),ensure_ascii=False,indent=0)
