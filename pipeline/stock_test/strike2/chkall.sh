cd /tmp/w/strike; K="hook upper elbow knee teep"
for k in $K; do (PG=r STEP=1 node twa.cjs $k > c_t_$k; PG=r node chk.cjs $k) > /tmp/w/ch_$k 2>&1 & done; wait; cat /tmp/w/ch_*; python3 tws.py $K
