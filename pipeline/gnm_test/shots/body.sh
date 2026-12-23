T=/tmp/claude-0/s/780789901600/scratchpad/topuria; cd $T/bw/src; export OPUS_WORK=$T/bw
[ "$1" = full ] && for s in s1_base s2_sculpt s4_gear s5_shorts; do python3 $s.py 2>&1 | grep -E "rror" ; done
timeout 110 python3 f2_join.py bold --shot --stop >$T/bw/g.log 2>&1; grep -hE "rror" $T/bw/g.log; cp $T/bw/out/f2_g.jpg $T/g_bold.jpg
