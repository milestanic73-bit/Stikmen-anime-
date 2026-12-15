set -e
cd /home/claude/proj/out
mkdir -p n720; : > list.txt
for f in shots/*.mp4; do b=$(basename $f); h=$(ffprobe -v error -select_streams v -show_entries stream=height -of csv=p=0 $f)
  if [ "$h" != "1280" ]; then [ -f n720/$b ] && [ n720/$b -nt $f ] || ffmpeg -y -v error -i $f -vf scale=720:1280:flags=lanczos -r 30 -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p n720/$b; echo "file 'n720/$b'" >> list.txt
  else echo "file '$f'" >> list.txt; fi; done
ffmpeg -y -v error -f concat -safe 0 -i list.txt -c copy all720.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 all720.mp4
ffmpeg -y -v error -i all720.mp4 -i /home/claude/vo/vo_final.wav -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.4" -r 30 -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart OneCoin_DE_final.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 OneCoin_DE_final.mp4
