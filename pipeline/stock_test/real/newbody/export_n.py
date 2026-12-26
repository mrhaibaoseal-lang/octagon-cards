"""新身體 → site/nb.json＋nb.bin（頂點、骨頭、綁定矩陣）"""
import numpy as np,json,sys; sys.path.insert(0,'/tmp/bodies'); import fighter as fi
import os; BT=float(os.environ.get('BT','.5'))   # 後頸和兩側的上緣往鏡頭反方向退，讓頭的淡出圈蓋在上面，不會互相戳出鋸齒
QL=.85
GA,GB=(float(x) for x in (sys.argv[1:3] or (-.085,.05)))
lo=np.load(fi.f('lo')); G=np.load(fi.f('guard')); o=np.load(fi.f('old')); ibm=o['ibm']; B=b''; ix={}
def put(k,a): 
    global B; a=np.ascontiguousarray(a); ix[k]=[len(B),int(a.size)]; B+=a.tobytes(); B+=b'\0'*(-len(B)%4)
PL=fi.leg(lo['p']); NL=lo['n']
if np.abs(PL-lo['p']).max()>1e-7:   # 小腿形狀（body.json 的 leg）：只改輸出的位置和法線，權重照原本的算
    _,w_=np.unique(lo['p'].round(5),axis=0,return_inverse=True); w_=w_.ravel()
    def nr_(P): f=np.cross(P[lo['T'][:,1]]-P[lo['T'][:,0]],P[lo['T'][:,2]]-P[lo['T'][:,0]]); q=np.zeros((w_.max()+1,3)); [np.add.at(q,w_[lo['T'][:,k]],f) for k in range(3)]; return (q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-12))[w_]
    NL=NL+nr_(PL)-nr_(lo['p']); NL/=np.linalg.norm(NL,axis=1,keepdims=True)
put('p',PL.astype('<f4')); put('n',NL.astype('<f4')); put('u',lo['u'].astype('<f4')); 
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# 肩膀輔助骨（每邊 3 根，由程式每格算）：半轉骨、不自轉的上臂骨、肩胛骨。權重從原本的 肩／上臂 分出來
NB=[str(x).replace('mixamorig','').strip(':') for x in o['names']]; WF=np.zeros((len(lo['p']),58)); [np.add.at(WF,(np.arange(len(WF)),lo['j'][:,k]),lo['w'][:,k]) for k in range(4)]
from scipy import sparse as sp
_,wd=np.unique(lo['p'].round(5),axis=0,return_inverse=True); wd=wd.ravel(); tw_=wd[lo['T']]; ed=np.r_[tw_[:,[0,1]],tw_[:,[1,2]],tw_[:,[2,0]]]; ed=np.r_[ed,ed[:,::-1]]; nw_=wd.max()+1; AD=sp.csr_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),(nw_,nw_)); AD.data[:]=1; AD=sp.diags(1/np.maximum(np.asarray(AD.sum(1)).ravel(),1))@AD; fst=np.zeros(nw_,int); fst[wd]=np.arange(len(wd))
def smw(W,m,k):   # 沿著表面抹平權重，m 是範圍
    a=W[fst]; mm=m[fst][:,None]
    for _ in range(k): a=a*(1-.6*mm)+(AD@a)*.6*mm
    return a[wd]
# 脖子權重：交接線照原本的權重，往下 12 公分慢慢換成新身體自己的權重（沿表面調和內插），頭轉、手抬時才不會折
import scipy.sparse.csgraph, scipy.sparse.linalg
from scipy.spatial import cKDTree
WO=np.zeros((len(o['p']),52)); [np.add.at(WO,(np.arange(len(WO)),o['JN'][:,j]),o['W'][:,j]) for j in range(4)]; ro=np.linalg.solve(np.einsum('vb,bij->vij',WO,G['R']),(o['p']-WO@G['t'])[...,None])[...,0]
def geod(src,Q):
    ln=np.linalg.norm(Q[ed[:,0]]-Q[ed[:,1]],axis=1); g=sp.csr_matrix((ln,(ed[:,0],ed[:,1])),(nw_,nw_)); c=sp.csr_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),(nw_,nw_)); c.data=1/c.data; return sp.csgraph.dijkstra(g.multiply(c).tocsr(),indices=src,min_only=True)
