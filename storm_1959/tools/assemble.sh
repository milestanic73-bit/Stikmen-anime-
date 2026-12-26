#!/bin/bash
# HE FELL INTO A STORM: concat rendered shot segments + mix -> out/he_fell_into_a_storm.mp4 (H.264 ~10 Mbps, -14 LUFS, faststart)
set -e
D=$(cd "$(dirname "$0")/.." && pwd); cd "$D/out"
ls segs/seg_*.mp4 | grep -v tmp | sort | sed "s/^/file '/;s/$/'/" > segs.txt
ffmpeg -v error -y -f concat -safe 0 -i segs.txt -c copy video.mp4
# measured gain to -14 LUFS, then limiter
I=$(ffmpeg -hide_banner -i mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14 - ($I), 2))")
ffmpeg -v error -y -i mix.wav -af "volume=${G}dB,alimiter=limit=0.89:level=0" -ar 48000 -c:a pcm_s16le mix14.wav
I2=$(ffmpeg -hide_banner -i mix14.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}')
G2=$(python3 -c "print(round(-14 - ($I2), 2))")
ffmpeg -v error -y -i mix.wav -af "volume=$(python3 -c "print($G+$G2)")dB,alimiter=limit=0.89:level=0" -ar 48000 -c:a pcm_s16le mix14.wav
# AUDIO_ONLY=1: keep the finished picture, swap the sound
if [ -n "$AUDIO_ONLY" ]; then
  ffmpeg -v error -y -i he_fell_into_a_storm.mp4 -i mix14.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart new.mp4 && mv new.mp4 he_fell_into_a_storm.mp4
else
ffmpeg -v error -y -i video.mp4 -i mix14.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 10M -maxrate 12M -bufsize 20M -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 256k -shortest -movflags +faststart he_fell_into_a_storm.mp4
fi
ffmpeg -hide_banner -i he_fell_into_a_storm.mp4 -af ebur128=framelog=quiet -f null - 2>&1 | grep "I:" | tail -1
ffprobe -v error -show_entries format=duration,bit_rate,size -of default=nw=1 he_fell_into_a_storm.mp4
