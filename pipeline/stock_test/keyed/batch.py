"""一次做好幾段：python3 batch.py 段…　先量穿模、再烘進 OUT/takes.json（四核平行，比逐段跑快）。
環境變數同 run.py：SRC、OUT、STEP；只列出有問題的時間點。"""
import os,sys
os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); names=sys.argv[1:]; sys.argv=['run.py',names[0],'']
import importlib,json; from multiprocessing import Pool
import run; from kf import *
SRC=os.environ.get('SRC','/home/user/groundpub'); OUT=os.environ.get('OUT','/tmp/kf/site'); M={n:importlib.import_module(n) for n in names}
def job(a):
    kind,n,t=a; run.m=M[n]; run.rig.__dict__.pop('handref',None) if n!=getattr(run,'last_',n) else 0; run.rig.__dict__.pop('frz',None) if n!=getattr(run,'last_',n) else 0; run.last_=n
    if kind=='c': return kind,n,run.one(t)
    m=M[n]; r,X=bake(run.rig,m.K,m.T,m.NAME,m.META); ce=np.array([[np.mean([o['p'][:,c]*S_[c] for o in O]) for c in(0,2)] for O in X]); return kind,n,run.finish(r,ce,m.META)
if __name__=='__main__':
    st=float(os.environ.get('STEP',.15)); J=[('b',n,0) for n in names]+[('c',n,round(i*st,3)) for n in names for i in range(int(M[n].T/st)+1)]; C={n:[] for n in names}; B={}
    with Pool(4) as P:
        for k,n,r in P.imap_unordered(job,J,chunksize=1):
            if k=='b': B[n]=r
            else: C[n].append(r)
    run.save(B)
    for n in names:
        print('==',n,B[n]['n'])
        for t,r,low,mi,tw in sorted(C[n],key=lambda x:x[0]):
            if r or mi or tw or min(low)<-4: print(f'{t:.2f}',' '.join(f'{a}{b}' for a,b in r) or '乾淨','｜最低',*[round(x) for x in low],'｜',*mi,*tw)
