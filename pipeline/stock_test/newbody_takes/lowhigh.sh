# 低踢、高踢重做。先有 takes_done.json（其他招的定案版）和 pre_touch.json（補接觸之前）。bash lowhigh.sh
set -e; export W=64 H=64; K='low_m low_t high_m high_t'
python3 - <<'P'
import json
A=json.load(open('takes_done.json'));P=json.load(open('pre_touch.json'))
for k in('low_m','low_t','high_m','high_t'):A['takes'][k]=P['takes'][k]
json.dump(A,open('x1.json','w'))
P
cp x1.json site/duo_takes.json; node dumpn.cjs df.json high_t high_m; python3 fine.py x1.json df.json x2.json
python3 low2.py x2.json x3.json; cp x3.json site/duo_takes.json                        # 低踢：對手換邊站，前腿外側朝向踢來的腿
node dumpn.cjs dr.json $K; python3 react.py x3.json dr.json site/duo_takes.json       # 挨踢的反應
node touch.cjs low high                                                               # 真的碰到、貼住、再收腳
cp site/duo_takes.json x4.json; python3 knee.py x4.json x5.json low_m:0:Left:.8:1.15 low_t:0:Right:.8:1.15
cp x5.json site/duo_takes.json; node dumpn.cjs ds.json block_m block_t back_m; python3 small.py x5.json ds.json site/duo_takes.json
bash clr_fine.sh $K back_m back_t block_m block_t ko_m ko_t                           # 手臂讓開
