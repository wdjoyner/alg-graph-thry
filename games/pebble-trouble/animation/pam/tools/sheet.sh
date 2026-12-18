#!/bin/bash
# sheet.sh VIDEO OUT.png COLUMNS t1 t2 ...   a contact sheet of the frames at those seconds
#   W=480 ./sheet.sh ...   sets each frame's width (default 640)
V=$1; O=$2; C=$3; shift 3; i=0; ins=""; d=$(mktemp -d)
for t in "$@"; do ffmpeg -v error -y -ss $t -i "$V" -frames:v 1 -vf "scale=${W:-640}:-1,drawtext=text='$t':x=6:y=6:fontsize=16:fontcolor=black:box=1:boxcolor=white@0.7" $d/$i.png; ins="$ins -i $d/$i.png"; i=$((i+1)); done
ffmpeg -v error -y $ins -filter_complex "concat=n=$i:v=1,tile=${C}x$(( (i+C-1)/C ))" -frames:v 1 "$O"
