import numpy as np; from safe import load
from scipy.spatial.transform import Rotation as Ro
PA=[-1,0,0,0,1,2,3,4,5,6,7,8,9,9,9,12,13,14,16,17,18,19]
OF=np.array([[0,0,0],[.0586,-.0823,-.0177],[-.0603,-.0905,-.0135],[.0044,.1244,-.0384],[.0435,-.3865,.008],[-.0433,-.3837,-.0048],[.0045,.138,.0268],[-.0148,-.4269,-.0374],[.0191,-.42,-.0346],[-.0023,.056,.0029],[.0411,-.0603,.122],[-.0348,-.0621,.1303],[-.0134,.2116,-.0335],[.0717,.114,-.0189],[-.083,.1125,-.0237],[.0101,.0889,.0504],[.1229,.0452,-.019],[-.1132,.0469,-.0085],[.2553,-.0156,-.0229],[-.2601,-.0144,-.0313],[.2657,.0127,-.0074],[-.2691,.0068,-.006]])
C=np.array([[1,0,0],[0,0,1],[0,-1,0.]])   # Z 朝上 → Y 朝上
def fk(p):
    n=len(p['trans']); L=np.concatenate([p['root_orient'],p['pose_body']],1).reshape(n,22,3); R=Ro.from_rotvec(L.reshape(-1,3)).as_matrix().reshape(n,22,3,3)
    G=[C@R[:,0]]; X=[(p['trans']+[-.002,-.24,.028])@C.T]
    for j in range(1,22): q=PA[j]; G.append(G[q]@R[:,j]); X.append(X[q]+G[q]@OF[j])
    return np.stack(G,1),np.stack(X,1)
def two(i): d=load(f'/tmp/w/dl/m/{i}.pkl'); return [fk(d['person1']),fk(d['person2'])]

SW=[0,2,1,3,5,4,6,8,7,9,11,10,12,14,13,15,17,16,19,18,21,20]
def mirror(R):
    """左右鏡射：兩個人一起翻，左右手腳對調。整段連續動作不變"""
    M=np.diag([-1.,1,1]); return [(M@G[:,SW]@M,X[:,SW]*[-1,1,1]) for G,X in R]
_two=two
def two(i): return mirror(_two(i[:-1])) if i.endswith('m') else _two(i)

_three=two
def two(i):
    """W:風格:起:迄 ＝ 100STYLE 走路（一個人），對手是站在正前方 6 公尺的假人，只拿來決定看哪裡"""
    if not i.startswith('W:'): return _three(i)
    from walk100 import walk
    _,st,a,b=i.split(':'); G,X=walk(st); a,b=int(float(a)*60),int(float(b)*60); G,X=G[a:b],X[a:b]; d=X[-1,0]-X[0,0]; d[1]=0; d/=np.linalg.norm(d)
    t=X[-1,0]*[1,0,1]+d*6; y=np.arctan2(-d[0],-d[2]); R=Ro.from_euler('y',y).as_matrix(); g=np.repeat(R[None,None],len(G),0).repeat(22,1); x=np.zeros((len(G),22,3)); x[:,0]=t+[0,.97,0]
    for j in range(1,22): x[:,j]=x[:,PA[j]]+R@OF[j]
    return [(G,X),(g,x)]
