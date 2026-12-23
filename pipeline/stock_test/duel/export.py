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
    foot=[]
    for an,to in((7,10),(8,11)):
        T=X[:,to]; v=np.r_[0,np.linalg.norm(np.diff(gf(T,1.5,axis=0)[:,[0,2]],axis=0),axis=1)]*60; pl=(v<.38)&(T[:,1]<np.percentile(T[:,1],8)+.045); d=np.zeros((len(T),3)); K=[];k=0;cnt=0
        while k<len(T):
            if pl[k]:
                e=k
                while e<len(T) and pl[e]: e+=1
                if e-k>=5: m=np.median(T[k:e],axis=0); K+= [(f,*(m-T[f])[[0,2]]) for f in range(k,e)]; cnt+=e-k
                k=e
            else: k+=1
        K=np.array(K); al=np.arange(len(T)); d[:,0]=np.interp(al,K[:,0],K[:,1]); d[:,2]=np.interp(al,K[:,0],K[:,2]); d=gf(d,1.5,axis=0); cl=np.minimum(X[:,an,1]-np.percentile(X[:,an,1],10),T[:,1]-np.percentile(T[:,1],10)); cl=gf(np.maximum(0,cl-.022),1.2); W=X[:,an]+d; W[:,1]=cl; foot.append(W); print(i,'踩地比例',round(cnt/len(T),2),'修正最大cm',round(float(np.abs(d[a:b]).max()*100),1))
    D[-1].append(np.stack(foot,1))
A,B=D[0][1],D[1][1]; d=gf(B[:,0]-A[:,0],28,axis=0); th=np.unwrap(np.arctan2(d[:,2],d[:,0])); th=gf(th,18); c=gf((A[:,0]+B[:,0])/2,26,axis=0); c[:,1]=0
s=slice(a,b+1); print('轉速 度/秒 最大',np.degrees(np.abs(np.diff(th[s])).max()*60).round())
Yr=Ro.from_euler('y',th[:,None]).as_matrix() # 把連線轉到 +x
assert np.allclose((Yr[a]@d[a])[2],0,atol=.1)
out=dict(n=b-a+1,bones=N,h0=.976,th=(th[s]).round(4).tolist(),c=c[s][:,[0,2]].round(4).ravel().tolist(),f=[])
for q,X,F in D:
    G=np.einsum('nij,nbjk->nbik',Yr[s],Ro.from_quat(q[s].reshape(-1,4)).as_matrix().reshape(-1,22,3,3)); Q=Ro.from_matrix(G.reshape(-1,3,3)).as_quat().reshape(-1,22,4)
    for f in range(1,len(Q)): z=(Q[f]*Q[f-1]).sum(1)<0; Q[f][z]*=-1
    P=np.einsum('nij,nj->ni',Yr[s],X[s,0]-c[s]); FT=np.einsum('nij,nkj->nki',Yr[s],F[s]-c[s][:,None])
    out['f'].append(dict(q=Q.round(4).ravel().tolist(),p=P.round(4).ravel().tolist(),foot=FT.round(4).ravel().tolist()))
json.dump(out,open('../../anim2/site/duel.json','w'),separators=(',',':')); import os; print(os.path.getsize('../../anim2/site/duel.json')//1000,'KB',out['n'])
