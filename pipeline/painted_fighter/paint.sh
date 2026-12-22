#!/bin/bash
# 平行上色：./paint.sh [flesh shorts gloves hair eyes]
cd "$(dirname "$0")"; export OPUS_WORK="$(pwd -W 2>/dev/null || pwd)/.work" PYTHONUTF8=1 NUMBA_NUM_THREADS=4
PY=.venv/Scripts/python.exe; [ -x $PY ] || PY=python3
for g in ${*:-flesh shorts gloves hair eyes}; do $PY paint.py $g > .work/t_$FIGHTER$g.log 2>&1 & done; wait; for g in ${*:-flesh shorts gloves hair eyes}; do tail -n 1 .work/t_$FIGHTER$g.log; done
