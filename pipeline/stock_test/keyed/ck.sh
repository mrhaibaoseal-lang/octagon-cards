#!/bin/bash
# ck.sh 段名…　跑交件檢查，列出每段結果和要看的項目
D=$(cd "$(dirname "$0")" && pwd); for k in "$@"; do timeout 90 node "$D/../check/check.cjs" ${SITE:-/tmp/kf/site} $k 2>&1 | cut -c1-260 | grep "✗\|△\|✓"; done
