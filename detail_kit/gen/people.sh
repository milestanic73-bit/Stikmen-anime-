#!/bin/bash
# people.sh Male_Adult_01 m002 [Adults|Professions] : fetch a Rocketbox person (Microsoft, MIT licence) and turn its TGA maps into jpg/png
set -e; cd "$(dirname "$0")/../assets/people"; N=$1; P=$2; K=${3:-Adults}; M=https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Avatars/$K/$N
mkdir -p $N; cd $N; T=$(mktemp -d)
curl -sf -m 100 -o body.fbx $M/Export/${N}_facial.fbx || curl -sf -m 100 -o body.fbx $M/Export/$N.fbx
for m in body_color body_normal body_specular head_color head_normal head_specular opacity_color; do ( curl -sf -m 100 -o $T/$m.tga $M/Textures/${P}_$m.tga && { [ $m = opacity_color ] && ffmpeg -v error -y -i $T/$m.tga $m.png || ffmpeg -v error -y -i $T/$m.tga -q:v 3 $m.jpg; } || echo "no $m" ) & done; wait; rm -r $T; ls -la | awk '{print $5,$9}'
