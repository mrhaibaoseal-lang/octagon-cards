# 整批流程，每段各自平行：素材→修正→快慢與聲音→撫平兩次。bash go.sh [只做哪幾段]；沒重做的段落沿用上次的 t_*.json
cd /tmp/m; unset SOLVE PG DEVJS; ALL="dbl spr grd mnt arm brk gnp up tap"; K="${*:-$ALL}"; each(){ for k in $K; do node $1 $k & done; wait; python3 merge.py $K; }
python3 mgm.py $K >/dev/null && python3 cpatch.py && python3 cbuild.py && each bake1.cjs && python3 mpunch.py && python3 cbuild.py --rel && each calm1.cjs && each calm1.cjs && python3 merge.py $ALL
