"""新身體 → site/nb.json＋nb.bin（頂點、骨頭、綁定矩陣）"""
import numpy as np,json,sys
GA,GB=(float(x) for x in (sys.argv[1:3] or (-.085,.05)))
lo=np.load('/tmp/bodies/lo.npz'); G=np.load('/tmp/bodies/guard.npz'); o=np.load('/tmp/bodies/old.npz'); ibm=o['ibm']; B=b''; ix={}
def put(k,a): 
    global B; a=np.ascontiguousarray(a); ix[k]=[len(B),int(a.size)]; B+=a.tobytes(); B+=b'\0'*(-len(B)%4)
put('p',lo['p'].astype('<f4')); put('n',lo['n'].astype('<f4')); put('u',lo['u'].astype('<f4')); 
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# 肩膀輔助骨（每邊 3 根，由程式每格算）：半轉骨、不自轉的上臂骨、肩胛骨。權重從原本的 肩／上臂 分出來
NB=[str(x).replace('mixamorig','').strip(':') for x in o['names']]; WF=np.zeros((len(lo['p']),58)); [np.add.at(WF,(np.arange(len(WF)),lo['j'][:,k]),lo['w'][:,k]) for k in range(4)]
from scipy import sparse as sp
_,wd=np.unique(lo['p'].round(5),axis=0,return_inverse=True); wd=wd.ravel(); tw_=wd[lo['T']]; ed=np.r_[tw_[:,[0,1]],tw_[:,[1,2]],tw_[:,[2,0]]]; ed=np.r_[ed,ed[:,::-1]]; nw_=wd.max()+1; AD=sp.csr_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),(nw_,nw_)); AD.data[:]=1; AD=sp.diags(1/np.maximum(np.asarray(AD.sum(1)).ravel(),1))@AD; fst=np.zeros(nw_,int); fst[wd]=np.arange(len(wd))
def smw(W,m,k):   # 沿著表面抹平權重，m 是範圍
    a=W[fst]; mm=m[fst][:,None]
    for _ in range(k): a=a*(1-.6*mm)+(AD@a)*.6*mm
    return a[wd]
for s,S in enumerate(('Left','Right')):
    iS,iA,iF=(NB.index(S+x) for x in('Shoulder','Arm','ForeArm')); P=lo['p']*[1-2*s,1,1]; c=np.array([.203,1.458,.022]); el=np.array([.376,1.259,.019]); ax=el-c; L=np.linalg.norm(ax); ax/=L; u=(P-c)@ax/L; dc=np.linalg.norm(P-c,axis=1); H=52+s*3
    arm=[b for b in range(52) if NB[b].startswith((S+'Arm',S+'ForeArm',S+'Hand'))]; oth=[b for b in range(52) if b not in arm]
    T0=WF[:,arm].sum(1); F=1-WF[:,iA]/np.maximum(T0,1e-9); b_=ax+[1.,0,0]; b_/=np.linalg.norm(b_); g=ss(.21,.12,dc)*ss(-.085,-.015,P[:,1]-c[1])*(P[:,0]>0); T1=T0*(1-g)+g*ss(GA,GB,(P-c)@b_); near=ss(.24,.13,dc)*(P[:,0]>0)
    sh=WF[:,oth]/np.maximum(WF[:,oth].sum(1),1e-9)[:,None]; sh[WF[:,oth].sum(1)<1e-3]=np.eye(len(oth))[oth.index(iS)]
    N_=np.zeros_like(WF); par=(1-near)*(1-T1)+near*np.maximum(0,1-2*T1); ar=(1-near)*T1+near*np.maximum(0,2*T1-1); other=[b for b in range(58) if b>=52]
    N_[:,oth]=sh*par[:,None]; N_[:,other]=WF[:,other]*((1-T1)/np.maximum(1-T0,1e-9)).clip(0,1)[:,None]; N_[:,arm]=WF[:,arm]/np.maximum(T0,1e-9)[:,None]*ar[:,None]; tw=N_[:,iA]*(1-ss(.15,.85,u)); N_[:,iA]-=tw; N_[:,H+1]=tw; N_[:,H]=near*(1-np.abs(2*T1-1))
    g=.8*np.exp(-(((P-[.115,1.40,-.08])/[.075,.085,.09])**2).sum(1))*(P[:,2]<.03)*(P[:,0]>0); tk=[iS,NB.index('Spine2')]; N_[:,H+2]=N_[:,tk].sum(1)*g; N_[:,tk]*=(1-g)[:,None]
    WF=smw(N_,ss(.24,.15,dc)*(P[:,0]>0),12)
