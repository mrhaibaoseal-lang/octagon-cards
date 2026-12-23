# 重做全部：匯出 → 打包 → 解算 → 撫平 → 檢查 → 抽格
cd /tmp/w/src && python3 strike_exp.py >/tmp/w/exp.log 2>&1 || { tail -3 /tmp/w/exp.log; exit 1; }
cd ../strike; bash all.sh 2>&1 | grep -v '^    at\|^$' | cut -c1-1400 | grep -v "踩地\|^hook {\|^teep {\|^upper {" | head -120
for k in ${KS:-back heel spinelb fly feint enter win}; do node shot.cjs /tmp/w/o_$k.jpg $k ${TS:-0,1.75,.07} ${OB:-0} 270 330 8 & done; wait
