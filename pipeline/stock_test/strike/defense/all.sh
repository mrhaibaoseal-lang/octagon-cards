# 重建＋全部檢查
cd /tmp/w/strike; python3 build.py; node bake.cjs | sed -E 's/"第([1-9]|1[0-4])輪[^"]*",//g'; node calm.cjs
for k in ${KS:-left right slip check wob}; do (PG=r node near.cjs $k; PG=r node chk.cjs $k | grep 腳; PG=r node foot.cjs $k | grep -v 0.00 | awk "NR%2" >/tmp/w/ft_$k; PG=r node jerk.cjs $k | grep -v '無\|==') > /tmp/w/a_$k & [ $k = slip ] && wait; done; wait; cat /tmp/w/a_*
bash twm.sh   # 大腿自轉，超過約 55 度髖部會絞住
