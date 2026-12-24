"""踩著的腳釘住：腳趾貼地又走得慢的時段停在同一點，兩個停點之間才移動（移動段交給 step.py 抬腳）。
python3 pin.py 動作檔.json dn.json 輸出.json 招...   輸出填 - 只列每段漂移"""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as G1
from pose import Man,PAR,un
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
for k in sys.argv[4:]:
    T=d['takes'][k]; n=T['n']
    for i in(0,1):
        m=Man(T,i,B,UP[T['who'][i]]); OF={}
        for s in('Left','Right'):
            toe=m.P0[:,m.ix[s+'ToeBase']]; v=np.linalg.norm(np.gradient(G1(toe[:,[0,2]],1.5,axis=0),axis=0),axis=1); on=(toe[:,1]<.036)&(v<.0075); seg=[]; j=0
            while j<n:
                if not on[j]: j+=1; continue
                e=j
                while e<n and on[e]: e+=1
                if e-j>=5: seg.append((j,e))
                j=e
            off=np.zeros((n,2)); wt=np.zeros(n)
            for a,b in seg:
                q=toe[a:b][:,[0,2]]; an=np.median(q,axis=0); dr=np.linalg.norm(q-an,axis=1).max(); 
                if dr>.015: print(k,'出手' if i==0 else '對手',s,f'{a/60:.2f}-{b/60:.2f} 漂 {dr*100:.1f}公分')
                off[a:b]=an-q; wt[a:b]=1
            # 停點之間：修正量平順接過去
            idx=np.where(wt>0)[0]
            if not len(idx): continue
            for c in(0,1): off[:,c]=np.interp(np.arange(n),idx,off[idx,c])
            OF[s]=G1(off,1.2,axis=0,mode='nearest')
        if sys.argv[3]=='-': continue
        F=A['takes'][k]['f'][i]; q=np.array(F['q'],float).reshape(n,len(B),4)
        for s,o in OF.items():
            for j in range(n):
                P=m.P0[j]; g=lambda b:P[m.ix[s+b]]; kp=g('Leg')-(g('UpLeg')+g('Foot'))/2; ft,to=m.Q0[s+'Foot'][j],m.Q0[s+'ToeBase'][j]; m.leg(j,s,g('Foot')+[o[j,0],0,o[j,1]],un(kp)); m.Q[s+'Foot'][j]=ft; m.Q[s+'ToeBase'][j]=to; m.fk(j)
            for b in('UpLeg','Leg','Foot'):
                b=s+b; W=lambda x:R.from_quat([z.as_quat() for z in m.Q[x]]); L=(W(PAR[b]).inv()*W(b)).as_quat(); c=B.index(b); L*=np.sign((L*q[:,c]).sum(1))[:,None]; q[:,c]=L*1e4
        F['q']=np.round(q).astype(int).reshape(-1).tolist()
if sys.argv[3]!='-': json.dump(A,open(sys.argv[3],'w'))
