"""新身體 → site/nb.json＋nb.bin（頂點、骨頭、綁定矩陣）"""
import numpy as np,json,sys; sys.path.insert(0,'/tmp/bodies'); import fighter as fi
import os; BT=float(os.environ.get('BT','.5'))   # 後頸和兩側的上緣往鏡頭反方向退，讓頭的淡出圈蓋在上面，不會互相戳出鋸齒
GA,GB=(float(x) for x in (sys.argv[1:3] or (-.085,.05)))
lo=np.load(fi.f('lo')); G=np.load(fi.f('guard')); o=np.load(fi.f('old')); ibm=o['ibm']; B=b''; ix={}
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
# 脖子權重：交接線照原本的權重，往下 12 公分慢慢換成新身體自己的權重（沿表面調和內插），頭轉、手抬時才不會折
import scipy.sparse.csgraph, scipy.sparse.linalg
from scipy.spatial import cKDTree
WO=np.zeros((len(o['p']),52)); [np.add.at(WO,(np.arange(len(WO)),o['JN'][:,j]),o['W'][:,j]) for j in range(4)]; ro=np.linalg.solve(np.einsum('vb,bij->vij',WO,G['R']),(o['p']-WO@G['t'])[...,None])[...,0]
def geod(src,Q):
    ln=np.linalg.norm(Q[ed[:,0]]-Q[ed[:,1]],axis=1); g=sp.csr_matrix((ln,(ed[:,0],ed[:,1])),(nw_,nw_)); c=sp.csr_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),(nw_,nw_)); c.data=1/c.data; return sp.csgraph.dijkstra(g.multiply(c).tocsr(),indices=src,min_only=True)
Q=lo['p'][fst].astype(float); src=np.where((fi.top(Q)>-.014)&(np.abs(Q[:,0])<.15))[0]; d=geod(src,Q); fr=np.where((d>0)&(d<.12))[0]; L=(sp.identity(nw_)-AD).tocsr(); nn_=cKDTree(ro).query(Q[src],k=6); w_=1/(nn_[0]+.003)**2; w_/=w_.sum(1,keepdims=True)
a=WF[fst]; a[src]=0; a[src,:52]=(WO[nn_[1]]*w_[...,None]).sum(1); ou=np.setdiff1d(np.arange(nw_),fr); a[fr]=sp.linalg.splu(L[fr][:,fr].tocsc()).solve(-(L[fr][:,ou]@a[ou])); a=np.maximum(a,0); WF=(a/a.sum(1,keepdims=True))[wd]
for s,S in enumerate(('Left','Right')):
    iS,iA,iF=(NB.index(S+x) for x in('Shoulder','Arm','ForeArm')); P=lo['p']*[1-2*s,1,1]; c=fi.AR; el=fi.EL; ax=el-c; L=np.linalg.norm(ax); ax/=L; u=(P-c)@ax/L; dc=np.linalg.norm(P-c,axis=1); H=52+s*3
    arm=[b for b in range(52) if NB[b].startswith((S+'Arm',S+'ForeArm',S+'Hand'))]; oth=[b for b in range(52) if b not in arm]
    T0=WF[:,arm].sum(1); F=1-WF[:,iA]/np.maximum(T0,1e-9); b_=ax+[1.,0,0]; b_/=np.linalg.norm(b_); g=ss(.21,.12,dc)*ss(-.085,-.015,P[:,1]-c[1])*(P[:,0]>0); T1=T0*(1-g)+g*ss(GA,GB,(P-c)@b_); near=ss(.24,.13,dc)*(P[:,0]>0)
    sh=WF[:,oth]/np.maximum(WF[:,oth].sum(1),1e-9)[:,None]; sh[WF[:,oth].sum(1)<1e-3]=np.eye(len(oth))[oth.index(iS)]
    N_=np.zeros_like(WF); par=(1-near)*(1-T1)+near*np.maximum(0,1-2*T1); ar=(1-near)*T1+near*np.maximum(0,2*T1-1); other=[b for b in range(58) if b>=52]
    N_[:,oth]=sh*par[:,None]; N_[:,other]=WF[:,other]*((1-T1)/np.maximum(1-T0,1e-9)).clip(0,1)[:,None]; N_[:,arm]=WF[:,arm]/np.maximum(T0,1e-9)[:,None]*ar[:,None]; tw=N_[:,iA]*(1-ss(.15,.85,u)); N_[:,iA]-=tw; N_[:,H+1]=tw; N_[:,H]=near*(1-np.abs(2*T1-1))
    g=.8*np.exp(-(((P-[.115,1.40,-.08])/[.075,.085,.09])**2).sum(1))*(P[:,2]<.03)*(P[:,0]>0); tk=[iS,NB.index('Spine2')]; N_[:,H+2]=N_[:,tk].sum(1)*g; N_[:,tk]*=(1-g)[:,None]
    WF=smw(N_,ss(.24,.15,dc)*(P[:,0]>0),12)
