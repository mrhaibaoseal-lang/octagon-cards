# 重做一位選手的新身體：rebuild.sh 代號 [刺青照片]（體型在 body.json）
set -e; export FT=${1:-m}; cd /tmp/bodies; python3 g3.py; python3 n2.py >/dev/null; /tmp/bv/bin/python -I n3.py 2>&1 | grep -v FINI | tail -4; python3 -W ignore n4.py; cd /tmp/w; [ -n "$2" ] && python3 ink_$FT.py "$2" n$FT; python3 body_real.py paint n$FT; python3 export_n.py
