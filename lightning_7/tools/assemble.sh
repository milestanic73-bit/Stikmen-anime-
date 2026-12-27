#!/bin/bash
# HIT 7 TIMES: segments of edit.py + out/mix.wav -> out/hit_7_times_v2.mp4 (OUT=name) (H.264 ~10 Mbps, -14 LUFS, faststart). AUDIO_ONLY=1 swaps only the sound
set -e
D=$(cd "$(dirname "$0")/.." && pwd); cd "$D/out"; O=${OUT:-hit_7_times_v2.mp4}
L(){ ffmpeg -hide_banner -i "$1" -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'; }
# measured gain to -14 LUFS, limiter, once more to hit the number exactly
G=$(python3 -c "print(round(-14 - ($(L mix.wav)), 2))"); AF="alimiter=limit=0.89:attack=3:release=60:level=0"
for i in 1 2 3; do ffmpeg -v error -y -i mix.wav -af "volume=${G}dB,$AF" -ar 48000 -c:a pcm_s16le mix14.wav; I=$(L mix14.wav); G=$(python3 -c "print(round($G - 14 - ($I), 2))"); done
if [ -n "$AUDIO_ONLY" ]; then
  ffmpeg -v error -y -i $O -i mix14.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart new.mp4 && mv new.mp4 $O
else
  ls segs/seg_*.mp4 | sort | sed "s/^/file '/;s/$/'/" > segs.txt; ffmpeg -v error -y -f concat -safe 0 -i segs.txt -c copy video.mp4
  ffmpeg -v error -y -i video.mp4 -i mix14.wav -map 0:v -map 1:a -c:v libx264 -preset ${PRE:-slow} -profile:v high -b:v 10M -maxrate 13M -bufsize 20M -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart $O
fi
echo "LUFS $(L $O)"; ffprobe -v error -show_entries format=duration,bit_rate,size -of default=nw=1 $O
