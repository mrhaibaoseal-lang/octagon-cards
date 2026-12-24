#!/bin/bash
# go.sh 段:時間,…[:角度[:人,骨,距離[:輸出名]]] …　一次量、烘、截圖多段（NOB=1 只截圖）；圖在 /tmp/kf/<段>.jpg，st.py 可疊成一張 all.jpg
cd "$(dirname "$0")"; export SRC=${SRC:-/home/user/groundpub} SITE=${SITE:-/tmp/kf/site}
[ -n "$NOB" ] || python3 batch.py $(for a in "$@"; do echo ${a%%:*}; done) || exit 1
for a in "$@"; do IFS=: read k t o cu out <<<"$a"; W=${W:-400} H=${H:-300} bash view.sh $k $t ${o:-0} "$cu" ${out:-$k} & done; wait
