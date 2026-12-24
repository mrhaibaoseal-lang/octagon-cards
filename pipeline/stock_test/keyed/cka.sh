#!/bin/bash
# cka.sh 段名…　同 ck.sh，但一次跑三段
cd "$(dirname "$0")"; export SITE=${SITE:-/tmp/kf/site}
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c 'bash ck.sh {} > /tmp/kf/ck_{}.txt 2>&1'; for k in "$@"; do echo "## $k"; cat /tmp/kf/ck_$k.txt; done
