#!/bin/bash
# Rocketbox motion capture (MIT) -> assets/mocap/NAME.fbx   usage: bash gen/mocap.sh m_run_fast_01 m_crouch_in ...
D=$(cd "$(dirname "$0")/.." && pwd)/assets/mocap; mkdir -p "$D"; R=https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Animations
for a in "$@"; do [ -s "$D/$a.fbx" ] && continue; for s in xy static xyz; do curl -sf -m 60 -o "$D/$a.fbx" "$R/all_animations_max_motextr_$s/$a.max.fbx" && echo "$a ($s)" && break; done; [ -s "$D/$a.fbx" ] || echo "not found: $a"; done
