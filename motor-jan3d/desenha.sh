#!/bin/sh
# desenha todos os planos do filme ($1 = bichos ou carnaval); os planos dos bonecos esperam ficar prontos. Se cair, rode de novo.
cd /home/claude/factory/jan3d; export VIDEO=$1; L=/home/claude/work/jan3d/$1/filme.log
while true; do
  nice -n 4 python3 filme.py render >> $L 2>/dev/null
  n=$(python3 filme.py tempos 2>/dev/null | grep -vc ABERTURA); f=$(ls /home/claude/work/jan3d/$1/video/[0-9]*.mp4 2>/dev/null | grep -vc tmp)
  echo "feitos $f de $n $(date +%T)" >> $L; [ "$f" -ge "$n" ] && break; sleep 30
done
echo FIM >> $L
