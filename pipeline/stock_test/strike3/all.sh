# 重建＋全部檢查
cd /tmp/w/strike; python3 build.py; A="back heel spinelb fly feint enter win"; for k in $A; do [ $k = fly ] && wait; ONE=$k node bake.cjs | sed 's/"第[1-9]輪[^"]*",//g' & done; wait; python3 merge.py $A; for k in $A; do [ $k = fly ] && wait; ONE=$k node calm.cjs >/dev/null & done; wait; python3 merge.py $A
for k in ${KS:-back heel spinelb fly feint enter win}; do (PG=r node near.cjs $k; PG=r node chk.cjs $k | grep 腳; PG=r node foot.cjs $k | grep -v 0.00 | awk "NR%2" >/tmp/w/ft_$k; PG=r node jerk.cjs $k | grep -v '無\|==') > /tmp/w/a_$k & [ $k = fly ] && wait; done; wait; cat /tmp/w/a_*
bash twm.sh   # 大腿自轉，超過約 55 度髖部會絞住
