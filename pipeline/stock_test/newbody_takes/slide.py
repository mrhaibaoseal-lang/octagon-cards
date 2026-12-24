"""貼地滑：腳趾貼地時半秒內最多移動幾公分。python3 slide.py dn.json [招...]（dn.json 由 dumpn.cjs 產生）；只列超過 15 公分的"""
import json,sys,numpy as np
d=json.load(open(sys.argv[1]));B=d['bones']
for k in sys.argv[2:] or d['takes']:
    T=d['takes'][k]; n=T['n']; X=[]
    for i,f in enumerate(T['f'][:1 if T.get('solo') else 2]):
        P=np.array(f['p']).reshape(n,-1,3); t={s:P[:,B.index(s+'ToeBase')] for s in('Left','Right')}; dn={s:t[s][:,1]<.032 for s in t}; air=~dn['Left']&~dn['Right']
        for s in t:
            j=0
            while j<n:
                if not dn[s][j]: j+=1; continue
                e=j
                while e<n and dn[s][e]: e+=1
                q=t[s][j:e][:,[0,2]]; m=max((np.linalg.norm(q[min(a+30,len(q)-1)]-q[a]),a) for a in range(len(q)))
                if m[0]>.15: X.append(f"{'出手' if i==0 else '對手'}{'左' if s=='Left' else '右'}腳 {m[0]*100:.0f}公分@{(j+m[1])/60:.2f}")
                j=e
        if air.any(): X.append(f"{'出手' if i==0 else '對手'}兩腳離地{air.sum()}格@{np.argmax(air)/60:.2f}")
    print(k,' '.join(X) or '-')
