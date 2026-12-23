export OPUS_WORK=/home/user/assets/mk/bw FIGHTER=/home/user/octagon-cards/pipeline/gnm_test/fighters/makhachev.json
PY=/home/user/venv/bin/python; SRC=/home/user/octagon-cards/pipeline/gnm_test/body/src
run(){ s=$1; shift; (cd $SRC && $PY -B $s "$@" 2>&1 | grep -vE "INFO|Saved|^Fra|^$|Blender|Read prefs" | tail -${N:-6}); }
