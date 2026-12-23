# 一次跑完全部檢查
cd /tmp/m; export PG=r DEVJS=./devr.cjs; K="${*:-dbl spr grd mnt arm brk gnp up tap}"; for k in $K; do node jerk.cjs $k > c_j_$k & done; wait; for k in $K; do STEP=.2 node mpen.cjs $k > c_m_$k & done; wait; node chk.cjs > c_chk & node pen.cjs > c_pen & wait; cat c_chk c_pen; cat c_j_*; cat c_m_* | sed 's/秒｜.*//'
