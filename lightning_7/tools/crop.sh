#!/bin/bash
# full-size look: crop.sh set_x.py NAME t  -> out/stills/big_NAME.jpg (720x1280, 4 samples)
cd "$(dirname "$0")/../blender"; PY=${PY:-/tmp/claude-0/s/807067845185/scratchpad/bv/bin/python}; while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt 4 ]; do sleep 2; done; timeout ${T:-200} $PY $1 still $2 $3 ${W:-720} ${H:-1280} ${SPP:-4} 2 > ../out/log/crop_$2.log 2>&1; grep -E "Error|line [0-9]+, in" ../out/log/crop_$2.log | grep -v CUEW | tail -4; cp $(ls -t ../out/stills/$2_*_$3.jpg | head -1) ../out/stills/big_$2.jpg
