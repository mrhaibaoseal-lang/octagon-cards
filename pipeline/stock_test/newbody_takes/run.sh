# 站立動作套到新身體。換了身體檔（UP 資料夾）就重跑這一支：
#   bash run.sh        體型、比例改了：重套 44 段→腳底貼地→量穿模→手臂讓開（分段跑約 15 分鐘）
#   PAGE=1 bash run.sh 只換貼圖、脖子等外觀：沿用 takes_done.json，只重做試看頁
set -e; cd "$(dirname "$0")"; export W=64 H=64
[ -f upright.json ] || python3 -I upright.py
if [ -n "$PAGE" ]; then python3 build.py; cp takes_done.json site/duo_takes.json; exit; fi
python3 build.py; python3 back.py d_w.json d_back.json; node refit.cjs fit.json d_w.json d_b.json d_c.json d_back.json; python3 build.py; node drop.cjs
# 人體活動範圍：超過的拉回來（連播放程式的脊椎修正一起存進動作檔）
cp site/duo_takes.json pre_rom.json; node dumpn.cjs dn.json; python3 romfix.py pre_rom.json dn.json site/duo_takes.json; node dumpn.cjs dn_ko.json ko_m ko_t; cp site/duo_takes.json x.json; python3 ko.py x.json dn_ko.json site/duo_takes.json ko_m ko_t   # 被擊倒上身折太多
K8='low_m low_t mid_m mid_t high_m high_t block_m block_t'; node dumpn.cjs dn_st.json $K8; cp site/duo_takes.json x.json; python3 step.py x.json dn_st.json site/duo_takes.json $K8   # 拖腳改成踏步
cp site/duo_takes.json pre_arm.json
PUSH=1 bash chk.sh .1 >ck_all.txt; for r in 1 2 3; do K=$(grep -l '手→' ck/*_[mt] | xargs -n1 basename | tr '\n' ' '); [ -n "$K" ] && R=1 bash fix.sh $K >/dev/null; done
A=$(ls ck | grep '_[mt]$'); python3 armsm.py pre_arm.json site/duo_takes.json $A   # 讓開手臂的修正做平滑，不抽動
node dumpn.cjs dn2.json; python3 rom.py dn2.json; python3 slide.py dn2.json   # 有 ✗ 不交（已知例外看 README）
# 手：兩拳黏在一起、挨打沒反應的時段改成架勢／抱頭／護肚子；高踢抬頭；重擺的手臂平滑
node dumpn.cjs dh.json; cp site/duo_takes.json x.json; python3 guard.py x.json dh.json site/duo_takes.json; node dumpn.cjs dh2.json; cp site/duo_takes.json x.json; python3 soft.py x.json dh2.json site/duo_takes.json; node dumpn.cjs dh3.json; python3 rom.py dh3.json
cp site/duo_takes.json takes_done.json; for k in ck/*_[mt]; do cat $k; done
node dumpn.cjs dh3.json; cp site/duo_takes.json x.json; python3 gaze.py x.json dh3.json site/duo_takes.json high_m:0.08-1.2 high_t:0.08-1.2 feint_m:0.85-3 feint_t:0.85-3; node dumpn.cjs dh4.json; python3 rom.py dh4.json   # 頭轉回去看對手
