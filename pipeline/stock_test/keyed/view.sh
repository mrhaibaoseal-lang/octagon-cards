#!/bin/bash
# view.sh 段 秒數,… 角度 [人,骨,距離] 輸出名　→ /tmp/kf/<輸出名>.jpg（W、H 是每格大小，SITE 是試看頁資料夾）
D=$(cd "$(dirname "$0")" && pwd); cd "$D"; export SITE=${SITE:-/tmp/kf/site} DEVJS=./devr.cjs CU=$4
timeout 100 node cshot.cjs /tmp/kf/${5:-v}.jpg $1 $2 $3 ${W:-400} ${H:-300} 4
