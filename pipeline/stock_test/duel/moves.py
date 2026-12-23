"""兩人同步對打 → 鏡頭座標的骨頭旋轉。python export.py 編號 起 迄"""
from sm import *; import sys,json
from scipy.ndimage import gaussian_filter1d as gf
i,t0,t1='1800',1.,62.; pad=60; a,b=int(t0*60),int(t1*60)
N=['Hips','LeftUpLeg','RightUpLeg','LowerBack','LeftLeg','RightLeg','Spine','LeftFoot','RightFoot','Spine1','LeftToeBase','RightToeBase','Neck','LeftShoulder','RightShoulder','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand']
R=two(i); D=[]
for G,X in R:
    q=Ro.from_matrix(G.reshape(-1,3,3)).as_quat().reshape(len(G),22,4)
    for f in range(1,len(q)): s=(q[f]*q[f-1]).sum(1)<0; q[f][s]*=-1
    q=gf(q,1.1,axis=0); q/=np.linalg.norm(q,axis=2,keepdims=True); G=Ro.from_quat(q.reshape(-1,4)).as_matrix().reshape(G.shape); h=gf(X[:,0],1.5,axis=0)
    Y=[h]; 
    for j in range(1,22): Y.append(Y[PA[j]]+G[:,PA[j]]@OF[j])
    X=np.stack(Y,1); fl=np.percentile(X[:,[7,8],1],3)-.08; X[...,1]-=fl; D.append([q,X])
A,B=D[0][1],D[1][1]; d=gf(B[:,0]-A[:,0],28,axis=0); th=np.unwrap(np.arctan2(d[:,2],d[:,0])); th=gf(th,18); c=gf((A[:,0]+B[:,0])/2,26,axis=0); c[:,1]=0
# 腳：錄到的腳掌方向不準，改成「腳踝位置照真人，朝向限制在拳架的合理範圍，前腳掌踩死」
def feet(w):
    q,X=D[w]; G=Ro.from_quat(q.reshape(-1,4)).as_matrix().reshape(len(q),22,3,3); f0=np.stack([np.cos(th),0*th,np.sin(th)],1)*(1 if w==0 else -1); r0=np.cross(f0,[0,1,0]); out=[]
    fr=X[:,[7,8]]@np.zeros(3) if 0 else np.einsum('nkj,nj->nk',X[:,[7,8]],f0); rear=gf((fr[:,0]>fr[:,1]).astype(float),12)   # 1＝右腳在後
    for j,(an,to) in enumerate(((7,10),(8,11))):
        f=G[:,an]@[0,0,1.]; ext=np.degrees(np.unwrap(np.arctan2((f*r0).sum(1),(f*f0).sum(1)))); sg=-1 if j==0 else 1; ext=ext*sg   # 往外為正
        ext=(ext+180)%360-180; rr=rear if j==1 else 1-rear; c=42*rr+(-2)*(1-rr); h=15*rr+14*(1-rr); e=c+h*np.tanh((gf(ext,4)-c)/45); e=gf(e,6)*sg
        yaw=np.radians(e); F=f0*np.cos(yaw)[:,None]+r0*np.sin(yaw)[:,None]
        hgt=X[:,an,1]-np.percentile(X[:,an,1],10); toe=X[:,to,1]-np.percentile(X[:,to,1],10); cl=gf(np.maximum(0,np.minimum(hgt,toe)-.022),1.5)
        pit=gf(np.degrees(np.arcsin(np.clip(np.maximum(0,hgt-cl)/.17,0,.8))),3); pit=np.clip(pit,0,45)*(.75+.25*rr)+rr*9
        ball=X[:,an]+F*.15; v=np.r_[0,np.linalg.norm(np.diff(gf(ball,2,axis=0)[:,[0,2]],axis=0),axis=1)]*60; pl=(v<.42)&(cl<.012); al=np.arange(len(ball)); d=np.zeros((len(al),2)); K=[];k=0
        while k<len(al):
            if pl[k]:
                z=k
                while z<len(al) and pl[z]: z+=1
                if z-k>=6: m=np.median(ball[k:z],axis=0); K+=[(t,*(m-ball[t])[[0,2]]) for t in range(k,z)]
                k=z
            else: k+=1
        K=np.array(K)
        for c_ in(0,1): d[:,c_]=np.interp(al,K[:,0],K[:,1+c_])
        ball[:,[0,2]]+=gf(d,2,axis=0); v2=np.r_[0,np.linalg.norm(np.diff(ball[:,[0,2]],axis=0),axis=1)]*60; cl=np.maximum(cl,gf(.032*np.clip((v2-.3)/.7,0,1),2)); s_=slice(a,b+1); vv=np.linalg.norm(np.diff(ball[s_][:,[0,2]],axis=0),axis=1)*60; on=cl[s_][1:]<.004
        print('紅藍'[w],'左右'[j],'在後比例',rr[s_].mean().round(2),'原本外開',np.percentile(ext[s_],[5,50,95]).round(),'→',np.percentile(e[s_]*sg,[5,50,95]).round(),'踮腳角',np.percentile(pit[s_],[5,50,95]).round(),'貼地時滑動 m/s 中位/95%',np.percentile(vv[on],[50,95]).round(2))
        out.append((ball,cl,F,pit))
    return out
