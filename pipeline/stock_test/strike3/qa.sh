cd /tmp/w/strike; C="node /home/user/octagon-cards/pipeline/stock_test/check/check.cjs /tmp/w/site --page r.html"; $C | grep -v '^$\|沒檢查'
for k in back heel spinelb fly feint enter win; do (PG=r node near.cjs $k;PG=r node chk.cjs $k | grep 踩地 | awk '{if($4+0>0)print}'; PG=r node hit.cjs $k; PG=r node jerk.cjs $k|grep -v '無\|==') > /tmp/w/n_$k & done; wait; cat /tmp/w/n_*
