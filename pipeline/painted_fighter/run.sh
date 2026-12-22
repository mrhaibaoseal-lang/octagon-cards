#!/bin/bash
# 平行跑各部位：./run.sh [部位…]（Windows Git Bash；先建好 .venv）
cd "$(dirname "$0")"; export OPUS_WORK="$(pwd -W 2>/dev/null || pwd)/.work" NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONIOENCODING=utf-8 PYTHONUTF8=1
PY=.venv/Scripts/python.exe; [ -x $PY ] || PY=python3
P="${*:-skin face fist glove shorts hair beard brows}"
$PY -c "import core,numpy as n;S=core.Shape();S.ell('head',(0,0,1.7),(.1,.1,.1),.01);S.eval(core.Pose(),(-.2,-.2,1.5),(.2,.2,1.9),.02)"
for p in $P; do $PY build.py $p > .work/$FIGHTER$p.log 2>&1 & done; wait; for p in $P; do tail -n 4 .work/$FIGHTER$p.log; done
[ -n "$FIGHTER" ] && case " $P " in *" skin "*) $PY seam.py;; esac
