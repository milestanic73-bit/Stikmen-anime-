#!/bin/bash
# draws the full size film of every shot as soon as its key frames are there; ends when out/shots/stop exists
cd "$(dirname "$0")/.."; rm -f out/shots/stop
while [ ! -e out/shots/stop ]; do for n in $(python3 -c "import sys; sys.path.insert(0,'tools'); import plan; print(*dict.fromkeys(c['n'] for c in plan.CUTS))"); do [ -e out/shots/stop ] && break; python3 tools/shots.py $n | grep -v "has\|no key"; done; sleep 15; done >> out/log/comps.log 2>&1
