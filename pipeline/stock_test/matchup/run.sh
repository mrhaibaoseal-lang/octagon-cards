# 重建＋全部檢查：bash run.sh（約 1 分鐘）。工作資料夾 /tmp/w（見 ../strike/README.md），site/ 要有 t.glb、m.glb 和 t_*、m_* 貼圖。KS="low_m ko_t" 只檢查這幾段
cd "$(dirname "$0")"; W=/tmp/w; cp ../strike/strike_exp.py $W/src/; (cd $W/src && python3 strike_exp.py >$W/exp.log) && python3 mirror.py $W/site/strike.json $W/site/duo.json >$W/mirror.log && python3 build.py && node bake.cjs | sed 's/"第\([1-9]\|1[0-6]\)輪[^"]*",//g'; NOR=1 PG=dr OUT=duo_takes.json node ../strike/calm.cjs
export PG=dr NOR=1; KS=${KS:-low_m mid_m high_m block_m ko_m low_t mid_t high_t block_t ko_t}
for c in near chk jerk gaze foot; do node ../strike/$c.cjs $KS >$W/c_$c & done; wait
cat $W/c_near; grep '==\|腳' $W/c_chk; grep -v '無$' $W/c_jerk; cat $W/c_gaze
