#!/bin/bash
# render queue: every line of out/queue.txt = "set_x.py NAMES W H SPP THREADS"; appended lines are picked up while it runs. "stop" ends it
cd "$(dirname "$0")/../blender"; PY=${PY:-python3}; N=${N:-}; Q=../out/queue$N.txt; L=../out/log; mkdir -p $L; touch $Q; i=0
while true; do
  n=$(wc -l < $Q); if [ $i -ge $n ]; then sleep 5; continue; fi
  i=$((i+1)); l=$(sed -n "${i}p" $Q); [ -z "$l" ] && continue; [ "$l" = stop ] && break; set -- $l
  echo "$(date -u +%H:%M) START $l" >> $L/queue$N.log; nice -n 5 $PY $1 run $2 $3 $4 $5 $6 > $L/q$N$i.log 2>&1; echo "$(date -u +%H:%M) END $? $l" >> $L/queue$N.log
done
