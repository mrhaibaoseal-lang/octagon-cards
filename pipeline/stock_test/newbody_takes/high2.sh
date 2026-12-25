# 高踢修正＋檢查。bash high2.sh 修正前的動作檔   （結果 h2.json，也放進 site/duo_takes.json）。不能對已修過的檔再跑一次
set -e; cd "$(dirname "$0")"; mkdir -p ck
cp "$1" site/duo_takes.json; node dumpn.cjs dh.json high_m high_t
python3 high2.py "$1" dh.json h2.json; cp h2.json site/duo_takes.json; node camw.cjs
node dumpn.cjs dh2.json high_m high_t; python3 rom.py dh2.json
node hit.cjs 1 high_m high_t > ck/hit 2>&1 & node play.cjs high_m high_t > ck/play 2>&1 & bash chk.sh .0334 high_m high_t > ck/skin 2>&1 &
wait; cat ck/hit ck/play ck/skin; python3 drag.py dh2.json; python3 slide.py dh2.json
