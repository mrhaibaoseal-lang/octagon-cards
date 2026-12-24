# 打中要碰到、腳不拖地、手臂讓開。接在 run.sh 後面跑；從 pre_touch.json（run.sh 的成品）開始
set -e; cd "$(dirname "$0")"; export W=64 H=64; [ -f pre_touch.json ] || cp site/duo_takes.json pre_touch.json; cp pre_touch.json site/duo_takes.json
node dumpn.cjs df.json back_t back_m high_t high_m; python3 fine.py pre_touch.json df.json site/duo_takes.json   # 轉身後踢的手、高踢蓄力的頭和手
node touch.cjs back teep high heel hook feint spinelb low ko     # 打中那一格真的碰到（設定在 touch.json）
B='block_m block_t'; node dumpn.cjs dp.json $B; cp site/duo_takes.json x.json; python3 pin.py x.json dp.json site/duo_takes.json $B
bash clr.sh high_m high_t spinelb_m spinelb_t; bash clr.sh $B ko_m ko_t; bash clr.sh ko_m
K='low_m low_t mid_m mid_t high_m high_t block_m block_t ko_m ko_t spinelb_m spinelb_t elbow_m elbow_t'; node dumpn.cjs d7.json $K; cp site/duo_takes.json x.json; python3 lift.py x.json d7.json site/duo_takes.json $K
node dumpn.cjs fin.json; python3 rom.py fin.json; python3 drag.py fin.json; node hit.cjs 1 $(for k in back teep high heel hook feint spinelb low ko upper elbow knee fly mid; do echo ${k}_m ${k}_t; done); bash chk.sh .05
