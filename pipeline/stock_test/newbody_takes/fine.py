"""成品上的細修：轉身後踢兩個人的手、高踢蓄力時的上身、頭和手。座標以 Topuria 出手（_t）寫，_m 自動左右對調。
python3 fine.py 動作檔.json dn.json 輸出.json"""
import json,sys,os
from hands import *
from scipy.ndimage import gaussian_filter1d as G1
from rom import tw
gL,gR=(.5,-1,0),(-.6,-1,.25); rL,rR=(.6,-1,.25),(-.5,-1,0)
BACK0={'Left':[(0,'h',(9,-5,35),gL,0),(.09,'h',(6,-5,28),gL,0),(.21,'c',(-3,12,28),(.8,-.8,0),20),(.33,'c',(8,13,25),(.8,-.8,-.1),0),(.48,'c',(18,-8,36),(.9,-.5,-.5),0),(.62,'c',(18,-7,36),(.9,-.5,-.5),0),(.84,'c',(10,8,33),(.7,-.9,-.1),0),(1.04,'h',(7,-5,26),gL,0),(1.22,'h',(9,-5,35),gL,0)],
 'Right':[(0,'h',(-13,-9,20),gR,0),(.12,'h',(-13,-9,20),gR,0),(.24,'c',(-14,9,25),(-.4,-1,-.3),0),(.46,'c',(-15,-1,27),(-.6,-.6,-1),0),(.62,'c',(-15,-1,27),(-.6,-.6,-1),0),(.86,'c',(-13,7,26),(-.4,-1,-.4),0),(1.04,'h',(-13,-9,20),gR,0),(1.2,'h',(-13,-9,20),gR,0)]}
BACK1={'Left':[(0,'c',(4,17,28),rL,0),(.28,'c',(4,17,28),rL,0),(.44,'c',(6,15,27),rL,0),(.51,'c',(7,14,27),rL,0),(.60,'c',(11,14,28),(.5,-1,0),0),(.76,'h',(7,-9,16),gL,0),(1.0,'h',(7,-8,18),gL,0),(1.24,'h',(9,-6,38),gL,0)],
 'Right':[(0,'h',(-7,-9,38),rR,0),(.26,'h',(-7,-9,38),rR,0),(.42,'c',(-21,20,32),(-.9,-.6,-.1),0),(.50,'c',(-28,20,28),(-1,-.5,-.2),0),(.60,'c',(-36,10,24),(-1,-.5,-.3),0),(.70,'c',(-28,0,28),(-1,-.4,0),0),(.84,'c',(-7,0,29),(-1,-.5,.1),20),(1.0,'c',(-7,0,29),(-1,-.5,.1),20),(1.24,'h',(-13,-9,20),gR,0)]}
