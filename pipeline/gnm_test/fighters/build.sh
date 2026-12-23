# 全身重建：bash build.sh（約 3 分鐘）。先跑完頭（../makhachev/README.md），工作資料夾要有 v3/bold.glb、bold_v.npz、v2/alb.npz、e1_bold.py、d3.py、beard.npz
set -e
. "$(dirname "$0")/env.sh"; B=/home/user/octagon-cards/pipeline/gnm_test/body; export PYTHONPATH=$B
for s in s1_base s2_sculpt s4_gear s5_shorts; do run $s.py; done; run f2_join.py bold
cd $OPUS_WORK/..; for a in "Body 2048" "Shorts 2048" "GloveL 1024" "GloveR 1024"; do $PY $B/p0_tex.py $a & done; wait
for j in "Body bold L H|Body bold L S" "Shorts bold R H|Shorts bold R S" "GloveL bold R H|GloveL bold R S" "GloveR bold R H|GloveR bold R S"; do $PY $B/p1c_paint.py ${j%|*} & $PY $B/p1c_paint.py ${j#*|} & wait; done
$PY $B/p2_head.py L & $PY $B/p2_head.py R & wait
