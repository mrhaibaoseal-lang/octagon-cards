# 全部動作穿模檢查，四個同時跑。bash chk.sh 間隔 [招...]
cd "$(dirname "$0")"; st=$1; shift; K=${*:-$(python3 -c "import json;print(*json.load(open('site/duo_takes.json'))['takes'])")}
mkdir -p ck; echo $K | xargs -n1 -P4 sh -c 'W=64 H=64 timeout 400 node skin.cjs '$st' $0 > ck/$0 2>&1'; for k in $K; do cat ck/$k; done