HIGH={'Left':[(0,'h',(10,-7,26),gL,0),(2,'h',(10,-7,26),gL,0)],'Right':[(0,'h',(-12,-9,20),gR,0),(2,'h',(-12,-9,20),gR,0)]}
mir=lambda K:{o:[(t,f,(-p[0],p[1],p[2]),(-q[0],q[1],q[2]),w) for t,f,p,q,w in K[s]] for s,o in(('Left','Right'),('Right','Left'))}
mk=lambda x,t,z:R.from_rotvec([x,0,z],degrees=True)*R.from_euler('y',t,degrees=True)
sm=lambda w:(lambda u:u*u*(3-2*u))(np.clip(w,0,1))
ARMS=[s+b for s in('Left','Right') for b in('Arm','ForeArm','Hand')]
if __name__=='__main__':
    A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
    def save(k,i,m,bones):
        q=np.array(A['takes'][k]['f'][i]['q'],float).reshape(m.n,len(B),4)
        for b in bones:
            c=B.index(b); L=np.array([(m.Q[PAR[b]][n].inv()*m.Q[b][n]).as_quat() for n in range(m.n)]); L*=np.sign((L*q[:,c]).sum(1))[:,None]; q[:,c]=L*1e4
        A['takes'][k]['f'][i]['q']=np.round(q).astype(int).reshape(-1).tolist()
    for e in'tm':
        X=(lambda K:K) if e=='t' else mir
        k='back_'+e
        if k in d['takes']:
            T=d['takes'][k]
            for i,K in((0,BACK0),(1,BACK1)):
                m=Man(T,i,B,UP[T['who'][i]]); print(k,i,'手伸不到',round(pose_arms(m,X(K),'keep',2.2),1)); save(k,i,m,ARMS)
        k='high_'+e
        if k in d['takes']:
            T=d['takes'][k]; m=Man(T,0,B,UP[T['who'][0]]); hd=m.ix['Head']; to=np.array(T['f'][1]['p']).reshape(m.n,-1,3)[:,hd]-m.P0[:,hd]; to/=np.linalg.norm(to,axis=1)[:,None]
            rel=[];w1=[]
            for n in range(m.n): # 上身：蓄力時少拱、不歪
                t=n/60; w=float(sm((t-.12)/.16)*sm((.70-t)/.14)); w1.append(w); H=m.D0['Hips'][n]; C=m.D0['Spine2'][n]; a,x,z=[float(v[0]) for v in tw(R.from_quat([(H.inv()*C).as_quat()]))]
                # 骨盆本身也前傾，所以胸口以「直立」為準拉回一部分
                C1=H*mk(x*(1-w)+w*min(x,6),a,z*(1-w)); up=C1.apply([0,1,0]); ax=np.cross(up,[0,1,0]); C1=R.from_rotvec(ax*.45*w)*C1; dl=(H.inv()*C1*C.inv()*H).as_rotvec(); hr=C.inv()*m.D0['Head'][n]; nr=C.inv()*m.D0['Neck'][n]; sh={s:C.inv()*m.D0[s+'Shoulder'][n] for s in('Left','Right')}
                ar={b:C.inv()*m.D0[b][n] for b in ARMS}
                for b,f in(('Spine',.33),('Spine1',.67),('Spine2',1)): m.setD(b,n,H*R.from_rotvec(dl*f)*H.inv()*m.D0[b][n])
                for s in sh: m.setD(s+'Shoulder',n,C1*sh[s])
                for b in ar: m.setD(b,n,C1*ar[b])
                m.setD('Neck',n,C1*nr); m.setD('Head',n,C1*hr); m.fk(n)
                v=C1.inv().apply(to[n]); rel.append((np.degrees(np.arctan2(v[0],v[2])),np.degrees(np.arcsin(v[1]))))
            rel=np.array(rel); t=np.arange(m.n)/60; yaw=rel[:,0].copy(); s=1 if e=='t' else -1
            # 背對對手前看左肩、之後看右肩（旋身踢本來就要甩頭），中間用較長的時間平滑
            y=np.clip(yaw*s,-60,64); i0=int(np.argmax((np.diff(y)<-20)*(t[1:]>.25))) ; print(k,'換邊看',round(i0/60,2),'甩頭前後',y[max(0,i0-6):i0+8].round())
            y=G1(y,5.5)*s; pt=G1(np.clip(-rel[:,1],-28,22),4)
            wh=sm((t-.05)/.14)*sm((1.2-t)/.2)
            for n in range(m.n):
                C=m.D('Spine2',n); a,x,z=[float(v[0]) for v in tw(R.from_quat([(C.inv()*m.D('Head',n)).as_quat()]))]; w=wh[n]
                h0=C.inv()*m.D('Head',n); h=sl(h0,mk(pt[n],y[n],z*.2),w); dlt=(h*h0.inv()).as_rotvec(); nk=C.inv()*m.D('Neck',n); m.setD('Neck',n,C*R.from_rotvec(dlt*.55)*nk); m.setD('Head',n,C*h); m.fk(n)
            # 手：蓄力時兩手護臉，出腿後才照原動作張開平衡
            q0={b:list(m.Q[b]) for b in ARMS}; pose_arms(m,X(HIGH),'keep',1.5)
            for n in range(m.n):
                w=float(sm((n/60-.04)/.16)*sm((.76-n/60)/.26))
                for b in ARMS: m.Q[b][n]=sl(q0[b][n],m.Q[b][n],w)
            save(k,0,m,['Spine','Spine1','Spine2','Neck','Head','LeftShoulder','RightShoulder']+ARMS)
    json.dump(A,open(sys.argv[3],'w'))
