for k in ${KS:-hook upper elbow knee teep}; do node shot.cjs /tmp/w/o_$k.jpg $k ${TS:-0.1,2.5,.1} ${OB:-0,0.9} 250 300 8 & done; wait
