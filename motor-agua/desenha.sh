#!/bin/bash
# desenha ate acabar; se o processo cair, comeca de novo do plano que faltou
cd /home/claude/factory/agua
for v in $(seq 1 40); do OMP_NUM_THREADS=1 python3 filme.py render >> /home/claude/work/itaipu/render_$1.log 2>&1 && break; echo "caiu, volta $v $(date +%H:%M:%S)" >> /home/claude/work/itaipu/render_$1.log; sleep 4; done
echo "FIM $(date +%H:%M:%S)" >> /home/claude/work/itaipu/render_$1.log
