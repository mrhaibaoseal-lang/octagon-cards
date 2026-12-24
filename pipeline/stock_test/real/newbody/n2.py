import sys,numpy as np,json; sys.path.insert(0,'/tmp/bodies')
from fighter import f as fl,REST as rest
from scipy.spatial.transform import Rotation as Ro
z=np.load('n1.npz'); N=[str(x) for x in z['names']]; par=[str(x) for x in z['par']]; h=z['h']; t=z['t']; W=z['W']; rest=dict(rest); rest['LeftShoulder']=dict(rest['LeftShoulder'],h=[-rest['RightShoulder']['h'][0]]+list(rest['RightShoulder']['h'][1:])); H1=np.array([rest[n]['h'] for n in N]);   # 骨架的左鎖骨根部比右邊高 1.3 公分，直接照用左肩會擠出一道摺痕
ix={n:i for i,n in enumerate(N)}
nxt={'Hips':'Spine','Spine':'Spine1','Spine1':'Spine2','Spine2':'Neck','Neck':'Head'}
for s in('Left','Right'): nxt.update({s+'Shoulder':s+'Arm',s+'Arm':s+'ForeArm',s+'ForeArm':s+'Hand',s+'UpLeg':s+'Leg',s+'Leg':s+'Foot',s+'Foot':s+'ToeBase'})
KT=1.075
# 1 只改長度：方向不動，每根骨頭沿軸向縮放到目標長度，粗細乘 KT
A=[None]*len(N); h2=np.zeros_like(h); order=sorted(range(len(N)),key=lambda i:(0 if par[i]=='' else 1)); done=set()
def go(i):
    if i in done: return
    p=par[i]
    if p: j=ix[p]; go(j); M,c=A[j]; h2[i]=M@h[i]+c
    else: h2[i]=H1[i]
    d=t[i]-h[i]; l=np.linalg.norm(d); d/=l; k=np.linalg.norm(H1[ix[nxt[N[i]]]]-H1[i])/l if N[i] in nxt else KT
    if N[i].endswith('Shoulder') or N[i] in('Hips',): k=KT
    M=KT*np.eye(3)+(k-KT)*np.outer(d,d); A[i]=(M,h2[i]-M@h[i]); done.add(i); print(N[i],'長度倍率',round(k,3))
[go(i) for i in range(len(N))]
print('肩、髖位置差',{n:(h2[ix[n]]-H1[ix[n]]).round(3).tolist() for n in('LeftArm','LeftUpLeg','Neck','Head','LeftFoot')})
def lbs(v,W,A): return sum(W[:,i:i+1]*(v@A[i][0].T+A[i][1]) for i in range(len(A)))
x1=lbs(z['v1'],W,A)
# 2 擺到舊身體的中性姿勢（純旋轉＋位移，關節對準）
Rg=[]
for i,n in enumerate(N):
    if n in nxt and not n.endswith('Shoulder') and n not in('Hips','Spine','Spine1','Spine2','Neck'):
        a=h2[ix[nxt[n]]]-h2[i]; b=H1[ix[nxt[n]]]-H1[i]; R=Ro.align_vectors([b/np.linalg.norm(b)],[a/np.linalg.norm(a)])[0].as_matrix()
        c=np.cross(a,b); 
    else: R=None
    Rg.append(R)
for i,n in enumerate(N):
    if n.endswith('Foot'): Rg[i]=np.eye(3)
    if Rg[i] is None: Rg[i]=Rg[ix[par[i]]] if n.endswith('Hand') else np.eye(3)
Rg=[(R,H1[i]-R@h2[i]) for i,R in enumerate(Rg)]; xr=lbs(x1,W,Rg); print('範圍',xr.min(0).round(3),xr.max(0).round(3)); print('轉角',{n:round(np.degrees(Ro.from_matrix(Rg[i][0]).magnitude()),1) for i,n in enumerate(N) if n.startswith('Left')})
from scipy.spatial import cKDTree
d,i3=cKDTree(z['v1']).query(z['v3'],k=4,workers=-1); a=1/(d+1e-5)**2; a/=a.sum(1,keepdims=True); W3=(W[i3]*a[...,None]).sum(1); y1=lbs(z['v3'],W3,A); yr=lbs(y1,W3,Rg); print('腳底',xr[:,1].min())
np.savez(fl('n2'),W3=W3.astype('f4'),y1=y1,yr=yr,x1=x1,xr=xr,Rg=np.array([a for a,_ in Rg]),tg=np.array([b for _,b in Rg]),As=np.array([a for a,_ in A]),ts=np.array([b for _,b in A]))
