"""兩件小事：① 高踢出腳的人頭別埋進肩膀、背別拱成一團；② 重擺過的手臂做時間平滑，不抽動。
python3 soft.py 動作檔.json dn.json 輸出.json"""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as G1
from rom import tw
from romfix import soft
from pose import PAR
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']; ix={b:i for i,b in enumerate(B)}
mk=lambda x,t,z:R.from_rotvec(np.stack([x,0*x,z],1),degrees=True)*R.from_euler('y',t[:,None],degrees=True)
for k in('high_m','high_t'):
    T=d['takes'][k]; n=T['n']; U=UP[T['who'][0]]; Q=np.array(T['f'][0]['q']).reshape(n,-1,4); D={b:R.from_quat(Q[:,ix[b]])*R.from_quat(U[b]).inv() for b in B}; t=np.arange(n)/60
    w=np.clip(np.minimum((t-.2)/.2,(1.35-t)/.25),0,1); w=w*w*(3-2*w); H,C=D['Hips'],D['Spine2']
    a,x,z=tw(H.inv()*C); C1=H*mk(x+w*(np.where(x>0,soft(x,27,.6),x)-x),a,z+w*(soft(z,16,.6)-z)); dl=(H.inv()*C1*C.inv()*H).as_rotvec()
    N={b:H*R.from_rotvec(dl*f)*H.inv()*D[b] for b,f in(('Spine',.33),('Spine1',.67),('Spine2',1))}
    a,x,z=tw(C.inv()*D['Head']); h=mk(x+w*(np.where(x>0,soft(x,24,.5),x)-x),a,z+w*(soft(z,18,.5)-z)); N['Head']=C1*h; nk=C.inv()*D['Neck']; N['Neck']=C1*R.from_rotvec((h*(C.inv()*D['Head']).inv()).as_rotvec()*.55)*nk
    W=lambda b:(N[b]*R.from_quat(U[b])) if b in N else R.from_quat(Q[:,ix[b]])
    q=np.array(A['takes'][k]['f'][0]['q'],float).reshape(n,len(B),4)
    for b in N:
        L=(W(PAR[b]).inv()*W(b)).as_quat(); L*=np.sign((L*q[:,ix[b]]).sum(1))[:,None]; q[:,ix[b]]=L*1e4
    A['takes'][k]['f'][0]['q']=np.round(q).astype(int).reshape(-1).tolist()
for k,who,s in(('back',(0,1),2.6),('upper',(1,),2.),('teep',(0,1),1.6)):
    for e in'mt':
        for i in who:
            f=A['takes'][k+'_'+e]['f'][i]; q=np.array(f['q'],float).reshape(-1,len(B),4)
            for sd in('Left','Right'):
                for b in('Arm','ForeArm','Hand'):
                    v=q[:,ix[sd+b]].copy(); g=np.sign((v[1:]*v[:-1]).sum(1)); v[1:]*=np.cumprod(np.where(g==0,1,g))[:,None]; v=G1(v,s,axis=0,mode='nearest'); q[:,ix[sd+b]]=v/np.linalg.norm(v,axis=1)[:,None]*1e4
            f['q']=np.round(q).astype(int).reshape(-1).tolist()
json.dump(A,open(sys.argv[3],'w'))
