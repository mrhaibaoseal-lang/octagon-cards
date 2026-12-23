# Topuria 貼圖：身體左右、短褲、手套；頭的貼圖不重畫
. /home/user/assets/env_tp.sh; B=/home/user/octagon-cards/pipeline/gnm_test/body; export PYTHONPATH=$B; cd /home/user/assets/tp; rm -f v3/lit_*
for a in "Body 2048" "Shorts 1024" "GloveL 1024" "GloveR 1024"; do $PY $B/p0_tex.py $a & done; wait
# 每個部位先跑一張把光算好存檔，再跑其餘
for j in "Body bold L H|Body bold L S|Shorts bold L H|Shorts bold L S" "GloveL bold L H|GloveL bold L S|GloveR bold L H|GloveR bold L S" "Shorts bold R H|Shorts bold R S|GloveL bold R H|GloveL bold R S" "GloveR bold R H|GloveR bold R S"; do IFS='|' read -ra K <<< "$j"; for k in "${K[@]}"; do $PY $B/p1c_paint.py $k & done; wait; done
