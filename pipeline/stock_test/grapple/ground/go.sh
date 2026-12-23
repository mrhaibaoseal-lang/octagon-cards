# 整批流程，每段各自平行：素材→修正→快慢與聲音→撫平兩次
cd /tmp/m; unset SOLVE PG DEVJS; K="dbl spr grd mnt arm"; each(){ for k in $K; do node $1 $k & done; wait; python3 merge.py $K; }
python3 mgm.py >/dev/null && python3 cpatch.py && python3 cbuild.py && each bake1.cjs && python3 mpunch.py && python3 cbuild.py --rel && each calm1.cjs && each calm1.cjs
