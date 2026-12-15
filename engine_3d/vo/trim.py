import numpy as np, json, soundfile as sf
A=json.load(open('align.json'))
out=[]; sents=[]; t_new=0.0; sr=44100
def xf(seg, n=220):
    seg=seg.copy(); n=min(n,len(seg)//2)
    if n>0: seg[:n]*=np.linspace(0,1,n); seg[-n:]*=np.linspace(1,0,n)
    return seg
for pi,part in enumerate(['p1','p2']):
    a,sr=sf.read(part+'.wav'); S=A[part]['sents']; sil=A[part]['sil']
    T1=len(a)/sr
    bounds={}
    for k in range(len(S)-1):
        bounds[round(S[k]['t1'],3)]= 'para' if S[k+1]['para']!=S[k]['para'] else 'sent'
    # list of cut intervals (silences) with target gap
    cuts=[]
    for s0,s1 in sil:
        d=s1-s0
        if s0<0.05: cuts.append((s0,s1,0.0)); continue
        if s1>T1-0.05: cuts.append((s0,s1,0.0)); continue
        kind=bounds.get(round(s0,3))
        tgt={'para':0.22,'sent':0.14}.get(kind,0.08)
        cuts.append((s0,s1,min(d,tgt)))
    # build piecewise map
    pos=0.0; segs=[]; mp=[]  # mp: (orig_t, new_t)
    for s0,s1,g in cuts:
        if s0>pos:
            segs.append(('a',pos,s0))
        keep=g
        segs.append(('g',s0,s1,keep))
        pos=s1
    if pos<T1: segs.append(('a',pos,T1))
    base=t_new
    def mapt(t):
        nt=base; 
        for sg in segs:
            if sg[0]=='a':
                if t<=sg[2]: return nt+max(0,t-sg[1])
                nt+=sg[2]-sg[1]
            else:
                if t<=sg[2]:
                    # inside silence: proportional
                    return nt+ (t-sg[1])/(sg[2]-sg[1]+1e-9)*sg[3]
                nt+=sg[3]
        return nt
    for sg in segs:
        if sg[0]=='a':
            out.append(xf(a[int(sg[1]*sr):int(sg[2]*sr)]))
        else:
            n=int(sg[3]*sr)
            if n>0:
                # keep the quietest middle portion of the original silence (room tone) instead of digital zero
                mid=(sg[1]+sg[2])/2; s=int(mid*sr)-n//2
                out.append(xf(a[s:s+n]*0.5))
    for s in A[part]['sents']:
        sents.append({'text':s['text'],'part':part,'para':s['para']+(0 if part=='p1' else 1000),'t0':round(mapt(s['t0']),3),'t1':round(mapt(s['t1']),3)})
    t_new=mapt(T1)
    if pi==0:
        out.append(np.zeros(int(0.25*sr))); t_new+=0.25
y=np.concatenate(out); sf.write('vo_trim.wav',y,sr)
print('new dur',len(y)/sr, 'mapped end', t_new)
json.dump(sents,open('sents.json','w'),ensure_ascii=False,indent=0)
