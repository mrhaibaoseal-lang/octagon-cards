"""低踢：挨踢的人前手留在護身位置，不垂下去疊到踢來的小腿；高踢：對手換腳改成一腳一腳踏（原本兩腳同時貼地滑 25 公分）。
python3 last.py 動作檔 dn.json 輸出（dn 要有 low_* high_*）"""
import json,sys,os
from pose import *
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']; S=lambda u:(lambda c:c*c*(3-2*c))(np.clip(u,0,1))
for k,s in(('low_m','Right'),('low_t','Left')):
    F=A['takes'][k]['f'][1]; q=np.array(F['q'],float).reshape(-1,len(B),4); T=np.arange(len(q))/60; w=.8*S((T-.83)/.1)*(1-S((T-1.12)/.35))
    for b in('Shoulder','Arm','ForeArm','Hand'):
        c=B.index(s+b); r=R.from_quat(q[:,c]); t=r[49]; n=(r*R.from_rotvec((r.inv()*t).as_rotvec()*w[:,None])).as_quat(); g=w>0; q[g,c]=(n*np.sign((n*q[:,c]).sum(1))[:,None]*1e4)[g]
    F['q']=np.round(q).astype(int).reshape(-1).tolist()
a,e=87,112
for k,one,two in(('high_m','Right','Left'),('high_t','Left','Right')):
    T=d['takes'][k]; n=T['n']; m=Man(T,1,B,UP[T['who'][1]]); F=A['takes'][k]['f'][1]; q=np.array(F['q'],float).reshape(n,len(B),4); P=m.P0
    for j in range(a+1,e):
        for s,lo,hi in((one,a,100),(two,98,e)):
            u=float(S((j-lo)/(hi-lo))); fi,ti,ui=(m.ix[s+x] for x in('Foot','ToeBase','UpLeg')); lift=.055*np.sin(np.pi*np.clip((j-lo)/(hi-lo),0,1))
            ank=P[a,fi]*(1-u)+P[e,fi]*u+[0,lift,0]; kp=P[j,m.ix[s+'Leg']]-(P[j,ui]+P[j,fi])/2; m.leg(j,s,ank,un(kp))
            for b in('Foot','ToeBase'): m.Q[s+b][j]=sl(m.Q0[s+b][a],m.Q0[s+b][e],u)
        m.fk(j)
        for s in(one,two):
            for b in(s+'UpLeg',s+'Leg',s+'Foot',s+'ToeBase'):
                c=B.index(b); L=(m.Q[PAR[b]][j].inv()*m.Q[b][j]).as_quat(); q[j,c]=L*np.sign(L@q[j,c])*1e4
    F['q']=np.round(q).astype(int).reshape(-1).tolist()
json.dump(A,open(sys.argv[3],'w'))
