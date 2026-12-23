# FIGHTER=名字 bash build.sh 工作資料夾   毛髮＋上色＋截圖＋檢查；PY＝裝了 bpy、scipy、scikit-image、trimesh 的 python
set -e
P=$(cd "$(dirname "$0")" && pwd); PY=${PY:-python3}; cd "$1"; mkdir -p site site2 v3
"$PY" "$P/hair.py"; "$PY" "$P/shape.py"; "$PY" "$P/paint.py" > e1.log 2>&1 || { tail -15 e1.log; exit 1; }
node "$P/render.js" "$PWD" k '[[0,0,1.15,0.272],[-40,0,1.15,0.272],[-90,0,1.15,0.272],[40,0,1.15,0.272]]' cam
"$PY" "$P/sheet.py" sheet.jpg; "$PY" "$P/close.py" close.jpg; "$PY" "$P/check.py" k
