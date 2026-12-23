"""GrappleMap 關鍵姿勢 → 和 seg() 相同格式 (Q,J)，給 cexp.py 用"""
import re
_s=open('/tmp/w/gm/gmexp.py').read(); exec(_s[:_s.index('# dt＝')])
E=load()
def gmseg(es,dt,hold,red=0,p0=.3,sm=2.4):
    K=None;t=[0.]
    for (e,a,b),d,h in zip(es,dt,hold):
        q=E[e][2][a:b]
        if K is None: K=[q[0]]+list(q); t+=[p0]+list(p0+np.cumsum(d))
        else: q=align(K[-1],q); K+=list(q[1:]); t+=list(t[-1]+np.cumsum(d))
        print(e,'到',round(t[-1],2))
        if h: K.append(K[-1]); t.append(t[-1]+h)
    K=np.array(K); T=np.arange(0,t[-1]+1e-6,1/60); X=gf(PchipInterpolator(t,K,axis=0)(T),sm,axis=0,mode='nearest')
    if red: X=X[:,::-1]
    X[...,1]-=gf(X[...,1].min((1,2)),4)[:,None,None]; out=[]
    for w in (0,1):
        x=X[:,w]; Q=rots(x); j=np.zeros((len(x),24,3)); j[:,0]=(x[:,8]+x[:,9])/2+[0,.04,0]; j[:,3]=j[:,6]=x[:,20]; j[:,9]=(x[:,10]+x[:,11])/2; out.append((Q,j))
    return out
