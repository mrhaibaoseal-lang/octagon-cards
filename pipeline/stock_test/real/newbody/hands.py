"""手套蓋住的手皮膚縮到手套底下，權重跟著手套走，開口邊才不會露出鋸齒狀的皮膚。n3.py 之後跑，改寫 lo_<人>.npz（可重複跑）。python3 hands.py"""
import numpy as np
from scipy.spatial import cKDTree
import fighter as fi
from glb import load
GAP,FADE,RIM=.0035,.012,.005   # 皮膚要在手套表面下多深、開口外多遠慢慢恢復、開口往裡留多寬的皮膚（公尺）
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
J,acc=load(f'/tmp/w/site/{fi.K}.glb'); lo=dict(np.load(fi.f('lo'))); G=np.load(fi.f('guard')); p=lo['p'].astype(float).copy()
WF=np.zeros((len(p),52)); [np.add.at(WF,(np.arange(len(p)),lo['j'][:,k].astype(int)),lo['w'][:,k]) for k in range(4)]
K_=np.zeros(len(p)); TB=[]; hid=np.zeros(len(p),bool)   # 完全藏在手套裡的點：整片都藏住的面直接拿掉，就不會穿出來
bc=np.array([[i,j,6-i-j] for i in range(7) for j in range(7-i)])/6
for m in J['meshes']:
    pr=m['primitives'][0]
    if not J['materials'][pr['material']]['name'].startswith('Glove'): continue
    a=pr['attributes']; P=acc(a['POSITION']); jj=acc(a['JOINTS_0']).astype(int); ww=acc(a['WEIGHTS_0']); I=acc(pr['indices']).reshape(-1,3).astype(int)
    W=np.zeros((len(P),52)); [np.add.at(W,(np.arange(len(P)),jj[:,k]),ww[:,k]) for k in range(4)]; W/=W.sum(1,keepdims=True)
    R=np.linalg.solve(np.einsum('vb,bij->vij',W,G['R']),(P-W@G['t'])[...,None])[...,0]   # 手套是護臉姿勢存的，換回綁定姿勢
    _,wd=np.unique(R.round(5),axis=0,return_inverse=True); wd=wd.ravel(); N=np.zeros((wd.max()+1,3)); f=np.cross(R[I[:,1]]-R[I[:,0]],R[I[:,2]]-R[I[:,0]]); [np.add.at(N,wd[I[:,k]],f) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; N=N[wd]
    e=np.sort(np.r_[wd[I[:,[0,1]]],wd[I[:,[1,2]]],wd[I[:,[2,0]]]],1); u,c=np.unique(e,axis=0,return_counts=True); fs=np.zeros(wd.max()+1,int); fs[wd]=np.arange(len(wd)); E=R[fs[u[c==1]]]; E=np.concatenate([E[:,0]*(1-t)+E[:,1]*t for t in np.linspace(0,1,6)])   # 手套的開口邊
    S=np.einsum('kb,tbc->tkc',bc,R[I]).reshape(-1,3); SN=np.einsum('kb,tbc->tkc',bc,N[I]).reshape(-1,3); SN/=np.linalg.norm(SN,axis=1,keepdims=True)+1e-12; SW=np.einsum('kb,tbj->tkj',bc,W[I]).reshape(-1,52)
    T_=cKDTree(S); h=np.flatnonzero((np.sign(p[:,0])==np.sign(R[:,0].mean()))&(T_.query(p,distance_upper_bound=.12)[0]<.12)&(lo['hand']|(np.abs(p[:,0])>.4)))   # 手和手套口附近的前臂
    for it in range(4):   # 推進去後最近點會變，重複幾次
        d,i=T_.query(p[h]); v=p[h]-S[i]; sd=(v*SN[i]).sum(1); lat=np.linalg.norm(v-sd[:,None]*SN[i],axis=1)   # 沿表面離手套多遠：在開口外才會大於 0
        ok=((lo['n'][h]*SN[i]).sum(1)>.2)&(np.abs(sd)<.010); k=ss(FADE,.001,lat)*ok; mv=np.maximum(sd+GAP,0)*k; p[h]-=SN[i]*mv[:,None]
        if it==0: print(m['name'],'戳出手套的點',((sd>0)&(k>.5)).sum(),'最多推 mm',(mv.max()*1000).round(1)); K0,W0=k,SW[i]
    # 點都在手套下，面的中間還是可能凸出來：在面上取樣，凸出多少就把三個角一起往下推
    _,wp=np.unique(lo['p'].round(5),axis=0,return_inverse=True); wp=wp.ravel(); inh=np.zeros(len(p),bool); inh[h]=True; TT=lo['T'][inh[lo['T']].all(1)].astype(int); TT=TT[T_.query(p[TT].mean(1))[0]<.015]
    for it in range(12):
        c=np.einsum('kb,tbc->tkc',bc,p[TT]); cn=np.einsum('kb,tbc->tkc',bc,lo['n'][TT]); d,i=T_.query(c.reshape(-1,3)); v=c.reshape(-1,3)-S[i]; sd=(v*SN[i]).sum(1); lat=np.linalg.norm(v-sd[:,None]*SN[i],axis=1)
        over=np.where((lat<.0012)&(np.abs(sd)<.010)&((cn.reshape(-1,3)*SN[i]).sum(1)>.2),np.maximum(sd+.0025,0),0).reshape(len(TT),-1); b_=over.argmax(1); o_=over.max(1); q=o_>1e-5
        if not q.any(): break
        D=np.zeros((wp.max()+1,3)); M=np.zeros(wp.max()+1); dv=-SN[i].reshape(len(TT),-1,3)[np.arange(len(TT)),b_]*o_[:,None]
        for k_ in range(3): g_=wp[TT[q,k_]]; np.add.at(D,g_,dv[q]*o_[q,None]); np.add.at(M,g_,o_[q])
        p+=(D/np.maximum(M,1e-9)[:,None])[wp]*.7
    print('  面凸出',q.sum(),'最深 mm',(o_.max()*1000).round(1))
    d,i=T_.query(p[h]); hid[h]=(K0>.9)&(((p[h]-S[i])*SN[i]).sum(1)<0)&(cKDTree(E).query(p[h])[0]>RIM)
    K_[h]=K0; q=(K_[TT]>.9).all(1); c=np.einsum('kb,tbc->tkc',bc,p[TT]); d,i=T_.query(c.reshape(-1,3)); v=c.reshape(-1,3)-S[i]; bad=(((v*SN[i]).sum(1)>-.0004)&((np.einsum('kb,tbc->tkc',bc,lo['n'][TT]).reshape(-1,3)*SN[i]).sum(1)>0)).reshape(len(TT),-1).any(1)&q; TB.append(TT[bad]); print('  推不下去、直接拿掉',bad.sum())
    WF[h]=WF[h]*(1-K0[:,None])+W0*K0[:,None]
    d,i=T_.query(p[h]); print('  剩',((((p[h]-S[i])*SN[i]).sum(1)>0)&(K0>.5)).sum())
j=np.argsort(-WF,1)[:,:4]; w=np.take_along_axis(WF,j,1); w/=w.sum(1,keepdims=True); ch=K_>0; lo['j'][ch]=j[ch]; lo['w'][ch]=w[ch]; lo['p']=p.astype('f4'); kp=~(hid[lo['T']].all(1)); bk={tuple(sorted(t)) for t in np.concatenate(TB).tolist()}; kp&=np.array([tuple(sorted(t)) not in bk for t in lo['T'].tolist()]); print('拿掉手套裡的面',(~kp).sum(),'/',len(kp)); lo['T']=lo['T'][kp]; lo['I']=lo['T'].reshape(-1).astype(lo['I'].dtype); np.savez(fi.f('lo'),**lo)
