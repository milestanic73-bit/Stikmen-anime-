#!/bin/bash
# quick look: st.sh set_x.py "names times" ["names times" ...]   env: S="252 448 4 2" OUT=file.jpg F=scale   (groups run side by side)
cd "$(dirname "$0")/../blender"; PY=${PY:-$(ls /tmp/claude-0/s/*/scratchpad/bv/bin/python ../../.bv/bin/python 2>/dev/null | head -1)}; S=${S:-252 448 4 2}; OUT=${OUT:-../out/stills/_mont.jpg}; F=${F:-1.4}; X=$1; shift; M=$(mktemp); touch $M; k=0
room() { while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt 4 ] || [ "$(pgrep -fc 'set_[a-z0-9]*.py still')" -ge ${MAX:-4} ]; do sleep 2; done; }
for g in "$@"; do k=$((k+1)); [ $k -gt 1 ] && sleep 9; room; (timeout ${T:-115} $PY $X still $g $S > ../out/log/st$k.log 2>&1; grep -E "Error|line [0-9]+, in" ../out/log/st$k.log | grep -v CUEW | tail -4) & done; wait
python3 -I - "$M" "$OUT" "$F" "$@" <<'P'
import sys, os, glob, cv2, numpy as np
M, OUT, F = sys.argv[1], sys.argv[2], float(sys.argv[3]); L = []; t0 = os.path.getmtime(M)
for g in sys.argv[4:]:
    n, t = g.split()[:2]
    for a in n.split(','):
        for b in t.split(','): L += sorted(f for f in glob.glob(f'../out/stills/{a}_*_{b}.jpg') if os.path.getmtime(f) >= t0)
im = [cv2.imread(f) for f in L]; print(' '.join(os.path.basename(f)[:-4] for f in L))
if im: h = max(i.shape[0] for i in im); im = [cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, 4, cv2.BORDER_CONSTANT) for i in im]; r = [np.hstack(im[i:i + 6]) for i in range(0, len(im), 6)]; w = max(x.shape[1] for x in r); cv2.imwrite(OUT, cv2.resize(np.vstack([cv2.copyMakeBorder(x, 0, 4, 0, w - x.shape[1], cv2.BORDER_CONSTANT) for x in r]), None, fx=F, fy=F, interpolation=cv2.INTER_AREA if F < 1 else cv2.INTER_LINEAR))
P
rm -f $M
