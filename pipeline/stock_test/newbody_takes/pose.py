"""在定案動作的骨架上重新擺一個人：骨盆、胸、頭給角度，腳給落點，手臂相對胸口照原動作。膝蓋一律在大腿的彎曲平面上折。"""
import json, numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.interpolate import PchipInterpolator as PI
un=lambda v:v/np.linalg.norm(v)
def body(yaw,lean,roll=0): return R.from_euler('y',yaw,degrees=True)*R.from_euler('x',lean,degrees=True)*R.from_euler('z',roll,degrees=True)
def sl(a,b,w): return a*R.from_rotvec((a.inv()*b).as_rotvec()*w)
PAR={'LeftUpLeg':'Hips','LeftLeg':'LeftUpLeg','LeftFoot':'LeftLeg','LeftToeBase':'LeftFoot','RightUpLeg':'Hips','RightLeg':'RightUpLeg','RightFoot':'RightLeg','RightToeBase':'RightFoot','Spine':'Hips','Spine1':'Spine','Spine2':'Spine1','LeftShoulder':'Spine2','LeftArm':'LeftShoulder','LeftForeArm':'LeftArm','LeftHand':'LeftForeArm','Neck':'Spine2','Head':'Neck','RightShoulder':'Spine2','RightArm':'RightShoulder','RightForeArm':'RightArm','RightHand':'RightForeArm'}
class Man:
    def __init__(s,T,i,B,U):
        s.T,s.i,s.B,s.n=T,i,B,T['n']; f=T['f'][i]; s.ix={b:k for k,b in enumerate(B)}
        Q=np.array(f['q']).reshape(s.n,-1,4); s.P0=np.array(f['p']).reshape(s.n,-1,3); s.U={b:R.from_quat(U[b]) for b in B}
        s.Q0={b:R.from_quat(Q[:,s.ix[b]]) for b in B}; s.D0={b:s.Q0[b]*s.U[b].inv() for b in B}
        # 骨頭長度與方向（自己的座標）：取各格平均
        s.off={b:s.Q0[p].inv().apply(s.P0[:,s.ix[b]]-s.P0[:,s.ix[p]]).mean(0) for b,p in PAR.items()}
        s.Q={b:[s.Q0[b][n] for n in range(s.n)] for b in B}; s.P=s.P0.copy()
    def D(s,b,n): return s.Q[b][n]*s.U[b].inv()
    def setD(s,b,n,D): s.Q[b][n]=D*s.U[b]
    def fk(s,n):
        for b in s.B:
            if b in PAR: p=PAR[b]; s.P[n,s.ix[b]]=s.P[n,s.ix[p]]+s.Q[p][n].apply(s.off[b])
    def leg(s,n,sd,ank,pole): # 兩段反向運動；pole＝膝蓋朝的方向
        u,l,f=[sd+x for x in('UpLeg','Leg','Foot')]; a=s.P[n,s.ix['Hips']]+s.Q['Hips'][n].apply(s.off[u]); L1,L2=np.linalg.norm(s.off[l]),np.linalg.norm(s.off[f]); d=ank-a; m=np.linalg.norm(d); g=min(m,(L1+L2)*.996); d=d/m
        x=(L1*L1-L2*L2+g*g)/(2*g); h=np.sqrt(max(L1*L1-x*x,0)); p=un(pole-d*np.dot(pole,d)); k=a+d*x+p*h; e=a+d*g; hx=un(np.cross(p,d)); 
        for b,c,v in((u,l,k-a),(l,f,e-k)):
            d0=un(s.U[b].apply(s.off[c])); F=lambda dd,xx:(lambda y,xx:np.stack([xx,y,np.cross(xx,y)],1))(-un(dd),un(xx-un(dd)*np.dot(xx,un(dd))))
            s.setD(b,n,R.from_matrix(F(v,hx)@F(d0,np.array([1.,0,0])).T))
        return m-g
    def out(s):
        f=s.T['f'][s.i]; f['q']=[round(float(x),5) for n in range(s.n) for b in s.B for x in s.Q[b][n].as_quat()]; f['p']=[round(float(x),4) for x in s.P.reshape(-1)]
def curve(rows): # [(t, v...)]
    a=np.array(rows,float); g=PI(a[:,0],a[:,1:]); return lambda t:g(np.clip(t,a[0,0],a[-1,0]))
