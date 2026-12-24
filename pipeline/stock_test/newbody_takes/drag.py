"""貼地拖行：腳最低點貼地（腳趾 <3.6 公分）卻在移動的每一段，量移動距離。python3 drag.py dn.json 招..."""
import json,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as G1
d=json.load(open(sys.argv[1]));B=d['bones']
for k in sys.argv[2:] or d['takes']:
    T=d['takes'][k];n=T['n'];r=[]
    for i in(0,1):
        if T.get('solo') and i: continue
        P=np.array(T['f'][i]['p']).reshape(n,-1,3)
        for s in('Left','Right'):
            t=P[:,B.index(s+'ToeBase')];an=P[:,B.index(s+'Foot')];v=np.r_[np.linalg.norm(np.diff(t[:,[0,2]],axis=0),axis=1),0];on=(t[:,1]<.034)&(v>.0035);j=0
            while j<n:
                if not on[j]: j+=1;continue
                e=j
                while e<n and on[e]: e+=1
                D=v[j:e].sum()
                if D>.04: r.append(f"{'出手' if i==0 else '對手'}{s[0]} {j/60:.2f}-{e/60:.2f} {D*100:.0f}cm 趾高{t[j:e,1].min()*100:.1f}~{t[j:e,1].max()*100:.1f} 踝{an[j:e,1].mean()*100:.0f}")
                j=e
    print(k,' | '.join(r) or '-')
