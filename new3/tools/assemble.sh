#!/bin/bash
# tools/assemble.sh FILM: parts of edit.py + FILM/out/mix.wav -> FILM/out/$OUT (H.264 ~10 Mbps, -14 LUFS, faststart). PARTS=8 parts, JOBS=3 at a time; NOPIC=1 keeps the parts; AUDIO_ONLY=1 swaps only the sound
set -e
T=$(cd "$(dirname "$0")" && pwd); D=$T/../$1; mkdir -p "$D/out/segs"; cd "$D/out"; O=${OUT:-$1.mp4}; N=${PARTS:-8}
L(){ ffmpeg -hide_banner -i "$1" -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'; }
[ -n "$NOPIC$AUDIO_ONLY" ] || seq 0 $((N-1)) | xargs -P ${JOBS:-3} -I{} python3 $T/edit.py $1 seg {} $N
# measured gain to -14 LUFS, limiter, once more to hit the number exactly
G=$(python3 -c "print(round(-14 - ($(L mix.wav)), 2))"); AF="aresample=192000,alimiter=limit=0.77:attack=3:release=60:level=0,aresample=48000"
for i in 1 2 3; do ffmpeg -v error -y -i mix.wav -af "volume=${G}dB,$AF" -ar 48000 -c:a pcm_s16le mix14.wav; I=$(L mix14.wav); G=$(python3 -c "print(round($G - 14 - ($I), 2))"); done
if [ -n "$AUDIO_ONLY" ]; then
  ffmpeg -v error -y -i $O -i mix14.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart new.mp4 && mv new.mp4 $O
else
  ls segs/seg_*.mp4 | sort | sed "s/^/file '/;s/$/'/" > segs.txt; ffmpeg -v error -y -f concat -safe 0 -i segs.txt -c copy video.mp4
  ffmpeg -v error -y -i video.mp4 -i mix14.wav -map 0:v -map 1:a -c:v libx264 -preset ${PRE:-slow} -profile:v high -b:v 10M -maxrate 13M -bufsize 20M -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart $O
fi
echo "LUFS $(L $O)"; ffprobe -v error -show_entries format=duration,bit_rate,size -of default=nw=1 $O
