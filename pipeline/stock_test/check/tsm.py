# 走走停停：整段動作在時間上抹平（兩個人一起，貼住的手腳關係不變）。tsm.py 進 出 秒 段… 開頭結尾 0.1 秒不動
import json,sys,numpy as np
from scipy.ndimage import gaussian_filter1d as G
a,b,s,*K=sys.argv[1:]; d=json.load(open(a)); m=len(d['bones'])
for k in K:
    T=d['takes'][k]; n=T['n']
    for F in T['f']:
        q=np.array(F['q'],float).reshape(n,m,4); q/=np.linalg.norm(q,axis=2,keepdims=True)
        for i in range(1,n): q[i]*=np.where((q[i]*q[i-1]).sum(1)<0,-1,1)[:,None]
        o=G(q,float(s)*60,axis=0,mode='nearest'); o/=np.linalg.norm(o,axis=2,keepdims=True); F['q']=[int(round(v)) for v in (o*1e4).ravel()]
        p=np.array(F['p'],float).reshape(n,3); F['p']=[round(float(v),4) for v in G(p,float(s)*60,axis=0,mode='nearest').ravel()]
json.dump(d,open(b,'w'),separators=(',',':'),ensure_ascii=False)
