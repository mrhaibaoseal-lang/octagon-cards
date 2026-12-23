"""整條手臂扭轉：上臂、前臂、手腕，量全程累計（解開 360 度），不是只看當下角度"""
import re,sys
for k in sys.argv[1:]:
    prev={};cum={};rng={};bad={}
    for l in open('/tmp/w/strike/c_t_'+k):
        if l[:2]=='==':continue
        t=l.split()[0]
        for m in re.finditer(r'(..) 肩(-?\d+) 肘(-?\d+) 腕(-?\d+) 彎(\d+)',l):
            for n,x,L in zip('肩肘腕',[int(m[i]) for i in(2,3,4)],(110,110,90)):
                key=m[1]+n;p=prev.get(key,x);cum[key]=cum.get(key,x)+(x-p+180)%360-180;prev[key]=x
                r=rng.setdefault(key,[cum[key]]*2);r[0]=min(r[0],cum[key]);r[1]=max(r[1],cum[key])
                if abs(cum[key])>L: bad.setdefault(key,[]).append(t)
            if int(m[5])>95: bad.setdefault(m[1]+'彎',[]).append(t)
    print(k,'累計幅度最大',max((b-a,q) for q,(a,b) in rng.items()),'超過',{a:(b[0],b[-1],len(b)) for a,b in bad.items()} or '無')
