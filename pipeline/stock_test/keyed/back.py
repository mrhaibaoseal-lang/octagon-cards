"""躺著的人背有沒有貼地：用外皮量上背、腰、臀最低點離地幾公分。python3 back.py 段名 誰(0紅1藍) [t0 t1] ；BODY、WHO 同 run.py
頂髖要以肩背為支點：上背 0～1 公分，臀抬高。整個人平平浮起來是錯的，check.cjs 抓不到"""
import os,sys,json,importlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kf import *
G=dict(上背=('Spine2','LeftShoulder','RightShoulder'),腰=('Spine','Spine1'),臀=('Hips',),頭=('Head',))
def rigs():
    S=os.environ.get('SRC','/home/user/groundpub'); b=json.load(open(S+'/takes.json'))['bones']; R=[Rig(p,b) for p in os.environ.get('BODY',S+'/bold.glb').split(',')]; return R if len(R)>1 else R*2
def low(RG,K,t,w):
    o=solve(RG,K,t,body_only=True)[w]; r=RG[w]; m=r.mesh(o['p'],o['R'])[:,1]*100; return [m[np.isin(r.dom,g)].min() for g in G.values()]
def fit(RG,K,w,T,tgt):
    import copy,under
    out=[]; x=np.zeros(2)
    for t in T:
        b=low(RG,K,t,w); U,Gl=tgt(t,b); x=np.zeros(2)
        def f(x):
            if not np.any(x): return b
            k=list(K); k[w]={**K[w],**{n:[(t,tuple(np.array(ch(K[w][n],t))+np.r_[0,v*(.01 if n=='P' else 1),np.zeros(len(ch(K[w][n],t))-2)]))] for n,v in(('P',x[0]),('C',x[1]),('H',x[1]*.5))}}; return low(RG,k,t,w)
        if U is None: x[0]=Gl-b[2]
        else:
            for _ in range(6):
                q=f(x); e=np.array([q[0]-U,q[2]-Gl])
                if abs(e).max()<.2: break
                J=np.stack([(np.array(f(x+d))-q)[[0,2]]/n for d,n in((np.array([1.,0]),1.),(np.array([0,2.]),2.))],1); x=x-np.clip(np.linalg.lstsq(J,e,rcond=1e-4)[0],[-6,-14],[6,14])
        out.append((round(float(t),3),round(float(x[0])/100,3),round(float(x[1]),1)))
    return out
if __name__=='__main__':
    k,w=sys.argv[1],int(sys.argv[2]); m=importlib.import_module(k); a,b=[float(x) for x in sys.argv[3:5]] if len(sys.argv)>4 else (0,m.T); RG=rigs()
    print('==',k,*G)
    for t in np.arange(a,b+.001,float(os.environ.get('STEP',.1))): q=low(RG,m.K,t,w); print(f'{t:.2f}',*[f'{x:5.1f}' for x in q],'←' if q[0]>1.5 else '')
