#!/bin/bash
# review.sh video.mp4 outdir [t0 t1]: contact sheets with a frame every 0.5 s (40 per sheet)
mkdir -p "$2"; ffmpeg -v error -y ${3:+-ss $3 -to $4} -i "$1" -vf "fps=2,scale=240:-1,drawtext=text='%{eif\:(t+${3:-0})*10\:d}':x=5:y=5:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=10x4" "$2/s_%02d.jpg"
