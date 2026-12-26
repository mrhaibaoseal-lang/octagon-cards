"""小腿形狀（body.json 的 leg）直接套到已經做好的 nb 檔，貼圖、權重、UV 都不用重做。
python3 legs.py 代號 原本的nb.bin 原本的nb.json 輸出.bin   （原本的＝還沒套過 leg 的；套完要重跑 corr.py）"""
import os,sys,json,numpy as np; K,A,J_,O=sys.argv[1:5]; os.environ['FT']=K; import fighter as fi
ix=json.load(open(J_)); b=bytearray(open(A,'rb').read()); rd=lambda k,t,c:np.frombuffer(bytes(b),t,ix[k][1],ix[k][0]).reshape(-1,c)
p=rd('p','<f4',3).astype(float); n=rd('n','<f4',3).astype(float); T=rd('i','<u2',3).astype(int); _,wd=np.unique(p.round(5),axis=0,return_inverse=True); wd=wd.ravel()
def nrm(P):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); o=np.zeros((wd.max()+1,3)); [np.add.at(o,wd[T[:,k]],f) for k in range(3)]; return (o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12))[wd]
q=fi.leg(p); m=np.linalg.norm(q-p,axis=1)>1e-7; n2=n+nrm(q)-nrm(p); n2/=np.linalg.norm(n2,axis=1,keepdims=True); n2=np.where(np.linalg.norm(nrm(q)-nrm(p),axis=1)[:,None]>1e-6,n2,n)
for k,v in(('p',q),('n',n2)): a=v.astype('<f4').tobytes(); b[ix[k][0]:ix[k][0]+len(a)]=a
open(O,'wb').write(b); f=lambda P:np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); print(K,'動到',m.sum(),'點，最多',(np.linalg.norm(q-p,axis=1).max()*100).round(2),'公分，翻面',int(((f(p)*f(q)).sum(1)<0).sum()))
