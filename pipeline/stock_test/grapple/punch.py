"""烤好的動作重排快慢（蓄力慢、發力快），並標出撞擊點。先 node bake.cjs，再 python3 punch.py"""
import json,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
d=json.load(open('site/takes.json')); nb=len(d['bones'])
# 速度表：(原本秒數, 播放倍率)；撞擊：(原本秒數, 強度)；聲音用原本秒數
g=d['takes']['rnc']['gm']; h=d['takes']['tri']['gm']; tap=g[1]+2.25
CFG={'lift':dict(sp=[(0,1.35),(1.05,.8),(1.30,.55),(1.50,1.5),(1.95,.62),(2.06,1.7),(2.37,1.),(3,1)],hits=[(2.37,1)],zoom=[1.45,.45],
  snd=[(1.05,'s',.35),(1.52,'e',.7),(2.08,'w1',.7),(2.36,'b21',1),(2.37,'b20',.9),(2.38,'h20',.6),(2.44,'o',.5)]),
 'trip':dict(sp=[(0,1.3),(.9,.75),(1.08,.55),(1.22,1.45),(1.6,1.75),(1.98,1.15),(2.12,1),(3,1)],hits=[(1.30,.25),(1.97,.75),(2.14,.6)],zoom=[1.2,.4],
  snd=[(.1,'s',.35),(.55,'s',.35),(1.22,'e',.7),(1.30,'h00',.4),(1.5,'w1',.7),(1.96,'b11',1),(1.97,'b20',.9),(2.14,'b21',.7),(2.2,'o',.45)]),
 'rnc':dict(sp=[(0,1),(9,1)],hits=[(g[0]-.10,.6),(g[1]-.03,.3),(g[1]+.87,.14),(g[1]+1.62,.14)],zoom=[1.3,1.5],
  snd=[(.42,'e',.6),(.7,'w0',.5),(g[0]-.10,'b20',.9),(g[1]-.32,'w1',.6),(g[1]-.03,'h10',.5),(g[1]+.05,'e',.6),(g[1]+.6,'s',.35),(g[1]+.85,'e',.45),(g[1]+1.6,'o',.4)]+[(tap+.07+i/3.6+.14,'h00',.5) for i in range(3)]),
 'tri':dict(sp=[(0,1),(9,1)],hits=[(h[0]-.02,.25),(h[1],.4),(h[1]+.77,.16),(h[1]+1.42,.16)],zoom=[0,1.5],
  snd=[(.35,'s',.35),(.75,'w0',.5),(1.0,'e',.5),(h[0]-.02,'b10',.45),(h[1]-.1,'w1',.5),(h[1],'h10',.55),(h[1]+.05,'e',.6),(h[1]+.6,'o',.35),(h[1]+.77,'e',.45),(h[1]+1.42,'o',.4)])}
for k,c in CFG.items():
    t=d['takes'][k]; n=t['n']; o=np.arange(n)/60; sp=np.interp(o,*zip(*c['sp'])); sp=gf(sp,2,mode='nearest'); T=np.concatenate([[0],np.cumsum(1/60/((sp[1:]+sp[:-1])/2))]); m=int(T[-1]*60)+1; x=np.interp(np.arange(m)/60,T,o)*60; a=np.clip(x.astype(int),0,n-2); z=x-a; W=lambda s:round(float(np.interp(s,o,T)),3)
    def res(v,w): v=np.array(v,float).reshape(n,w); zz=z[:,None]; return v[a]*(1-zz)+v[a+1]*zz
    for f in t['f']:
        q=res(f['q'],nb*4).reshape(m,nb,4); q/=np.linalg.norm(q,axis=-1,keepdims=True); f['q']=(q*1e4).round().astype(int).ravel().tolist(); f['p']=res(f['p'],3).round(4).ravel().tolist()
        if 'g' in f: f['g']=res(f['g'],10).round().astype(int).ravel().tolist()
    t['th']=res(np.unwrap(t['th']),1).round(4).ravel().tolist(); t['c']=res(t['c'],2).round(4).ravel().tolist()
    t['mx']=res(t['mx'],1).round(3).ravel().tolist()
    t.update(n=m,hits=[[W(s),p] for s,p in c['hits']],snd=sorted([[W(s),b,v] for s,b,v in c['snd']]),zoom=[W(c['zoom'][0]) if c['zoom'][0] else 0,c['zoom'][1]]); t['hit']=max(t['hits'],key=lambda e:e[1])[0] if k!='tri' else 0; t.pop('marks',None)
    print(k,n,'→',m,'格',t['hits'])
json.dump(d,open('site/takes.json','w'),separators=(',',':'))