FE=[feet(0),feet(1)]

# 拆成單招：每招鎖住出招那一刻的方向，以起始時兩腳中間為原點。W＝1（藍方那位，抱架比較標準）
W=1; q,X=D[W]; Yw=Ro.from_euler('y',(th+np.pi*W)[:,None]).as_matrix(); L=np.einsum('nij,nkj->nki',Yw,X-X[:,:1]*[1,0,1]); JJ=[0,3,9,12,15,16,17,18,19,20,21,4,5,7,8]; LV=gf(np.gradient(L,axis=0)*60,2,axis=0); O=D[1-W][1]
fi=lambda t:int(round(t*60)); ia,ib=fi(8.05),fi(9.70); idle=L[ia:ib][:,JJ]
def near(lo,hi):   # 範圍內最像待機的一格
    c=[np.linalg.norm(idle-L[k][JJ],axis=2).mean(1).min()+.02*np.linalg.norm(LV[k][JJ],axis=1).mean() for k in range(fi(lo),fi(hi)+1)]; return fi(lo)+int(np.argmin(c)),round(min(c),3)
# 下潛：頭壓低、沒有出拳
v=np.stack([np.r_[0,np.linalg.norm(np.diff(L[:,h]-L[:,9],axis=0),axis=1)]*60 for h in(20,21)],1).max(1); hy=L[:,15,1]; du=[]
for k in range(120,3600):
    if hy[k]<=hy[k-25:k+26].min() and hy[k]<1.16: du.append((round(v[k-22:k+26].max(),1),round(k/60,2),round(float(hy[k]),2),round(float(max(hy[k-30:k].max(),0)),2),round(float(hy[k:k+32].max()),2)))
print('下潛候選（手速、時刻、最低、前高、後高）',sorted(du)[:10])
mx=lambda k,w: ((D[W][1][k,[7,8]].mean(0)-0)@Yw[w].T)
def pick(n,ts,h,bd):
    best=[]
    for t in ts:
        t=t if isinstance(t,tuple) else (t,); a_,ca=near(t[0]-.52,t[0]-.27); b_,cb=near(t[-1]+.27,t[-1]+.60); d=mx(b_,fi(t[-1]))-mx(a_,fi(t[-1])); best.append((ca+cb+.35*abs(d[2])+.12*abs(d[0]),t,ca,cb,d.round(2)))
    best.sort(key=lambda x:x[0]); [print(n,x[1],'接頭%.3f 接尾%.3f'%x[2:4],'位移',x[4]) for x in best[:3]]; return (n,best[0][1],h,bd)
M=[pick('jab',(6.52,12.12,15.9,19.58,32.92,36.13,39.27,40.95,55.68),'L',0),pick('cross',(16.97,39.47,47.32,57.0,61.58,46.25),'R',0),pick('body',(28.55,30.57,24.6,59.7),'R',1),pick('one2',((56.78,57.0),(32.92-.0,33.9),(39.27,39.47),(24.2,24.6)),'LR',0),('three',(21.35,21.58,21.85),'LRL',0)]
if len(sys.argv)>1: DUCK=float(sys.argv[1])
else: DUCK=sorted(du)[0][1]
seg={'idle':(ia,ib,[],0)}
for n,t,h,bd in M:
    t=t if isinstance(t,tuple) else (t,); a_,ca=near(t[0]-.52,t[0]-.27); b_,cb=near(t[-1]+.27,t[-1]+.60); seg[n]=(a_,b_,[(fi(x),y) for x,y in zip(t,h)],bd); print(n,'起',round(a_/60,2),ca,'迄',round(b_/60,2),cb)
