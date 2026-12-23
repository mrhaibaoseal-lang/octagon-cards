"""兩人同步對打 → 鏡頭座標的骨頭旋轉。python export.py 編號 起 迄"""
from sm import *; import sys,json
from scipy.ndimage import gaussian_filter1d as gf
i,t0,t1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); pad=60; a,b=int(t0*60),int(t1*60)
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
s=slice(a,b+1); print('轉速 度/秒 最大',np.degrees(np.abs(np.diff(th[s])).max()*60).round())
Yr=Ro.from_euler('y',th[:,None]).as_matrix() # 把連線轉到 +x
assert np.allclose((Yr[a]@d[a])[2],0,atol=.1)
out=dict(n=b-a+1,bones=N,h0=.976,th=(th[s]).round(4).tolist(),c=c[s][:,[0,2]].round(4).ravel().tolist(),f=[])
for w,(q,X) in enumerate(D):
    G=np.einsum('nij,nbjk->nbik',Yr[s],Ro.from_quat(q[s].reshape(-1,4)).as_matrix().reshape(-1,22,3,3)); Q=Ro.from_matrix(G.reshape(-1,3,3)).as_quat().reshape(-1,22,4)
    for f in range(1,len(Q)): z=(Q[f]*Q[f-1]).sum(1)<0; Q[f][z]*=-1
    P=np.einsum('nij,nj->ni',Yr[s],X[s,0]-c[s]); FT=[]
    for ball,cl,F,pit in FE[w]: bb=np.einsum('nij,nj->ni',Yr[s],ball[s]-c[s]); ff=np.einsum('nij,nj->ni',Yr[s],F[s]); FT.append(np.stack([bb[:,0],cl[s],bb[:,2],np.arctan2(ff[:,0],ff[:,2]),np.radians(pit[s])],1))
    for z in FT: z[:,3]=np.unwrap(z[:,3])
    FT=np.stack(FT,1)
    out['f'].append(dict(q=Q.round(4).ravel().tolist(),p=P.round(4).ravel().tolist(),foot=FT.round(4).ravel().tolist()))
json.dump(out,open('../../anim2/site/duel.json','w'),separators=(',',':')); import os; print(os.path.getsize('../../anim2/site/duel.json')//1000,'KB',out['n'])
