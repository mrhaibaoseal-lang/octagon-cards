"""挨踢的人的反應：高踢＝頭和上身順著踢的方向被帶過去；低踢＝前腿膝蓋被踢開、重心往那邊晃一下再站回來。腳掌不動。
python3 react.py 動作檔 dn.json 輸出"""
import json,sys,os
from pose import *
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
S=lambda u:(lambda c:c*c*(3-2*c))(np.clip(u,0,1))
CF={'high':dict(T=.733,lean=24,head=30,yaw=22,shift=.05,drop=.02,knee=0,hold=.12,out=.55),'low':dict(T=.85,lean=-9,head=6,yaw=0,shift=.05,drop=.045,knee=.085,hold=.08,out=.5)}
for k in d['takes']:
    c=CF[k[:-2]]; T=d['takes'][k]; n=T['n']; m=Man(T,1,B,UP[T['who'][1]]); kick='Left' if k.endswith('_m') else 'Right'
    f0=np.array(T['f'][0]['p']).reshape(n,-1,3)[:,B.index(kick+'Foot')]; N=round(c['T']*60); v=f0[N]-f0[N-3]; v=np.array([.25*np.sign(v[0]),0,np.sign(v[2])]); v/=np.linalg.norm(v)
    ax=np.cross([0,1,0],v); lead=min(('Left','Right'),key=lambda s:abs(m.P0[N,m.ix[s+'Leg'],0]-f0[N,0]) if k[:3]=='low' else 0); fw=m.P0[N,m.ix['Hips']]-np.array(T['f'][0]['p']).reshape(n,-1,3)[N,0]
    sgn=np.sign(np.cross(-fw,v)[1]); ps=np.array(A['takes'][k]['f'][1]['p'],float).reshape(-1,3); sc=m.P0[N,m.ix['Hips'],0]/ps[N,0]; print(k,'方向',v.round(2),'前腿',lead)
    for j in range(N+1,n):
        u=j/60-c['T']; e=float((1-np.exp(-u/.04))*(1-S((u-c['hold'])/c['out'])))
        if e<.002: continue
        old={b:m.D0[b][j] for b in B}; ank={s:m.P0[j,m.ix[s+'Foot']].copy() for s in('Left','Right')}; kp={s:m.P0[j,m.ix[s+'Leg']]-(m.P0[j,m.ix[s+'UpLeg']]+ank[s])/2 for s in ank}
        dp=v*c['shift']*e-np.array([0,c['drop']*e,0]); m.P[j]=m.P0[j]+dp; ps[j]+=dp/sc
        X=lambda f:R.from_rotvec(ax*f*c['lean']*e,degrees=True); hx=R.from_rotvec(ax*c['head']*e+np.array([0,sgn*c['yaw']*e,0]),degrees=True)
        for b in B:
            if any(z in b for z in('Leg','Foot','Toe')) or b=='Hips': continue
            r=X(.33) if b=='Spine' else X(.67) if b=='Spine1' else X(1); 
            if b=='Neck': r=R.from_rotvec(hx.as_rotvec()*.5)*r
            if b=='Head': r=hx*r
            m.setD(b,j,r*old[b])
        m.fk(j)
        for s in ank:
            po=kp[s]+(v*c['knee']*e*2.2 if s==lead else 0); m.leg(j,s,ank[s],un(po)); m.setD(s+'Foot',j,old[s+'Foot']); m.setD(s+'ToeBase',j,old[s+'ToeBase']); m.fk(j)
    F=A['takes'][k]['f'][1]; q=np.array(F['q'],float).reshape(n,len(B),4)
    for b in B:
        if b not in PAR: continue
        cI=B.index(b); L=np.array([(m.Q[PAR[b]][j].inv()*m.Q[b][j]).as_quat() for j in range(n)]); L*=np.sign((L*q[:,cI]).sum(1))[:,None]; q[N+1:,cI]=(L*1e4)[N+1:]
    F['q']=np.round(q).astype(int).reshape(-1).tolist(); F['p']=ps.round(4).reshape(-1).tolist()
json.dump(A,open(sys.argv[3],'w'))