WF/=WF.sum(1,keepdims=True); J4=np.argsort(-WF,1)[:,:4]; W4=np.take_along_axis(WF,J4,1); q_=W4.sum(1); print('四根以外的權重 99% 最大',np.percentile(1-q_,[99,100]).round(3)); W4/=q_[:,None]
put('w',W4.astype('<f4')); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); Y=lo['p'][:,1]; c_=np.abs(lo['p'][:,0])<.2; put('f',np.c_[ss(1.540,1.510,Y-1.2*np.maximum(0,np.abs(lo['p'][:,0])-.06)),np.where(c_,ss(1.46,1.49,Y),0)].astype('<f4')); put('j',J4.astype('u1')); put('i',lo['I'].astype('<u2') if len(lo['p'])<65536 else 0/0)
M=np.tile(np.eye(4),(52,1,1)); M[:,:3,:3]=G['R']; M[:,:3,3]=G['t']; ix['inv']=[ (ibm[b]@M[b]).T.ravel().round(7).tolist() for b in range(52)]; ix['bones']=[str(x) for x in o['names']]
ix['neck']=1.515; open('site/nb.bin','wb').write(B); json.dump(ix,open('site/nb.json','w')); print(len(B)//1024,'KB')
W=np.zeros((len(o['p']),52)); [np.add.at(W,(np.arange(len(W)),o['JN'][:,j]),o['W'][:,j]) for j in range(4)]
r=np.linalg.solve(np.einsum('vb,bij->vij',W,G['R']),(o['p']-W@G['t'])[...,None])[...,0]; F=o['I'].reshape(-1,3); c=r[F]; slope=lambda q:q[...,1]-1.2*np.maximum(0,np.abs(q[...,0])-.06); k=(slope(c).min(1)>1.490)&(np.abs(c[...,0]).max(1)<.104); ix['ni']=F[k].ravel().tolist()
# 脖子：新身體的每個頂點對到原本表面的哪個三角形、哪個位置（執行時照原本的頂點和權重貼上去，兩層才會一起動）
P=lo['p']; mk=ss(1.445,1.488,P[:,1])*np.where(P[:,0]<0,ss(.125,.070,-P[:,0]),ss(.135,.088,P[:,0])); s=np.where(mk>0)[0]; near=(c[...,1].max(1)>1.40)&(np.abs(c[...,0]).min(1)<.21); fc=F[near]; A,Bb,C=(r[fc[:,j]] for j in range(3)); e0=Bb-A; e1=C-A; d00=(e0*e0).sum(1); d01=(e0*e1).sum(1); d11=(e1*e1).sum(1); de=d00*d11-d01**2+1e-18; fn=np.cross(e0,e1); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
ti=[];bc=[]
for v in s:
    q=P[v]-A; d20=(q*e0).sum(1); d21=(q*e1).sum(1); b1=(d11*d20-d01*d21)/de; b2=(d00*d21-d01*d20)/de; b=np.c_[1-b1-b2,b1,b2].clip(0); b/=b.sum(1,keepdims=True); g=b[:,:1]*A+b[:,1:2]*Bb+b[:,2:]*C; D=((g-P[v])**2).sum(1)+(fn@lo['n'][v]<.2)*.01; m=D.argmin(); ti+=fc[m].tolist(); bc+=b[m].round(4).tolist()
ix['nk']=dict(v=s.tolist(),m=mk[s].round(4).tolist(),t=ti,b=bc); json.dump(ix,open('site/nb.json','w')); print('脖子',k.sum(),'貼合頂點',len(s))