WF=smw(WF,ss(1.48,1.54,lo['p'][:,1])*(np.abs(lo['p'][:,0])<.12),8)   # 脖子用底模自己的權重
for s,S in enumerate(('Left','Right')):
    iS,iA,iF=(NB.index(S+x) for x in('Shoulder','Arm','ForeArm')); P=lo['p']*[1-2*s,1,1]; c=fi.AR; el=fi.EL; ax=el-c; L=np.linalg.norm(ax); ax/=L; u=(P-c)@ax/L; dc=np.linalg.norm(P-c,axis=1); H=52+s*3
    arm=[b for b in range(52) if NB[b].startswith((S+'Arm',S+'ForeArm',S+'Hand'))]; oth=[b for b in range(52) if b not in arm]
    T0=WF[:,arm].sum(1); F=1-WF[:,iA]/np.maximum(T0,1e-9); b_=ax+[1.,0,0]; b_/=np.linalg.norm(b_); g=ss(.21,.12,dc)*ss(-.085,-.015,P[:,1]-c[1])*(P[:,0]>0); T1=T0*(1-g)+g*ss(GA,GB,(P-c)@b_); near=ss(.24,.13,dc)*(P[:,0]>0)
    dy=P[:,1]-c[1]; q_=np.clip(ss(-.03,-.09,dy)*ss(0.0104,-0.0196,P[:,0]-c[0])+ss(.0,-.05,P[:,0]-c[0])*ss(-.02,.02,dy),0,1)*(P[:,0]>0); near=near*(1-QL*q_); T1=T1*(1-QL*q_)   # 側背和斜方肌留在軀幹上：跟著手臂轉的話，手舉高時側背會往外鼓、肩膀上緣會往下掉成平台
    sh=WF[:,oth]/np.maximum(WF[:,oth].sum(1),1e-9)[:,None]; sh[WF[:,oth].sum(1)<1e-3]=np.eye(len(oth))[oth.index(iS)]
    N_=np.zeros_like(WF); par=(1-near)*(1-T1)+near*np.maximum(0,1-2*T1); ar=(1-near)*T1+near*np.maximum(0,2*T1-1); other=[b for b in range(58) if b>=52]
    N_[:,oth]=sh*par[:,None]; N_[:,other]=WF[:,other]*((1-T1)/np.maximum(1-T0,1e-9)).clip(0,1)[:,None]; N_[:,arm]=WF[:,arm]/np.maximum(T0,1e-9)[:,None]*ar[:,None]; tw=N_[:,iA]*(1-ss(.15,.85,u)); N_[:,iA]-=tw; N_[:,H+1]=tw; N_[:,H]=near*(1-np.abs(2*T1-1))
    g=.8*np.exp(-(((P-[.115,1.40+fi.DY,-.08])/[.075,.085,.09])**2).sum(1))*(P[:,2]<.03)*(P[:,0]>0); tk=[iS,NB.index('Spine2')]; N_[:,H+2]=N_[:,tk].sum(1)*g; N_[:,tk]*=(1-g)[:,None]
    WF=smw(N_,ss(.24,.15,dc)*(P[:,0]>0),12)
# 胸廓是一整塊硬的：胸肌正面只留一點點鎖骨和 Spine1，其餘跟胸骨（Spine2）走。不然手往前帶、身體側彎時，胸肌會整片滑過胸骨、擠出一條直稜
CK,CS=(float(x) for x in os.environ.get('CHEST','.8,.8').split(',')); P=lo['p']; i2=NB.index('Spine2'); fz=ss(-.03,.06,P[:,2])*ss(.25,.19,np.abs(P[:,0])); m1=CS*fz*ss(1.20,1.30,P[:,1]); m2=CK*fz*ss(1.47,1.37,P[:,1])*ss(.215,.160,np.abs(P[:,0]))
for b_,m_ in((NB.index('Spine1'),m1),(NB.index('LeftShoulder'),m2),(NB.index('RightShoulder'),m2)): q_=WF[:,b_]*m_; WF[:,b_]-=q_; WF[:,i2]+=q_
WF=smw(WF,ss(-.08,-.02,P[:,2])*ss(.27,.22,np.abs(P[:,0]))*ss(1.12,1.18,P[:,1])*ss(1.50,1.45,P[:,1]),10)
WF/=WF.sum(1,keepdims=True); J4=np.argsort(-WF,1)[:,:4]; W4=np.take_along_axis(WF,J4,1); q_=W4.sum(1); print('四根以外的權重 99% 最大',np.percentile(1-q_,[99,100]).round(3)); W4=np.maximum(W4-np.sort(WF,1)[:,-5:-4],0); W4/=W4.sum(1,keepdims=True)
put('w',W4.astype('<f4')); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); Y=lo['p'][:,1]; c_=ss(.27,.12,np.abs(lo['p'][:,0])); put('f',np.c_[np.ones(len(Y)),0*Y].astype('<f4') if 1 else np.c_[1-(1-ss(1.548,1.522,fi.neck(lo['p'])))*fi.front(lo['p']),c_*ss(1.44,1.50,Y)*(1-ss(-.062,-.034,fi.top(lo['p']))*(BT+.75*(1-fi.front(lo['p']))*ss(.05,.03,lo['p'][:,2])))].astype('<f4')); put('j',J4.astype('u1')); put('i',lo['I'].astype('<u2') if len(lo['p'])<65536 else 0/0)
M=np.tile(np.eye(4),(52,1,1)); M[:,:3,:3]=G['R']; M[:,:3,3]=G['t']; ix['inv']=[ (ibm[b]@M[b]).T.ravel().round(7).tolist() for b in range(52)]; ix['bones']=[str(x) for x in o['names']]
PAR={'LeftUpLeg':'Hips','RightUpLeg':'Hips','Spine':'Hips','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck','LeftShoulder':'Spine2','RightShoulder':'Spine2','LeftArm':'LeftShoulder','RightArm':'RightShoulder'}   # 標準身體的關節位移，換成每根骨頭相對父骨的偏移，執行時加在原本骨架上
ix['dj']={}
for b_,p_ in PAR.items(): q_=np.array(fi.REST[b_]['d'])-np.array(fi.REST[p_]['d']); ip=NB.index(p_); wb=np.linalg.inv(ibm[ip])[:3,:3]; ix['dj'][b_]=(wb.T/np.linalg.norm(wb,axis=0)[:,None]@G['R'][ip]@q_).round(6).tolist()
ix['neck']=1.515; open(f'site/nb_{fi.K}.bin','wb').write(B); json.dump(ix,open(f'site/nb_{fi.K}.json','w')); print(len(B)//1024,'KB')
ix.update(ni=[],hx=[0,0],nk=dict(v=[],m=[],w=[],t=[],b=[],s=[],r=[]),ok=dict(v=[],o=[],m=[],s=[],t=[],b=[])); json.dump(ix,open(f'site/nb_{fi.K}.json','w'))
