(bash /tmp/rebuild.sh m > /tmp/rm.log 2>&1)& (bash /tmp/rebuild.sh t /tmp/tph/TOPURIA_ILIA_L_06-28.png > /tmp/rt.log 2>&1)& wait
cd /tmp/w; DEV=1 python3 build.py > /tmp/bld.log 2>&1; cp /tmp/duo_test.json site/duo_takes.json; echo done > /tmp/both.done
