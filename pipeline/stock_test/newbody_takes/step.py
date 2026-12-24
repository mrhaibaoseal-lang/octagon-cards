"""貼地拖著走的腳改成抬腳踏一步：移動那段時間把腳抬起一個小弧線，落點和節奏不變。另一隻腳沒踩穩的時候不抬，免得兩腳離地。
python3 step.py 動作檔.json dn.json 輸出.json 招...   （dn.json＝同一份動作用 dumpn.cjs 倒出來的）"""
import json,sys,os,numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as G1
from pose import Man,PAR,un
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
for k in sys.argv[4:]:
    T=d['takes'][k]; n=T['n']
    for i,f in enumerate(T['f']):
        m=Man(T,i,B,UP[T['who'][i]]); H={}
        toe={s:m.P0[:,m.ix[s+'ToeBase']] for s in('Left','Right')}; v={s:np.linalg.norm(np.gradient(G1(toe[s][:,[0,2]],1.5,axis=0),axis=0),axis=1) for s in toe}
        for s,o in(('Left','Right'),('Right','Left')):
            mv=(v[s]>.0025)&(toe[s][:,1]<.05)&(v[o]<.009)&(toe[o][:,1]<.034); h=np.zeros(n); j=0
            while j<n:
                if not mv[j]: j+=1; continue
                e=j
                while e<n and mv[e]: e+=1
                a,b=j,min(e,n-1); j=e; D=np.linalg.norm(toe[s][b,[0,2]]-toe[s][a,[0,2]])
                if D<.12 or b-a<6: continue
                # 照移動的進度抬：起步時快速離地，快到時放下
                c=np.cumsum(v[s][a:b+1]); c=(c-c[0])/(c[-1]-c[0]); top=min(.07,.03+D*.12); up=top*np.sin(np.pi*c)**.8
                h[a:b+1]=np.maximum(h[a:b+1],np.maximum(up-(toe[s][a:b+1,1]-.017).clip(0),0)); print(k,i,s,f"{a/60:.2f}-{b/60:.2f} 移動{D*100:.0f}公分，抬{top*100:.0f}公分")
            h=G1(h,1.5,mode='nearest'); H[s]=h
            for j in np.where(h>.0005)[0]:
                P=m.P0[j]; q=lambda b:P[m.ix[s+b]]; kp=q('Leg')-(q('UpLeg')+q('Foot'))/2; ft,to=m.Q0[s+'Foot'][j],m.Q0[s+'ToeBase'][j]; m.leg(j,s,q('Foot')+[0,h[j],0],un(kp)); m.Q[s+'Foot'][j]=ft; m.Q[s+'ToeBase'][j]=to; m.fk(j)
        F=A['takes'][k]['f'][i]; q=np.array(F['q'],float).reshape(n,len(B),4)
        for s in H:
            g=np.where(H[s]>.0005)[0]
            if not len(g): continue
            for b in('UpLeg','Leg','Foot','ToeBase'):
                b=s+b; W=lambda x:R.from_quat([m.Q[x][j].as_quat() for j in g]); L=(W(PAR[b]).inv()*W(b)).as_quat(); c=B.index(b); L*=np.sign((L*q[g,c]).sum(1))[:,None]; q[g,c]=L*1e4
        F['q']=np.round(q).astype(int).reshape(-1).tolist()
json.dump(A,open(sys.argv[3],'w'))