a_,ca=near(DUCK-.6,DUCK-.25); b_,cb=near(DUCK+.25,DUCK+.8); seg['duck']=(a_,b_,[],0); print('duck',DUCK,ca,cb)
seg['fwd']=(fi(45.03),fi(46.03),[],0); seg['back']=(fi(57.67),fi(58.27),[],0)
PAD=8; F0=[];Fq=[];Fp=[];out_seg={}; k0=0; FEw=feet(W)
for n,(a_,b_,hits,bd) in seg.items():
    r=np.arange(a_-PAD,b_+PAD+1); ref=hits[0][0] if hits else (a_+b_)//2; ang=th[ref]+np.pi*W; Y=Ro.from_euler('y',ang).as_matrix(); c0=(FEw[0][0][a_]+FEw[1][0][a_])/2*[1,0,1]
    G=np.einsum('ij,nbjk->nbik',Y,Ro.from_quat(q[r].reshape(-1,4)).as_matrix().reshape(-1,22,3,3)); Fq.append(Ro.from_matrix(G.reshape(-1,3,3)).as_quat().reshape(-1,22,4)); Fp.append((X[r,0]-c0)@Y.T); ft=[]
    for ball,cl,F,pit in FEw: bb=(ball[r]-c0)@Y.T; ff=F[r]@Y.T; ft.append(np.stack([bb[:,0],cl[r],bb[:,2],np.unwrap(np.arctan2(ff[:,0],ff[:,2])),np.radians(pit[r])],1))
    ft=np.stack(ft,1); F0.append(ft); mid=ft[...,[0,2]].mean(1); sp=np.linalg.norm(np.diff(ft[...,[0,2]],axis=0),axis=2).sum(1)*60; hd=[((O[h,15]-c0)@Y.T).round(3).tolist() for h,_ in hits]
    out_seg[n]=dict(a=k0+PAD,b=k0+PAD+b_-a_,hits=[dict(f=k0+PAD+h-a_,h=y,body=bd) for h,y in hits]); print(n,'長',round((b_-a_)/60,2),'位移',(mid[-1-PAD]-mid[PAD]).round(2),'出拳時對手頭',hd); k0+=len(r)
Q=np.concatenate(Fq); P=np.concatenate(Fp); FT=np.concatenate(F0)
def pack(Q,P,FT):
    Q=Q.copy()
    for f in range(1,len(Q)): z=(Q[f]*Q[f-1]).sum(1)<0; Q[f][z]*=-1
    return dict(q=Q.round(4).ravel().tolist(),p=P.round(4).ravel().tolist(),foot=FT.round(4).ravel().tolist())
# 受擊：別段對打裡真的被打到的人（都站正架）
SRC=open('moves.py').read(); HEAD=SRC[:SRC.index('# 拆成單招')]
for n,clip,w,t0_,t1_ in (('hL','1822',1,40.90,41.62),('hM','1566',1,6.64,7.36),('hH','1782',1,.86,1.90),('hB','1822',1,22.55,23.42)):
    m_=two(clip)[0][1]; E_={}; exec(HEAD.replace("i,t0,t1='1800',1.,62.",f"i,t0,t1='{clip}',.1,{len(m_)/60-.2}"),E_); q_,X_=E_['D'][w]; th_=E_['th']; Fe=E_['feet'](w); a_,b_=fi(t0_),fi(t1_); r_=np.arange(a_-PAD,b_+PAD+1); Y=Ro.from_euler('y',th_[a_]+np.pi*w).as_matrix(); c0=(Fe[0][0][a_]+Fe[1][0][a_])/2*[1,0,1]
    G=np.einsum('ij,nbjk->nbik',Y,Ro.from_quat(q_[r_].reshape(-1,4)).as_matrix().reshape(-1,22,3,3)); Fq.append(Ro.from_matrix(G.reshape(-1,3,3)).as_quat().reshape(-1,22,4)); Fp.append((X_[r_,0]-c0)@Y.T); ft=[]
    for ball,cl,F,pit in Fe: bb=(ball[r_]-c0)@Y.T; ff=F[r_]@Y.T; ft.append(np.stack([bb[:,0],cl[r_],bb[:,2],np.unwrap(np.arctan2(ff[:,0],ff[:,2])),np.radians(pit[r_])],1))
    ft=np.stack(ft,1); F0.append(ft); mid=ft[...,[0,2]].mean(1); out_seg[n]=dict(a=k0+PAD,b=k0+PAD+b_-a_,hits=[]); print('受擊',n,'長',round((b_-a_)/60,2),'位移',(mid[-1-PAD]-mid[PAD]).round(2)); k0+=len(r_)
Q=np.concatenate(Fq); P=np.concatenate(Fp); FT=np.concatenate(F0); R2=Ro.from_euler('y',np.pi); Q2=(R2*Ro.from_quat(Q.reshape(-1,4))).as_quat().reshape(Q.shape); FT2=FT.copy(); FT2[...,[0,2]]*=-1; FT2[...,3]+=np.pi
json.dump(dict(n=len(Q),bones=N,h0=.976,seg=out_seg,f=[pack(Q,P,FT),pack(Q2,P*[-1,1,-1],FT2)]),open('../../anim2/site/moves.json','w'),separators=(',',':')); print('格數',len(Q))
