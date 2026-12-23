cd /tmp/w/strike; C="node /tmp/qa/pipeline/stock_test/check/check.cjs /tmp/w/site --page r.html"; $C | grep -v '^$\|沒檢查'
for k in hook upper elbow knee teep; do (PG=r node near.cjs $k;PG=r node chk.cjs $k | grep 踩地 | awk '{if($4+0>0)print}'; PG=r node hit.cjs $k; PG=r node jerk.cjs $k|grep -v '無\|==') > /tmp/w/n_$k & done; wait; cat /tmp/w/n_*