WF/=WF.sum(1,keepdims=True); J4=np.argsort(-WF,1)[:,:4]; W4=np.take_along_axis(WF,J4,1); q_=W4.sum(1); print('四根以外的權重 99% 最大',np.percentile(1-q_,[99,100]).round(3)); W4=np.maximum(W4-np.sort(WF,1)[:,-5:-4],0); W4/=W4.sum(1,keepdims=True)
put('w',W4.astype('<f4')); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); Y=lo['p'][:,1]; c_=ss(.27,.12,np.abs(lo['p'][:,0])); put('f',np.c_[1-(1-ss(1.548,1.522,fi.neck(lo['p'])))*fi.front(lo['p']),c_*ss(1.44,1.50,Y)*(1-ss(-.062,-.034,fi.top(lo['p']))*(BT+.75*(1-fi.front(lo['p']))*ss(.05,.03,lo['p'][:,2])))].astype('<f4')); put('j',J4.astype('u1')); put('i',lo['I'].astype('<u2') if len(lo['p'])<65536 else 0/0)
M=np.tile(np.eye(4),(52,1,1)); M[:,:3,:3]=G['R']; M[:,:3,3]=G['t']; ix['inv']=[ (ibm[b]@M[b]).T.ravel().round(7).tolist() for b in range(52)]; ix['bones']=[str(x) for x in o['names']]
ix['neck']=1.515; open(f'site/nb_{fi.K}.bin','wb').write(B); json.dump(ix,open(f'site/nb_{fi.K}.json','w')); print(len(B)//1024,'KB')
W=np.zeros((len(o['p']),52)); [np.add.at(W,(np.arange(len(W)),o['JN'][:,j]),o['W'][:,j]) for j in range(4)]
UL='hem' in fi.CFG or fi.CFG.get('under')   # 墊底的舊脖子跟新身體走（照片流程的選手；其他人在 body.json 加 under:1）
r=np.linalg.solve(np.einsum('vb,bij->vij',W,G['R']),(o['p']-W@G['t'])[...,None])[...,0]; F=o['I'].reshape(-1,3); c=r[F]; slope=fi.neck; k=(slope(c).min(1)>1.503)&(((np.abs(c[...,0]).max(1)<.082)&(c[...,2].min(1)>.042))|((np.abs(c[...,0]).max(1)<.064)&(c[...,1].min(1)>1.578))) if UL else (slope(c).min(1)>1.503)&(((np.abs(c[...,0]).max(1)<.072)&(c[...,2].min(1)>.058)&(fi.front(c).max(1)>.12))|((np.abs(c[...,0]).max(1)<.064)&(c[...,1].min(1)>1.578)&(c[...,2].min(1)>.05))); ix['ni']=F[k].ravel().tolist()
import os
FA=float(os.environ.get('FA','.5'))   # 喉嚨那段反過來由新皮膚帶（1＝完全），低頭時才不會鼓出一袋
# 交接線（1.545 以上）照原本表面走；往下 11 公分內的位移用雙調和內插（事先解好每個頂點吃交接線幾成），不會擠出皺片
def smooth_ring(P):
    global HB
    el_=ed; ln=np.linalg.norm(P[fst][el_[:,0]]-P[fst][el_[:,1]],axis=1); g=sp.csr_matrix((ln,(el_[:,0],el_[:,1])),(nw_,nw_)); g=sp.csr_matrix((np.maximum(ln,1e-6),(el_[:,0],el_[:,1])),(nw_,nw_)).minimum(1) if 0 else g
    A_=sp.coo_matrix((np.ones(len(el_)),(el_[:,0],el_[:,1])),(nw_,nw_)).tocsr(); g=g.multiply(A_.power(-1)).tocsr()   # 重複的邊取平均
    src=np.where((fi.top(P[fst])>-.011)&(np.abs(P[fst][:,0])<.15))[0]; d=sp.csgraph.dijkstra(g,indices=src,min_only=True); fr=np.where((d>0)&(d<.11))[0]; L=sp.identity(nw_)-AD; B=(L.T@L).tocsr(); X=sp.linalg.splu(B[fr][:,fr].tocsc()).solve(-B[fr][:,src].toarray())
    kp=np.abs(X).max(0)>1e-3; X=X[:,kp]; HB=(src[kp],fr,X); print('交接線頂點',len(src),'內插頂點',len(fr),'權重範圍',X.min().round(2),X.max().round(2),'合計最大',X.sum(1).max().round(2)); m=np.where(d<.11,ss(.11,0,d),0); m[src]=1; m[fr]=np.minimum(m[fr],.96); W_=ss(.02,0,d); global NW; NW=W_[wd]; return m[wd]
import scipy.sparse.csgraph, scipy.sparse.linalg
# 脖子：新身體的每個頂點對到原本表面的哪個三角形、哪個位置（執行時照原本的頂點和權重貼上去，兩層才會一起動）
P=lo['p']; ds_=smooth_ring(P); mk=ds_; s=np.where(mk>0)[0]; near=(c[...,1].max(1)>1.40)&(np.abs(c[...,0]).min(1)<.21); fc=F[near]; A,Bb,C=(r[fc[:,j]] for j in range(3)); e0=Bb-A; e1=C-A; d00=(e0*e0).sum(1); d01=(e0*e1).sum(1); d11=(e1*e1).sum(1); de=d00*d11-d01**2+1e-18; fn=np.cross(e0,e1); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
ti=[];bc=[]
for v in s:
    q=P[v]-A; d20=(q*e0).sum(1); d21=(q*e1).sum(1); b1=(d11*d20-d01*d21)/de; b2=(d00*d21-d01*d20)/de; b=np.c_[1-b1-b2,b1,b2].clip(0); b/=b.sum(1,keepdims=True); g=b[:,:1]*A+b[:,1:2]*Bb+b[:,2:]*C; D=((g-P[v])**2).sum(1)+(fn@lo['n'][v]<.2)*.01; m=D.argmin(); ti+=fc[m].tolist(); bc+=b[m].round(4).tolist()
src,fr,X=HB; pos={v:i for i,v in enumerate(s.tolist())}; sr=[pos[fst[a]] for a in src]; fi_=[]; fw=[]
row={a:i for i,a in enumerate(fr)}; put('hx',X.astype('<f4')); ix['nk']=dict(v=s.tolist(),m=(1-FA*fi.front(P[s])).round(3).tolist(),w=(NW[s]*(1-FA*fi.front(P[s]))).round(3).tolist(),t=ti,b=bc,s=sr,r=[row.get(a,-1) for a in wd[s].tolist()]);
open(f'site/nb_{fi.K}.bin','wb').write(B)
json.dump(ix,open(f'site/nb_{fi.K}.json','w')); print('脖子',k.sum(),'貼合頂點',len(s))

# 反過來：原本脖子的下緣（斜方肌一帶）動起來會自己折到，改成貼在新身體上，越往上越照原本
T=lo['T']; ct=lo['p'][T]; ok=(ct[...,1].max(1)>1.38)&(np.abs(ct[...,0]).max(1)<.21); T=T[ok]; A,Bb,C=(lo['p'][T[:,j]] for j in range(3)); e0=Bb-A; e1=C-A; d00=(e0*e0).sum(1); d01=(e0*e1).sum(1); d11=(e1*e1).sum(1); de=d00*d11-d01**2+1e-18; fn=np.cross(e0,e1); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
U=np.unique(F[k]); on=o['n'] if 'n' in o.files else None; sl=slope(r[U]); m=(1-ss(1.522+.018*FA,1.556+.029*FA,sl))*np.maximum(fi.front(r[U]),ss(1.572,1.560,r[U][:,1])); m=np.maximum(m,UL*ss(1.622,1.600,r[U][:,1])*(1-fi.front(r[U]))) if UL else m;   # 後頸兩側墊底的那片也跟著新身體，不然轉頭會從脖子旁邊翹出來、後頸露出黑洞
q_=m>0; ov=U[q_]; of=[]; ti=[];bc=[];ds=[]
for v in ov:
    q=r[v]-A; d20=(q*e0).sum(1); d21=(q*e1).sum(1); b1=(d11*d20-d01*d21)/de; b2=(d00*d21-d01*d20)/de; b=np.c_[1-b1-b2,b1,b2].clip(0); b/=b.sum(1,keepdims=True); g=b[:,:1]*A+b[:,1:2]*Bb+b[:,2:]*C; D=((g-r[v])**2).sum(1); j=D.argmin(); of.append((r[v]-g[j]).round(5).tolist()); ti+=T[j].tolist(); bc+=b[j].round(4).tolist(); ds.append(D[j]**.5)
print('舊脖子貼合',len(ov),'距離 mm 中位/最大',np.round(np.percentile(ds,[50,95,100])*1000,1))
# 裙邊側面的外緣完全跟著新身體、再沉進皮膚下，轉頭聳肩時才不會翹出一片鋸齒
kf=F[k]; rk=r.round(5); _,wk=np.unique(rk,axis=0,return_inverse=True); wk=wk.ravel(); tk=wk[kf]; ek=np.sort(np.r_[tk[:,[0,1]],tk[:,[1,2]],tk[:,[2,0]]],1); uk,ck=np.unique(ek,axis=0,return_counts=True); fk=np.zeros(wk.max()+1,int); fk[wk]=np.arange(len(wk)); rim=r[fk[np.unique(uk[ck==1])]]; rim=rim[(np.abs(rim[:,0])>.045)&(rim[:,1]<1.585)|(rim[:,1]<1.53)]; dr=cKDTree(rim).query(r[ov])[0]; e_=ss(.020,.003,dr)*(1. if UL else 0.); m_=np.maximum(m[q_],e_); o_=np.array([of[i] if ds[i]>.002 else [0,0,0] for i in range(len(of))])*(1-e_)[:,None]; s__=np.maximum(.004*(1-ss(1.520,1.545,sl[q_])),.007*e_); print('裙邊外緣點',len(rim),'影響',(e_>0).sum())
ix['ok']=dict(v=ov.tolist(),o=o_.round(5).tolist(),m=m_.round(4).tolist(),s=s__.round(5).tolist(),t=ti,b=bc); json.dump(ix,open(f'site/nb_{fi.K}.json','w'))
if len(sys.argv)>3:
    ds=np.array(ds); print('遠的',np.c_[r[ov],slope(r[ov]),m[q_],ds*1000][ds>.004].round(3))
    hi_=U[(np.abs(r[U,0])>.07)]; print('側邊',np.c_[r[hi_],slope(r[hi_])][np.argsort(r[hi_,1])].round(3)[::3])
