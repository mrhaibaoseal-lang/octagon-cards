# 站立動作套到新身體。換了身體檔（UP 資料夾）就重跑這一支：
#   bash run.sh        體型、比例改了：重套 44 段→腳底貼地→量穿模→手臂讓開（分段跑約 15 分鐘）
#   PAGE=1 bash run.sh 只換貼圖、脖子等外觀：沿用 takes_done.json，只重做試看頁
set -e; cd "$(dirname "$0")"; export W=64 H=64
[ -f upright.json ] || python3 -I upright.py
if [ -n "$PAGE" ]; then python3 build.py; cp takes_done.json site/duo_takes.json; exit; fi
python3 build.py; node refit.cjs fit.json d_w.json d_b.json d_c.json; python3 build.py; node drop.cjs
PUSH=1 bash chk.sh .1 >ck_all.txt; for r in 1 2 3; do K=$(grep -l '手→' ck/*_[mt] | xargs -n1 basename | tr '\n' ' '); [ -n "$K" ] && R=1 bash fix.sh $K >/dev/null; done
cp site/duo_takes.json takes_done.json; for k in ck/*_[mt]; do cat $k; done
