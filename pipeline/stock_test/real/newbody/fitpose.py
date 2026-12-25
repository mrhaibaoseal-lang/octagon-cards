"""把模型擺成官方全身照的姿勢，解出鏡頭：python fitpose.py 代號 → pose_代號.npz；標記點在 marks_代號.json（全圖像素）"""
import sys,json,numpy as np
from rig import *
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy import ndimage as nd
import os
K=sys.argv[1]; VW=os.environ.get('VIEW2',''); G=Rig(K); MK=json.load(open(H+f'marks_{K}{VW}.json')); im=Image.open(MK['photo']).convert('RGBA'); A=np.asarray(im)[...,3]>128; Hh,Ww=A.shape; DS=4; F=MK.get('dist',4.2)/1.8*Hh*1.0
DOF=[('Hips',3,1.),('Spine1',3,.02),('Spine2',3,.02),('Neck',3,.10),('Head',3,.3)]
for s in('Left','Right'): DOF+=[(s+'Shoulder',3,.06),(s+'Arm',3,.8),(s+'ForeArm',3,.6),(s+'Hand',3,.3),(s+'UpLeg',3,.35),(s+'Leg',3,.25),(s+'Foot',3,.35)]
n=sum(d for _,d,_ in DOF); pri=np.concatenate([[1/s]*d for _,d,s in DOF]+[[0,0,0]])
pri[2]=1/MK.get('hip_roll',.02); TW=np.radians(MK.get('twist',0))/2
# 鎖骨：放鬆站著時比綁定姿勢上抬約 4 度（跟標準身體的直立圖同一組）。放開會被輪廓往下壓、往後扭 10～30 度，看起來就是垂肩、粗脖子
_b=[b for b,_,_ in DOF]; CI=[3*_b.index(s_+'Shoulder') for s_ in('Left','Right')]; CL0=np.zeros(len(pri)); CS=MK.get('clav',[4,4])
for i_,sg,c_ in zip(CI,(1,-1),CS): pri[i_:i_+3]=[1/.002,1/MK.get('clav_fb',.002),1/.002]; CL0[i_+2]=sg*np.radians(c_)
#   # 骨盆左右放平；胸口比骨盆多轉幾度由照片的胸骨線量（標記檔 twist，每人幾度以內）
for i_ in(3,6): pri[i_:i_+3]=[1/.003,1/.003,1/MK.get('side',.04)]   # 脊椎：前後彎給一點、扭轉鎖住、側彎放鬆。照片裡的人站直，放開就會把胸擰去配合輪廓
# 硬性上限（度）：上面的權重會被幾千個輪廓點推過去，真人放鬆站著不會超過的角度直接鎖住
LB=np.full(len(pri),-np.inf); UB=-LB
def lim(i,c,w): LB[i]=np.radians(c-w); UB[i]=np.radians(c+w)
lim(1,MK.get('yaw',25),MK.get('yaw_w',6)); lim(2,0,3)
for i_ in(3,6): lim(i_,0,4); lim(i_+1,MK.get('twist',0)/2,MK.get('twist_w',1)); lim(i_+2,0,2)
for i_,sg,c_ in zip(CI,(1,-1),CS): lim(i_,0,2); lim(i_+1,0,6); lim(i_+2,sg*c_,2)
def un(x):
    o={}; i=0
    for b,d,_ in DOF: o[b]=x[i:i+d]; i+=d
    return o,x[i:i+3]
cy=G.sc[1]*.92
def cam(P): z=F_-0*P[:,2]; d=DST-P[:,2]; return np.c_[Ww/2+F*P[:,0]/d,Hh/2-F*(P[:,1]-cy)/d,d]
DST=MK.get('dist',4.2); F_=F
# 標記點：骨頭名，或 "身體點 x,y,z"（中性姿勢，公尺，未縮放）→ 找最近的皮膚頂點
B=G.parts['Body']; hd=G.parts['Head']; jt=[];jv=[];vt=[];vv=[]
for k,v in MK['pts'].items():
    if k in G.ix: jt.append(G.ix[k]); jv.append(v)
    elif k.startswith('@'): q=(np.array([float(a) for a in k[1:].split(',')])+[0,G.DY,0])*G.sc; vt.append(('Body',cKDTree(B['p']).query(q)[1])); vv.append(v)
    elif k in('top','chin'): p=hd['p']; i=p[:,1].argmax() if k=='top' else np.argmax(np.where(np.abs(p[:,0])<.01,p[:,2]-3.*p[:,1],-9)); vt.append(('Head',i)); vv.append(v)
    elif k in('eyeL','eyeR'): e=G.parts['Eye_'+k[-1]]['p']; vt.append(('Eye_'+k[-1],e[:,2].argmax())); vv.append(v)
    elif k=='nose': p=hd['p']; c=(np.abs(p[:,0])<.008)&(p[:,1]>G.parts['Eye_L']['p'][:,1].min()-.05); vt.append(('Head',np.where(c,p[:,2],-9).argmax())); vv.append(v)
