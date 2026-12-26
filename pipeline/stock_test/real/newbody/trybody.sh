#!/bin/bash
# 外來身體 vs 標準身體：同角度、同燈光並排。用法：PY=python3 trybody.sh 網頁資料夾 fitbody輸出資料夾 圖片資料夾
# 網頁資料夾＝寫實試看頁的線上版解開（只讀，不會改）。候選版＝同一份換上 fitbody 的 nb_m.*；有 ext_Body.webp 就連皮膚一起換（SKIN=0 不換）
set -e; H=$(cd "$(dirname "$0")" && pwd); S=$(realpath "$1"); F=$(realpath "$2"); mkdir -p "$3"; O=$(realpath "$3"); rm -f $O/[ab]_*.jpg $O/cmp_*.jpg; PY=${PY:-python3}; export PG=y2
[ -f /tmp/strike_dev.cjs ] || cp $H/../../newbody_takes/dev.cjs /tmp/strike_dev.cjs
X=$(mktemp -d); trap 'rm -rf $X' EXIT; mkdir $X/a $X/b
for n in a b; do ln -s $S/* $X/$n/; rm $X/$n/y2app.js; [ -f $S/y2.html ] || ln -s $S/index.html $X/$n/y2.html; if grep -q "tune: s" $S/y2app.js; then cp $S/y2app.js $X/$n/; else sed 's/window.__g = {/window.__g = { tune: s => eval(s),/' $S/y2app.js > $X/$n/y2app.js; fi; done
cp --remove-destination $F/nb_m.* $X/b/; [ "$SKIN" = 0 ] || for n in Body BodyN; do [ ! -f $F/ext_$n.webp ] || cp --remove-destination $F/ext_$n.webp $X/b/nmr_$n.webp; done
for n in a b; do export SITE=$X/$n
  DR=-4 ANG=0,90,180 W=500 H=1000 node $H/stand.cjs $O/${n}_1.jpg m 34 >/dev/null          # 放鬆直立
  DR=8 ANG=0,90,180 W=1000 H=1000 node $H/stand.cjs $O/${n}_2.jpg m -55 >/dev/null         # 雙手高舉
  SZ=500 COLS=3 node $H/../joints.cjs $O/${n}_3.jpg ${HIGH:-high_m@.85@0@0/Hips/2.4 high_m@.85@0@0/Spine2/1.1 high_m@.7@1.6@0/Hips/2.4} >/dev/null
  SZ=500 COLS=3 node $H/../joints.cjs $O/${n}_4.jpg ${GNP:-gnp_m@.7@1.6@0/Spine2/1.5 gnp_m@1.1@1.6@0/Spine2/1.5 gnp_m@.7@0@0/Spine2/1.5} >/dev/null
done
$PY - "$O" <<'P'
import sys; from PIL import Image, ImageDraw
d=sys.argv[1]
for i in '1234':
    a,b=[Image.open(f'{d}/{k}_{i}.jpg') for k in 'ab']; o=Image.new('RGB',(a.width+b.width+20,a.height),(255,210,0)); o.paste(a,(0,0)); o.paste(b,(a.width+20,0)); o.save(f'{d}/cmp_{i}.jpg',quality=92)
P
echo "左＝目前標準身體，右＝候選：$O/cmp_1～4.jpg（直立、舉手、高踢、砸拳）"
