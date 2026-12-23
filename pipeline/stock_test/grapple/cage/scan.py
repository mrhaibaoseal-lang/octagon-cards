import numpy as np,glob
from scipy.ndimage import gaussian_filter1d as gf
R=[];K=[];U=[]
for p in sorted(glob.glob('d_*.npz')):
    k=p[2:-4]; z=np.load(p); a,b=[z[w+'_joints'][:,:24].astype(float) for w in '01']; A,B=[gf(x[:,0],1.5,axis=0) for x in(a,b)]; fl=min(z[w+'_vertices'][:,:,2].min() for w in'01')
    d=np.linalg.norm((A-B)[:,:2],axis=1); fa,fb=[z[w+'_vertices'][:,:,2].min(1) for w in '01']; up=(A[:,2]-fa>.72)&(B[:,2]-fb>.72); ok=up&(d<.72)
    v=(B-A)[:,:2]; th=np.unwrap(np.arctan2(v[:,1],v[:,0])); c=(A+B)[:,:2]/2; n=len(d)
    for L in (16,30):
        for s in range(0,n-L,4):
            if ok[s:s+L].all():
                u=v[s]/np.linalg.norm(v[s]); m=(c[s+L]-c[s])@u; R.append((round(np.degrees(th[s+L]-th[s])),k,s,L)); K.append((round(m,2),k,s,L))
    # knees: knee height vs own hip while close
    for w,J in (('R',a),('B',b)):
        for q,nm in((4,'L'),(5,'R')):
            h=J[:,q,2]-J[:,0,2]
            for i in range(2,n-2):
                if d[i]<.85 and up[i] and h[i]>-.02 and h[i]==h[i-2:i+3].max(): U.append((k,i,w+nm,round(h[i],2),round(d[i],2)))
    # get-ups
    for w,H,F in(('R',A,fa),('B',B,fb)):
        h=H[:,2]-F
        for i in range(n-30):
            if h[i]<.4 and h[i+1]>=.4 and h[i:i+40].max()>.8: j=i+int(np.argmax(h[i:i+40]>.8)); print('起身',k,w,i,j,'另一人距離',d[i:j+1:5].round(1),'高',(A if w=='B' else B)[i,2].round(2))
def top(L,n=14):
    o=[];
    for x in sorted(L,key=lambda x:-abs(x[0])):
        if all(not(y[1]==x[1] and abs(y[2]-x[2])<20 and y[3]==x[3]) for y in o): o.append(x)
        if len(o)>=n: break
    return o
print('旋轉',top(R)); print('推進',top(K)); 
import itertools
for k,g in itertools.groupby(U,key=lambda x:x[0]): print('膝',k,[x[1:] for x in g])
