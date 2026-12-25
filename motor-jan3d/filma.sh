#!/bin/sh
# filma tudo que falta do video $1 (b ou c); se cair, rode de novo
cd /home/claude/factory/jan3d
V=bichos; [ "$1" = c ] && V=carnaval
[ "$1" = b ] && python3 rato_b.py filma tudo >> /home/claude/work/jan3d/$V/toon.log 2>&1
python3 toon_$1.py filma tudo >> /home/claude/work/jan3d/$V/toon.log 2>&1
echo FIM >> /home/claude/work/jan3d/$V/toon.log
