"""python3 keeptail.py 自動修好.json 原本烘好.json 輸出.json 段=秒…：總關卡（check/gate.cjs --fix）修過之後，把某一秒以後換回原本的角度。
接在結尾的定案砸拳（gnp）使用者認可過，自動修正不能動到它；前面的修正照留，中間 0.2 秒漸變。"""
import sys,json,numpy as np
A,B=[json.load(open(p)) for p in sys.argv[1:3]]
for x in sys.argv[4:]:
    k,s=x.split('='); a=A['takes'].get(k+'_m') or A['takes'][k]; b=B['takes'].get(k) or B['takes'][k+'_m']; n=a['n']; w=np.clip((np.arange(n)-float(s)*60)/12,0,1); w=w*w*(3-2*w)
    for F,G in zip(a['f'],b['f']):
        m=len(F['q'])//n//4; p=np.array(F['q'],float).reshape(n,m,4); q=np.array(G['q'],float).reshape(n,m,4); q*=np.where((p*q).sum(2,keepdims=True)<0,-1,1); r=p+(q-p)*w[:,None,None]; F['q']=(r/np.linalg.norm(r,axis=2,keepdims=True)*1e4).round(1).ravel().tolist()
        for c in 'pg':
            u,v=np.array(F[c],float).reshape(n,-1),np.array(G[c],float).reshape(n,-1); F[c]=(u+(v-u)*w[:,None]).round(4 if c=='p' else 0).ravel().tolist()
json.dump(A,open(sys.argv[3],'w'),separators=(',',':'),ensure_ascii=False)
