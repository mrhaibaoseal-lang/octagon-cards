cd /tmp/w; DEV=1 /tmp/bv/bin/python build.py >/tmp/b.log 2>&1; cp /tmp/duo_test.json site/duo_takes.json; /tmp/bv/bin/python pair.py h p; /tmp/bv/bin/python pair.py a p
