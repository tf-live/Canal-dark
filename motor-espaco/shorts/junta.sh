#!/bin/bash
# junta os planos de um Short e poe o som: junta.sh <nome> <saida.mp4>
set -e
D=/home/claude/work/starship/shorts/$1; ls $D/planos/[0-9][0-9]_*.mp4 | grep -v tmp | sed "s/^/file '/; s/$/'/" > $D/lista.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/lista.txt -c copy $D/mudo.mp4
ffmpeg -v error -y -i $D/mudo.mp4 -i $D/final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -metadata:s:a:0 language=por "$2"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate:format=duration,size -of csv=p=0 "$2"