FW=np.array([MK.get('body_w',1.) if a=='Body' else MK.get('face_w',7.) for a,_ in vt])   # 臉的朝向由五官決定，不能被幾千個輪廓點蓋過去
jv=np.array(jv,float); vv=np.array(vv,float).reshape(-1,2)
lv=[];lvd=0
if MK.get('warp'): _w=list(MK['warp'].items())[:2]; lv=[cKDTree(B['p']).query((np.array([float(a) for a in k[1:].split(',')])+[0,G.DY,0])*G.sc)[1] for k,_ in _w]; lvd=_w[0][1][1]-_w[1][1][1]
def res(x,cor=None,wl=1.):
    rot,rt=un(x); R,t=G.fk({**G.fist,**rot},rt); J=np.einsum('bij,bj->bi',R,G.J)+t; r=[(cam(J[jt])[:,:2]-jv).ravel()/18*wl]
    if vt: r.append(((cam(np.array([G.pose(G.parts[a],R,t,[i])[0][0] for a,i in vt]))[:,:2]-vv)*FW[:,None]).ravel()/12*wl)
    if cor:
        for a,ii,tg,nn in cor: q=((cam(G.pose(G.parts[a],R,t,ii)[0])[:,:2]-tg)*nn).sum(1)/9; r.append(q)
    if lv: q=cam(np.array([G.pose(G.parts['Body'],R,t,[i])[0][0] for i in lv]))[:,1]; r.append([(q[0]-q[1]-lvd)/3]*3)   # 兩邊乳頭的高低差照照片：只管胸口有沒有歪一邊，左右位置不管（那會把胸擰轉）
    # 骨盆朝向由肚臍在腰上的位置量出來（標記檔 yaw），不讓輪廓去猜
    x_=(x-CL0)*pri; x_[[4,7]]=(x[[4,7]]-TW)/MK.get('twist_s',.003); r.append(x_); r.append([(x[1]-np.radians(MK['yaw']))/MK.get('yaw_s',.004)]*3); return np.concatenate(r)
