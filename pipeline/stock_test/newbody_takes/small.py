"""小修：格擋的人墊步要抬腳（原本貼地滑 27 公分）、轉身後踢 0.2 秒脊椎頓一下。python3 small.py 動作檔 dn.json 輸出（dn 要有 block_m block_t back_m）"""
import json,sys,os
from scipy.ndimage import gaussian_filter1d as G1
from pose import *
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
for k in('block_m','block_t'):
    T=d['takes'][k]; n=T['n']; m=Man(T,1,B,UP[T['who'][1]]); s=max(('Left','Right'),key=lambda s:np.ptp(m.P0[40:58,m.ix[s+'Foot'],0]))
    F=A['takes'][k]['f'][1]; q=np.array(F['q'],float).reshape(n,len(B),4); g=range(39,58)
    for j in g:
        h=.05*np.sin(np.pi*(j-38)/20)**2; P=m.P0[j]; w=lambda b:P[m.ix[s+b]]; kp=w('Leg')-(w('UpLeg')+w('Foot'))/2; ft,to=m.Q0[s+'Foot'][j],m.Q0[s+'ToeBase'][j]
        m.leg(j,s,w('Foot')+[0,h,0],un(kp)); m.Q[s+'Foot'][j]=ft; m.Q[s+'ToeBase'][j]=to; m.fk(j)
        for b in(s+'UpLeg',s+'Leg',s+'Foot'):
            c=B.index(b); L=(m.Q[PAR[b]][j].inv()*m.Q[b][j]).as_quat(); q[j,c]=L*np.sign(L@q[j,c])*1e4
    F['q']=np.round(q).astype(int).reshape(-1).tolist(); print(k,s)
F=A['takes']['back_m']['f'][0]; q=np.array(F['q'],float).reshape(-1,len(B),4); w=np.zeros(len(q)); w[5:21]=np.sin(np.pi*np.arange(1,17)/17)**.5
for b in('Spine','Spine1','Spine2','Neck','Head'):
    c=B.index(b); q[:,c]+=(G1(q[:,c],2.5,axis=0)-q[:,c])*w[:,None]; q[:,c]*=1e4/np.linalg.norm(q[:,c],axis=1)[:,None]
F['q']=np.round(q).astype(int).reshape(-1).tolist()
json.dump(A,open(sys.argv[3],'w'))
