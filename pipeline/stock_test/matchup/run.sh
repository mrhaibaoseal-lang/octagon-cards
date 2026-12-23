# 重建＋出接觸圖：bash run.sh ；工作資料夾 /tmp/w（見 ../strike/README.md），site/ 要有 t.glb、m.glb 和 t_*、m_* 貼圖
cd "$(dirname "$0")"; python3 mirror.py /tmp/w/site/strike.json /tmp/w/site/duo.json >/dev/null; python3 build.py; node bake.cjs | sed 's/"第[1-6]輪[^"]*",//g'
