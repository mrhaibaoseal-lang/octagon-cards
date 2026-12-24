for k in back heel spinelb fly feint enter win; do PG=r node tw.cjs $k > /tmp/w/tw_$k & done; wait
python3 - <<'P'
import re
for k in 'back heel spinelb fly feint enter win'.split():
    m={}
    for l in open('/tmp/w/tw_'+k):
        t=l.split(' ')[0]
        for w,part in re.findall(r'([紅藍])(L.*?)(?= \||$)',l):
            for s,a,b in re.findall(r'([LR]) 轉(-?\d+) 擺(\d+)',part):
                q=w+s
                if abs(int(a))>abs(m.get(q,(0,))[0]): m[q]=(int(a),int(b),t)
    print(k,m)
P
