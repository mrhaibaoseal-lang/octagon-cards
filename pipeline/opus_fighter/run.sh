#!/bin/bash
# 全流程重跑：OPUS_WORK=<工作資料夾> [FROM=4] ./run.sh
F='error|trace|line [0-9]'; S=${FROM:-1}; cd "$(dirname "$0")"
[ $S -le 1 ] && python3 s1_base.py 2>&1 | grep -iE "$F"
[ $S -le 2 ] && python3 s2_sculpt.py 2>&1 | grep -iE "$F"
[ $S -le 4 ] && python3 s4_gear.py 2>&1 | grep -iE "$F"
[ $S -le 5 ] && python3 s5_shorts.py 2>&1 | grep -iE "$F"
[ $S -le 6 ] && python3 s6_bake.py 2>&1 | grep -iE "$F"
for n in Head Body Shorts "GloveL GloveR Eye"; do python3 s7_paint.py $n 2>&1 | grep -iE "$F" & done; wait
