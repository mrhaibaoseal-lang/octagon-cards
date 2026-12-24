# 匯出→解算→撫平（四個一組平行）→交件檢查。KS 可只列要重做的招，其他沿用上次
cd /tmp/w/src && python3 strike_exp.py >/tmp/w/exp.log 2>&1 || { tail -5 /tmp/w/exp.log; exit 1; }
cd ../strike; python3 build.py; A="back heel spinelb fly feint enter win"; K=${KS:-$A}
[ -d /tmp/w/pt ] || mkdir /tmp/w/pt
echo $K | xargs -n1 -P4 bash -c 'ONE=$0 node bake.cjs 2>&1 | sed "s/\"第[1-9]輪[^\"]*\",//g" | grep -v "後腦\|喉嚨"; cp /tmp/w/part_$0.json /tmp/w/pt/$0.b'
for k in $A; do cp /tmp/w/pt/$k.b /tmp/w/part_$k.json; done; python3 merge.py $A
echo $K | xargs -n1 -P4 bash -c 'ONE=$0 node calm.cjs 2>&1 | grep 改正; cp /tmp/w/part_$0.json /tmp/w/pt/$0.c'
for k in $A; do cp /tmp/w/pt/$k.c /tmp/w/part_$k.json; done; python3 merge.py $A
node wrist.cjs 2>&1 | grep 手腕
node shtw.cjs 2>&1 | grep 上臂
