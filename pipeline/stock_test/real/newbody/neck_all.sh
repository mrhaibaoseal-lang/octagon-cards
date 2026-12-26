#!/bin/bash
# 試看頁組好以後的最後一步：五位的頭身比例、脖子銜接、權重（設定在 body.json 的 neck）。同一份不能跑兩次，要從 page.py 重新組。
# bash neck_all.sh 試看頁資料夾
set -e; N=$(cd "$(dirname "$0")" && pwd); P=$(cd "$1" && pwd); T=$(mktemp -d)
[ -e "$P/.neck" ] && { echo "這份已經套過了，先重新組頁面"; exit 1; }
for k in m:. t:. p:p h:h a:a; do K=${k%%:*}; D=${k##*:}; python3 "$N/neckfix.py" $K "$P/$D" "$T/$K" > "$T/$K.log"; sed -n 1p "$T/$K.log"; cp "$T/$K"/* "$P/$D/"; done
python3 "$N/jawline_clean.py" "$P/h/tr_HeadN.webp" "$T/n.webp" .57 "$P/h/tr_Head.webp" "$T/c.webp"; cp "$T/n.webp" "$P/h/tr_HeadN.webp"; cp "$T/c.webp" "$P/h/tr_Head.webp"
touch "$P/.neck"; rm -rf "$T"
