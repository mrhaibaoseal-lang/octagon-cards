import os
import sys,shutil,os,importlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kf import *; from multiprocessing import Pool
name,mode=sys.argv[1:3]; m=importlib.import_module(name); SRC=os.environ.get('SRC','/home/user/groundpub'); OUT=os.environ.get('OUT','/tmp/kf/site')
d=json.load(open(SRC+'/takes.json')); BD=os.environ.get('BODY',SRC+'/bold.glb').split(','); rig=[Rig(b,d['bones']) for b in BD]; rig=rig if len(rig)>1 else rig[0] # BODY=紅.glb,藍.glb 可用兩個不同身體
def one(t):
    O=solve(rig,m.K,t); r,low,M=core(rig,O); W=m.META.get('wall'); r=r+([('%s過籠%s '%('紅藍'[i],n),round((x-W)*100)) for i in (0,1) for n,x in [('',M[i][:,0].max())] if x-W>.02] if W else []); mi=[f"{'紅藍'[i]}{k}差{v*100:.0f}" for i,o in enumerate(O) for k,v in o['miss'].items() if v>.015]; tw=[f"{'紅藍'[i]}{k}扭{v:.0f}" for i,o in enumerate(O) for k,v in o['tw'].items() if abs(v)>85]
    return t,r,low,mi,tw
def finish(t,ce,META): # 鏡頭跟著兩人的中心走
    n=t['n']; k=np.exp(-np.arange(-30,31)**2/2/12**2); k/=k.sum()
    ce=np.stack([np.convolve(np.pad(ce[:,c],30,'edge'),k,'valid') for c in(0,1)],1); t['mx']=[round(float(x),3) for x in ce[:,0]]; t['mz']=[round(float(x),3) for x in ce[:,1]]; t['wd']=[2.1]*n
    if META.get('wall'): [t.pop(k) for k in ('mz','wd','ot','gm') if k in t]; t['c']=[round(float(x),4) for q in ce for x in q]
    return t
def save(T):
    global d
    os.makedirs(OUT,exist_ok=True)
    for f in os.listdir(SRC):
        if not os.path.exists(OUT+'/'+f): os.symlink(SRC+'/'+f,OUT+'/'+f)
    p=OUT+'/takes.json'; d=json.load(open(p)) if os.path.exists(p) and not os.path.islink(p) else d; d['takes'].update(T); os.path.islink(p) and os.unlink(p); json.dump(d,open(p,'w'),separators=(',',':'))
if __name__=='__main__':
    if 'c' in mode:
        st=float(os.environ.get('STEP',.1)); L=[round(i*st,3) for i in range(int(m.T/st)+1)]
        with Pool(4) as P:
            for t,r,low,mi,tw in P.imap(one,L):
                print(f'{t:.2f}',' '.join(f'{a}{b}' for a,b in r) or '乾淨','｜最低',*[round(x) for x in low],'｜',*mi,*tw)
    if 'b' in mode:
        t,X=bake(rig,m.K,m.T,m.NAME,m.META); t=m.post(t) if getattr(getattr(m,'post',None),'__name__','')=='post' else t; ce=np.array([[np.mean([o['p'][:,c]*pair(rig)[i].S[c] for i,o in enumerate(O)]) for c in(0,2)] for O in X]); save({name:finish(t,ce,m.META)}); print('n',t['n']) # 只認 def post(t)；有些招式的 post 是擺手的 lambda，不能拿來跑
