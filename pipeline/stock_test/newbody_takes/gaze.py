"""出手的人眼睛離對手太多時，把頭轉回去看對手（頸部分攤 55%，不超過人體範圍）。python3 gaze.py 動作檔 dn.json 輸出 招:起-迄 ...；輸出 - 只列偏離角度"""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as G1
from rom import tw
from pose import PAR
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']; ix={b:i for i,b in enumerate(B)}
mk=lambda x,t,z:R.from_rotvec(np.stack([x,0*x,z],1),degrees=True)*R.from_euler('y',t[:,None],degrees=True)
for a in sys.argv[4:]:
    k,_,win=a.partition(':'); T=d['takes'][k]; n=T['n']; U=UP[T['who'][0]]; t=np.arange(n)/60
    Q=np.array(T['f'][0]['q']).reshape(n,-1,4); P=[np.array(T['f'][i]['p']).reshape(n,-1,3)[:,ix['Head']] for i in(0,1)]
    D=lambda b:R.from_quat(Q[:,ix[b]])*R.from_quat(U[b]).inv()
    H,C,Hd,Nk=D('Hips'),D('Spine2'),D('Head'),D('Neck'); to=P[1]-P[0]; to/=np.linalg.norm(to,axis=1)[:,None]; g=Hd.apply([0,0,1])
    el=lambda v:np.degrees(np.arcsin(v[:,1])); az=lambda v:np.degrees(np.arctan2(v[:,0],v[:,2])); wr=lambda x:(x+180)%360-180
    print(k,'仰角差/左右差',' '.join(f'{m/60:.2f}:{el(g)[m]-el(to)[m]:.0f}/{wr(az(g)-az(to))[m]:.0f}' for m in range(0,n,6)))
    if sys.argv[3]=='-': continue
    p,q=map(float,win.split('-')); w=np.clip(np.minimum((t-p)/.15+(p<=0),(q-t)/.15),0,1); w=w*w*(3-2*w)
    v=C.inv().apply(to); yaw=np.clip(np.degrees(np.arctan2(v[:,0],v[:,2])),-62,62)   # 胸口座標裡，看向對手要的方向
    tp=np.clip(-np.degrees(np.arcsin(v[:,1])),-35,30)
    a0,x0,z0=tw(C.inv()*Hd); yaw=G1(yaw,3); tp=G1(tp,3)
    h=mk(x0+w*(tp-x0),a0+w*wr(yaw-a0),z0+w*(z0*.4-z0)); N={'Head':C*h,'Neck':C*R.from_rotvec((h*(C.inv()*Hd).inv()).as_rotvec()*.55)*(C.inv()*Nk)}
    W=lambda b:(N[b]*R.from_quat(U[b])) if b in N else R.from_quat(Q[:,ix[b]])
    qq=np.array(A['takes'][k]['f'][0]['q'],float).reshape(n,len(B),4)
    for b in N: L=(W(PAR[b]).inv()*W(b)).as_quat(); L*=np.sign((L*qq[:,ix[b]]).sum(1))[:,None]; qq[:,ix[b]]=L*1e4
    A['takes'][k]['f'][0]['q']=np.round(qq).astype(int).reshape(-1).tolist()
if sys.argv[3]!='-': json.dump(A,open(sys.argv[3],'w'))
