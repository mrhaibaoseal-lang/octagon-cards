# 連續畫面：手機直式比例
for k in $*; do node shot.cjs /tmp/w/o_$k.jpg $k ${TS:-0,2.7,.1} ${OB:-0,0.9} 250 330 9 & done; wait
