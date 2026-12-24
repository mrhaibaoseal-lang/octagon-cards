"""膝蓋只能前後彎：IK 之後小腿往側面折或自轉太多時，改由大腿自轉對準小腿方向，剩下的小腿自轉六成交給腳踝；髖、膝、腳踝的位置不動。
python3 knee.py 動作檔 輸出 招:人:Left:起秒:迄秒 ..."""
import json,sys,numpy as np
from scipy.spatial.transform import Rotation as R
A=json.load(open(sys.argv[1])); B=[b.replace('mixamorig','') for b in A['bones']]
ang=lambda L:np.degrees(np.arccos(L.apply([1,0,0])[:,0].clip(-1,1)))
for a in sys.argv[3:]:
    k,i,s,t0,t1=a.split(':'); F=A['takes'][k]['f'][int(i)]; q=np.array(F['q'],float).reshape(-1,len(B),4); c=[B.index(s+x) for x in('UpLeg','Leg','Foot')]
    U,L,Ft=(R.from_quat(q[:,x]) for x in c); T=np.arange(len(q))/60; ez=lambda x:(lambda x:x*x*(3-2*x))(x.clip(0,1)); w=ez((T-float(t0))/.06)*ez((float(t1)-T)/.12)
    d=L.apply([0,1,0]); sg=np.sign(np.median(d[np.hypot(d[:,0],d[:,2])>.5][:,2])); bend=np.degrees(np.hypot(d[:,0],d[:,2])); r=np.arctan2(sg*d[:,0],sg*d[:,2]); r*=w*ez((bend-8)/15); Y=lambda v:R.from_rotvec(np.c_[0*v,v,0*v])
    U2=U*Y(r); L2=Y(r).inv()*L; x=L2.as_quat(); tw=2*np.arctan2(x[:,1],x[:,3]); tw=np.arctan2(np.sin(tw),np.cos(tw)); m=np.radians(10); e=np.sign(tw)*(abs(tw)-m).clip(0)*w; L2=L2*Y(e).inv(); F2=Y(e*.6)*Ft
    g=w>0; print(a,'膝',ang(L)[g].max().round(),'→',ang(L2)[g].max().round(),'大腿自轉',np.degrees(abs(r)).max().round(),'小腿',np.degrees(abs(e)).max().round())
    for j,N in zip(c,(U2,L2,F2)):
        n=N.as_quat(); q[g,j]=(n*np.sign((n*q[:,j]).sum(1))[:,None]*1e4)[g]
    F['q']=np.round(q).astype(int).reshape(-1).tolist()
json.dump(A,open(sys.argv[2],'w'))