def rend(x,ds=DS):
    rot,rt=un(x); R,t=G.fk({**G.fist,**rot},rt); P=[];T=[];own=[];o=0
    for a in('Body','Head','Shorts','GloveL','GloveR'):
        q=G.parts[a]; c=cam(G.pose(q,R,t)[0]); P.append(c*[1/ds,1/ds,1]); T.append(q['T']+o); own+=[(a,o,len(c))]; o+=len(c)
    P=np.concatenate(P); T=np.concatenate(T); Z,I=zbuf(P,T,Ww//ds,Hh//ds); return P,T,Z,I,own
if __name__=='__main__':
    x=np.zeros(n+3); f_=np.isfinite(LB); x[f_]=(LB+UB)[f_]/2; x=least_squares(res,x,bounds=(LB,UB),x_scale='jac',loss='soft_l1',max_nfev=60).x; print('標記點誤差 px',np.abs(res(x)[:2*len(jt)]*18).reshape(-1,2).max(1).round().tolist())
    a=A[:Hh//DS*DS,::1][::DS,::DS][:Hh//DS,:Ww//DS]; e=a&~nd.binary_erosion(a); g=nd.gaussian_filter(a.astype(float),2); gy,gx=np.gradient(g); E=np.argwhere(e); E=E[(E[:,0]>2)&(E[:,0]<a.shape[0]-3)&(E[:,1]>2)&(E[:,1]<a.shape[1]-3)]; En=np.c_[gx[E[:,0],E[:,1]],gy[E[:,0],E[:,1]]]; En/=np.linalg.norm(En,axis=1,keepdims=True)+1e-9; tr=cKDTree(np.c_[E[:,::-1],En*18])
    for it in range(MK.get('iters',7)):
        P,T,Z,I,own=rend(x); m=I>=0; gm=nd.gaussian_filter(m.astype(float),2); my,mx=np.gradient(gm); b=np.argwhere(m&~nd.binary_erosion(m)); b=b[(b[:,1]>2)&(b[:,1]<m.shape[1]-3)&(b[:,0]>2)&(b[:,0]<m.shape[0]-3)][::2]; bn=np.c_[mx[b[:,0],b[:,1]],my[b[:,0],b[:,1]]]; bn/=np.linalg.norm(bn,axis=1,keepdims=True)+1e-9; d,i=tr.query(np.c_[b[:,::-1],bn*18]); ok=d<(26 if it<3 else 15); tri=T[I[b[:,0],b[:,1]]]; vi=tri[np.arange(len(b)),np.linalg.norm(P[tri][...,:2]-b[:,None,::-1],axis=2).argmin(1)]; cor=[]
        for a_,o,k in own:
            if a_=='Shorts': continue
            s=ok&(vi>=o)&(vi<o+k); cor.append((a_,vi[s]-o,E[i[s]][:,::-1]*DS*1.+(P[vi[s]][:,:2]-b[s][:,::-1])*DS*0+DS/2,En[i[s]]))
        x=least_squares(res,x,args=(cor,MK.get('mark_wl',.5)),bounds=(LB,UB),loss='soft_l1',max_nfev=12).x; print(it,'輪廓中位/90% px',np.percentile(d[ok]*DS,[50,90]).round(1),'對不上',(~ok).mean().round(2),flush=True)
    # 身體解好後單獨重解脖子和頭：一起解會推出「脖子轉 100 度、頭再反轉回來」的怪姿勢，接縫會裂。頭相對胸口的轉角兩節各分一半，再用五官微調
    from scipy.spatial.transform import Rotation as Rn
    iN=3*[b for b,_,_ in DOF].index('Neck'); fc=[(a_,i_,v_) for (a_,i_),v_ in zip(vt,vv) if a_!='Body']; tot=(Rn.from_rotvec(x[iN:iN+3])*Rn.from_rotvec(x[iN+3:iN+6])).as_rotvec(); h0=np.r_[tot/2,tot/2]
    def r2(h):
        y_=x.copy(); y_[iN:iN+6]=h; rot,rt=un(y_); R,t=G.fk({**G.fist,**rot},rt); q=cam(np.array([G.pose(G.parts[a_],R,t,[i_])[0][0] for a_,i_,_ in fc]))[:,:2]-np.array([v_ for *_,v_ in fc]); return np.r_[(q-q.mean(0)*MK.get('head_free',.4)).ravel()/12,(h-h0)/1.5,(h[:3]-h[3:])/.25]
    h=least_squares(r2,h0,max_nfev=40).x; print('脖子、頭轉角（度）',np.degrees(np.linalg.norm(h[:3])).round(),np.degrees(np.linalg.norm(h[3:])).round(),'原本脖子',np.degrees(np.linalg.norm(x[iN:iN+3])).round()); x[iN:iN+6]=h
    # 體型：輪廓往外差幾公分 → 建議的 size（正＝照片比較粗）
    P,T,Z,I,own=rend(x); m=I>=0; gm=nd.gaussian_filter(m.astype(float),2); my,mx=np.gradient(gm); b=np.argwhere(m&~nd.binary_erosion(m)); b=b[(b[:,1]>2)&(b[:,1]<m.shape[1]-3)&(b[:,0]>2)&(b[:,0]<m.shape[0]-3)]; bn=np.c_[mx[b[:,0],b[:,1]],my[b[:,0],b[:,1]]]; bn/=np.linalg.norm(bn,axis=1,keepdims=True)+1e-9; d,i=tr.query(np.c_[b[:,::-1],bn*18]); ok=d<30; tri=T[I[b[:,0],b[:,1]]]; vi=tri[:,0]; nb=len(B['p']); s=ok&(vi<nb); off=-((E[i[s]][:,::-1]-b[s][:,::-1])*bn[s]).sum(1)*DS*DST/F*100
    import os; os.environ['FT']=K; import fighter as FT_; y=B['p'][vi[s]]/G.sc; print('各部位要加的公分（照片－模型）')
    for r_ in('shoulder','arm','forearm','chest','back','waist','thigh','calf'):
        FT_.CFG=dict(FT_.CFG,size={r_:100}); w=FT_.size(y); f=w>.5; print('  ',r_,'左' ,np.median(off[f&(y[:,0]>0)]).round(2) if (f&(y[:,0]>0)).sum()>3 else '-','右',np.median(off[f&(y[:,0]<0)]).round(2) if (f&(y[:,0]<0)).sum()>3 else '-')
    np.savez(H+f'pose_{K}{VW}.npz',x=x); P,T,Z,I,own=rend(x,2); m=I>=0; ph=np.asarray(im.resize((Ww//2,Hh//2)))[...,:3].astype(float); ph[~A[::2,::2][:Hh//2,:Ww//2]]=110; ov=ph.copy(); ed=m&~nd.binary_erosion(m,iterations=2); ov[ed[:Hh//2,:Ww//2]]=(0,255,0)
    tri=P[T]; fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); 
    q=np.concatenate([G.pose(G.parts[a_],*G.fk({**G.fist,**un(x)[0]},un(x)[1]))[0] for a_,_,_ in own]); fn=np.cross(q[T[:,1]]-q[T[:,0]],q[T[:,2]]-q[T[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; sh=(.25+.75*np.clip(fn@np.array([.35,.45,.82]),0,1))*230; g_=np.where(m,sh[I],110)[...,None]*np.ones(3); Image.fromarray(np.hstack([ph,ov,g_]).clip(0,255).astype('u1')).save(f'/tmp/fit_{K}{VW}.jpg')
