"""貼地拖行超過 6 公分的腳抬成一小步（另一隻腳騰空、正在踢的時候不抬，免得整個人浮起來）。python3 lift.py 動作檔 dn.json 輸出 招..."""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as G1
from pose import Man,PAR,un
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
for k in sys.argv[4:]:
    T=d['takes'][k]; n=T['n']
    for i in(0,1):
        m=Man(T,i,B,UP[T['who'][i]]); H={s:np.zeros(n) for s in('Left','Right')}; t={s:m.P0[:,m.ix[s+'ToeBase']] for s in H}; fl=T.get('fall') or 9
        for s,o in(('Left','Right'),('Right','Left')):
            v=np.r_[np.linalg.norm(np.diff(t[s][:,[0,2]],axis=0),axis=1),0]; on=(t[s][:,1]<.036)&(v>.0035); j=0
            while j<n:
                if not on[j]: j+=1; continue
                e=j
                while e<n and on[e]: e+=1
                D=v[j:e].sum(); a,b=j,e; j=e
                if D<.06 or (i==1 and a/60>fl-.1): continue
                if (t[o][a:b,1]>.07).mean()>.4: print(k,i,s,f'{a/60:.2f}-{b/60:.2f} {D*100:.0f}公分 單腳撐著，不抬'); continue
                a=max(0,a-2); b=min(n-1,b+2); c=np.linspace(0,1,b-a+1); H[s][a:b+1]=np.maximum(H[s][a:b+1],min(.055,.02+D*.15)*np.sin(np.pi*c)-.6*(t[s][a:b+1,1]-.02).clip(0))
            H[s]=G1(H[s].clip(0),1.3,mode='nearest')
        F=A['takes'][k]['f'][i]; q=np.array(F['q'],float).reshape(n,len(B),4)
        for s in H:
            g=np.where(H[s]>.0005)[0]
            if not len(g): continue
            for j in g:
                P=m.P0[j]; w=lambda b:P[m.ix[s+b]]; kp=w('Leg')-(w('UpLeg')+w('Foot'))/2; ft,to=m.Q0[s+'Foot'][j],m.Q0[s+'ToeBase'][j]; m.leg(j,s,w('Foot')+[0,H[s][j],0],un(kp)); m.Q[s+'Foot'][j]=ft; m.Q[s+'ToeBase'][j]=to; m.fk(j)
            for b in('UpLeg','Leg','Foot'):
                b=s+b; W=lambda x:R.from_quat([m.Q[x][j].as_quat() for j in g]); L=(W(PAR[b]).inv()*W(b)).as_quat(); c=B.index(b); L*=np.sign((L*q[g,c]).sum(1))[:,None]; q[g,c]=L*1e4
        F['q']=np.round(q).astype(int).reshape(-1).tolist()
json.dump(A,open(sys.argv[3],'w'))
