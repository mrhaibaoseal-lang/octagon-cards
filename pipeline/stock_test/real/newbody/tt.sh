export FT=t; cd /tmp/bodies; python3 g3.py; python3 n2.py >/dev/null; /tmp/bv/bin/python -I n3.py >/tmp/n3t.log 2>&1; bash /tmp/chain.sh t >/tmp/ct.log 2>&1; touch /tmp/tt.done
