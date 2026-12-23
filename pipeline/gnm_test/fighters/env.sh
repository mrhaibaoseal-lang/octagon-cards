export OPUS_WORK=/home/user/assets/mk/bw FIGHTER=/home/user/octagon-cards/pipeline/gnm_test/fighters/makhachev.json
PY=/home/user/venv/bin/python; SRC=/home/user/octagon-cards/pipeline/gnm_test/body/src
run(){ s=$1; shift; (cd $SRC && $PY -B $s "$@" 2>&1 | grep -vE "INFO|Saved|^Fra|^$|Blender|Read prefs" | tail -${N:-6}); }
export HEAD_SRC=${HEAD_SRC:-/tmp/pf/pipeline/fighter}; export FIGHTER_CFG=$HEAD_SRC/configs/makhachev.json   # PR 5 的頭部工具（分支 claude/project-thread-t7vpx5）；body/p2_head.py 用它重打光
