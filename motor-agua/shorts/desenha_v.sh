#!/bin/bash
cd /home/claude/factory/agua/shorts
for n in "$@"; do for v in 1 2 3 4 5 6; do OMP_NUM_THREADS=1 python3 $n.py render >> /home/claude/work/itaipu/shorts/render_$n.log 2>&1 && break; sleep 3; done; done; echo "FIM $(date +%H:%M:%S)" >> /home/claude/work/itaipu/shorts/render_$n.log
