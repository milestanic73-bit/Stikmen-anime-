#!/bin/bash
# render_all.sh [workers]: every shot to ../out/segs, one browser per run of shots in the same location (skips finished ones)
cd "$(dirname "$0")"; python3 - > /tmp/claude-0/s/807067845185/scratchpad/runs.txt <<'P'
import json,os
S=json.load(open('www/shots.json')); R=[]
for i,s in enumerate(S):
    if R and S[R[-1][0]]['variant']==s['variant'] and i-R[-1][0]<5: R[-1][1]=i
    else: R.append([i,i])
R=[r for r in R if any(not os.path.exists('../out/segs/seg_%03d.mp4'%i) for i in range(r[0],r[1]+1))]
R.sort(key=lambda r:-(S[r[1]]['t1']-S[r[0]]['t0'])); print('\n'.join('%d %d'%tuple(r) for r in R))
P
xargs -P "${1:-4}" -L1 sh -c 'node render.mjs shots.json $0 $1 ../out/segs' < /tmp/claude-0/s/807067845185/scratchpad/runs.txt
