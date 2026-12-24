#!/bin/bash
# stills.sh "idx,idx|all" frac outdir : stills in 4 parallel browsers, grouped by location
python3 - "$1" "$2" "$3" <<'P'
import json,sys,subprocess
S=json.load(open('www/shots.json')); w=range(len(S)) if sys.argv[1]=='all' else [int(x) for x in sys.argv[1].split(',')]
g={}
for i in w: g.setdefault(S[i]['variant'],[]).append(i)
L=[[],[],[],[]]
for v in sorted(g,key=lambda v:-len(g[v])): min(L,key=lambda l:sum(len(x)+5 for x in l)).append(g[v])
P=[subprocess.Popen(['bash','-c',';'.join('node still.mjs shots.json %s %s %s 540 960'%(','.join(map(str,x)),sys.argv[2],sys.argv[3]) for x in l)],stdout=subprocess.PIPE,text=True) for l in L if l]
for p in P:
    for q in p.communicate()[0].splitlines():
        if 'ERR' in q or 'LOG' in q: print(q[:250])
P
