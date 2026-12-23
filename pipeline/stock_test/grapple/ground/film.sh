# 每秒 15 格×兩張錯開＝30 格，手機直式
cd /tmp/m; export PG=r DEVJS=./devr.cjs; S=${1:-4}; shift; for k in ${*:-dbl spr grd mnt arm brk gnp up tap}; do n=$(python3 -c "import json;print(json.load(open('/tmp/m/site/takes.json'))['takes']['$k']['n'])"); T=$(python3 -c "print(','.join(f'{i/60:.3f}' for i in range(0,$n,$S)))"); node cshot.cjs f_$k.jpg $k $T 0 200 270 10 & done; wait
