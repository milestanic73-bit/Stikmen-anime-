#!/usr/bin/env bash
# Blender as a Python module + procedural textures + the cast. Idempotent (finished parts are skipped).
set -e; cd "$(dirname "$0")"
[ -x .bv/bin/python ] && .bv/bin/python -c "import bpy" 2>/dev/null || { python3 -m venv .bv; .bv/bin/pip install -q bpy==5.2.6 numpy; }   # needs Python 3.13
ln -sfn ../../engine_3d/node_modules proj/node_modules; mkdir -p tex assets/people
need() { for n in "$@"; do [ -f "tex/${n}_col.png" ] || printf '%s,' "$n"; done | sed 's/,$//'; }
A=$(need rock wood litter moss metal stone concrete brick); B=$(need rust mud soil bark cloth paint)
if [ -n "$A$B" ] || [ ! -f tex/fallen.png ] || [ ! -f tex/leafAtlas.png ]; then
  cd proj; python3 -m http.server 8795 >/dev/null 2>&1 & SRV=$!; trap 'kill $SRV 2>/dev/null || true' EXIT; sleep 1
  P=(); [ -n "$A" ] && { node export_tex.mjs 2048 "$A" & P+=($!); }; [ -n "$B" ] && { node export_tex.mjs 2048 "$B" & P+=($!); }
  for p in "${P[@]}"; do wait "$p"; done
  [ -f ../tex/fallen.png ] && [ -f ../tex/leafAtlas.png ] || { node export_atlas.mjs && python3 ../gen/fern.py; }
  cd ..
fi
while read -r n p k; do [ -f "assets/people/$n/body.fbx" ] || ./gen/people.sh "$n" "$p" "$k" >/dev/null; done < gen/cast.txt
[ -f assets/people/Ranger_01/body.fbx ] || python3 gen/ranger_tex.py >/dev/null   # US park ranger: own uniform painted on Security_Male_01
[ -f assets/people/Ranger_Young/body.fbx ] || python3 gen/young.py >/dev/null   # the same man at 30
[ -f assets/people/Marshal_01/body.fbx ] || python3 ../new3/ankle/blender/marshal_tex.py >/dev/null   # a man in one dark field jacket
ls assets/mocap/*.fbx >/dev/null 2>&1 || ./gen/mocap.sh $(grep -v '^#' gen/mocap.txt) || true
echo "detail kit ready"
