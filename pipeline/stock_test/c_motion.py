exec(open('/tmp/claude-0/s/780789901600/scratchpad/stock/bvh.py').read())
import json
C='/home/user/una-dinosauria/cmu-mocap/data/'
def quat(R):
    q=np.empty((len(R),4)); 
    for i,m in enumerate(R):
        K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[1,0]+m[0,1],m[1,1]-m[0,0]-m[2,2],0,0],[m[2,0]+m[0,2],m[2,1]+m[1,2],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],np.trace(m)]])/3; w,v=np.linalg.eigh(K); a=v[:,-1]; q[i]=a if i==0 or a@q[i-1]>=0 else -a
    return q
B=['Hips','LowerBack','Spine','Spine1','Neck','Neck1','Head']+[s+k for s in('Left','Right') for k in('Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase')]
# 名稱、檔、起、迄、方向依據
L=[('idle','14_01',140,380,'face'),('jab','143_23',24,118,'LeftHand'),('cross','143_23',462,560,'RightHand'),('combo','143_23',24,745,'both'),('kick','135_04',292,440,'RightFoot'),('shadow','13_17',1200,2300,'face')]
out={'bones':B,'clips':{}}
for n,f,a,b,w in L:
    J,M=load(C+f'{int(f.split("_")[0]):03d}/{f}.bvh'); G,X=fk(J,M); idx=np.arange(a,b+1,4); h0=X['Hips'][0,1]-min(X['LeftToeBase'][0,1],X['RightToeBase'][0,1])
    fw=np.einsum('nij,j->ni',G['Hips'][idx]@G['Hips'][0].T,np.array([0,0,1.])); ya=np.unwrap(np.arctan2(fw[:,0],fw[:,2]))
    if w=='face': t=ya.mean()+np.radians(38); d=np.array([np.sin(t),0,np.cos(t)])
    elif w=='foot': d=(X['LeftFoot']-X['RightFoot'])[idx].mean(0)
    elif w=='both': d=sum((X[k]-X['Hips'])[idx][np.argmax(np.linalg.norm((X[k]-X['Hips'])[idx][:,[0,2]],axis=1))] for k in('LeftHand','RightHand'))
    else: v=(X[w]-X['Hips'])[idx]; d=v[np.argmax(np.linalg.norm(v[:,[0,2]],axis=1))]
    y=-np.arctan2(d[0],d[2]); c,s=np.cos(y),np.sin(y); Y=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    face=Y@G['Hips'][idx][0]@G['Hips'][0].T@np.array([0,0,1.])
    P=X['Hips'][idx]@Y.T/h0; r=np.ptp(P,axis=0); P[:,[0,2]]-=P[:,[0,2]].mean(0) if n in('shadow','idle') else P[0,[0,2]]
    if n=='kick': P[:,[0,2]]-=np.linspace(0,1,len(P))[:,None]*P[-1,[0,2]]
    q=np.stack([quat(np.einsum('ij,njk,lk->nil',Y,G[k][idx],G[k][0])) for k in B],1)
    print(n,len(idx),'骨盆移動',r.round(2),'轉身範圍',np.degrees(np.ptp(ya)).round(),'開場面向',np.degrees(np.arctan2(face[0],face[2])).round())
    out['clips'][n]=dict(q=[round(float(x),4) for x in q.ravel()],p=[round(float(x),4) for x in P.ravel()],n=len(idx))
# 來源 T 姿勢各骨方向
X0={k:v[0] for k,v in X.items()}
json.dump(out,open('site/motion.json','w'),separators=(',',':')); print({k:(X0[c]-X0[k]).round(2).tolist() for k,c in(('LeftArm','LeftForeArm'),('LeftForeArm','LeftHand'),('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('LeftFoot','LeftToeBase'),('LeftShoulder','LeftArm'))})
