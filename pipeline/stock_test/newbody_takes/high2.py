"""高踢：出腳的人的支撐腳踩定（只以前腳掌為軸轉），腳尖、膝蓋跟著骨盆轉；胯抬高讓支撐腿接近打直；上身少倒一點。
踢出的腳在空中的路線不動，打中的位置和對手的反應就不變。python3 high2.py 動作檔 dn.json 輸出（dn 要有 high_m high_t）"""
import json,sys,os
from pose import *
A=json.load(open(sys.argv[1])); d=json.load(open(sys.argv[2])); UP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/upright.json')); B=d['bones']
S=lambda u:(lambda c:c*c*(3-2*c))(np.clip(u,0,1)); ST=lambda t,a,b:float(S((t-a)/(b-a)))
LEAN=dict(start=20,keep=.42)            # 傾斜超過 start 度的部分只留 keep
BEND=.972                               # 踢擊中支撐腿的長度比例（1＝完全打直）
STEP1,STEP2=(.20,.40),(1.40,1.68)       # 支撐腳踏出、收回架勢的時間
LAND=(1.30,1.45); LIFT=(.42,.55)        # 踢出的腳落地；出發前離地
# 支撐腳腳尖方向（度，往轉身方向是負）
YAW=curve([(.20,-27),(.30,-66),(.40,-92),(.47,-112),(.53,-136),(.60,-160),(.67,-177),(.733,-190),(.80,-202),(.87,-213),(.93,-223),(1.0,-234),(1.07,-245),(1.13,-255),(1.2,-265),(1.27,-274),(1.33,-282),(1.40,-290),(1.54,-306),(1.68,-321)])
for k,s,o,g in(('high_m','Right','Left',-1),('high_t','Left','Right',1)):
    T=d['takes'][k]; n=T['n']; m=Man(T,0,B,UP[T['who'][0]]); F=A['takes'][k]['f'][0]; q=np.array(F['q'],float).reshape(n,len(B),4); ps=np.array(F['p'],float).reshape(-1,3); I=m.ix
    sc=[np.polyfit(ps[:,a],m.P0[:,0,a],1)[0] for a in range(3)]
    toe=m.P0[:,I[s+'ToeBase']].copy(); fd=toe-m.P0[:,I[s+'Foot']]; ty=np.degrees(np.unwrap(np.arctan2(-fd[:,2]*g,fd[:,0])))
    Lm=np.linalg.norm(m.off[s+'Leg'])+np.linalg.norm(m.off[s+'Foot']); ball=toe[round(.70*60)].copy(); flat=int(np.argmin(toe[90:,1]+m.P0[90:,I[s+'Foot'],1]))+90; ball[1]=toe[flat,1]; end=toe[-1].copy(); end[1]=ball[1]; op=np.array(T['f'][1]['p']).reshape(n,len(B),3)[:,B.index('Head')]
    ot=m.P0[:,I[o+'ToeBase']].copy(); oa=m.P0[:,I[o+'Foot']].copy(); of=oa[-1].copy(); worst=0; P=m.P0.copy()
    for j in range(n):
        t=j/60; old={b:m.Q0[b][j]*m.U[b].inv() for b in B}
        # 上身：各節少倒，方向不變
        for b in('Hips','Spine','Spine1','Spine2','Neck','Head'):
            u=old[b].apply([0,1,0]); a=np.degrees(np.arccos(np.clip(u[1],-1,1))); w=ST(t,.45,.60)*(1-ST(t,1.05,1.35)); x=np.cross(u,[0,1,0])
            m.setD(b,j,R.from_rotvec(un(x)*np.radians(w*(1-LEAN['keep'])*6*np.log1p(np.exp((a-LEAN['start']-8)/6))) if np.linalg.norm(x)>1e-4 else [0,0,0])*old[b])
        # 支撐腳：落點和方向
        w1,w2=ST(t,*STEP1),ST(t,*STEP2); tp=toe[j].copy() if t<=STEP1[0] else toe[12]*(1-w1)+ball*w1; 
        if STEP1[0]<t<STEP1[1]: tp[1]+=.09*np.sin(np.pi*(t-.2)/.2)
        tp=tp*(1-w2)+end*w2+[0,.05*np.sin(np.pi*np.clip((t-STEP2[0])/(STEP2[1]-STEP2[0]),0,1)),0]
        c0=old[s+'Foot'],old[s+'ToeBase']; fl=[m.Q0[s+b][flat]*m.U[s+b].inv() for b in('Foot','ToeBase')]
        y=float(YAW(t)[0]) if .2<=t<STEP2[1] else ty[j]; fl=[R.from_euler('y',g*(y-ty[flat]),degrees=True)*r for r in fl]
        we=ST(t,*STEP2); e=[R.from_euler('y',g*(y-ty[-1]),degrees=True)*(m.Q0[s+b][-1]*m.U[s+b].inv()) for b in('Foot','ToeBase')]
        w=ST(t,.2,.36); D=[sl(R.from_euler('y',g*(y-ty[j]),degrees=True)*c,sl(f,z,we),w) for c,f,z in zip(c0,fl,e)]
        pv=.10*ST(t,.40,.50)*(1-ST(t,1.15,1.35)); ax=D[0].apply([1,0,0]); D[0]=R.from_rotvec(ax*pv)*D[0] # 轉的時候腳跟微離地
        ank=tp-(D[0]*m.U[s+'Foot']).apply(m.off[s+'ToeBase'])
        # 胯：保持水平位置，抬到支撐腿接近打直
        h=m.P0[j,0].copy(); hj=h+m.Q['Hips'][j].apply(m.off[s+'UpLeg']); L0=np.linalg.norm(m.P0[j,I[s+'UpLeg']]-m.P0[j,I[s+'Foot']])
        w=ST(t,.42,.62)*(1-ST(t,1.05,1.30)); Lw=L0*(1-w)+BEND*Lm*w; r=np.linalg.norm((hj-ank)[[0,2]]); y1=ank[1]+np.sqrt(max(Lw**2-r*r,.01)); h[1]+=(y1-hj[1])*ST(t,.30,.45)*(1-ST(t,1.30,1.45)); P[j,0]=h
        m.K=getattr(m,'K',{}); m.K[j]=(D,ank)
    # 踢中前後眼睛看對手（原本仰頭看天）
    for j in range(n):
        w=.36*ST(j/60,.62,.76)*(1-ST(j/60,1.1,1.35)); H=m.D('Head',j); f=H.apply([0,0,1]); g1=un(op[j]-m.P0[j,I['Head']]); r=R.from_rotvec(un(np.cross(f,g1))*np.arccos(np.clip(f@g1,-1,1))*w); m.setD('Neck',j,sl(R.identity(),r,.45)*m.D('Neck',j)); m.setD('Head',j,r*H)
    from scipy.ndimage import gaussian_filter1d as G
    P[:,0,1]=G(P[:,0,1],1.6,mode='nearest')
    for j in range(n):
        t=j/60; D,ank=m.K[j]; m.P[j]=P[j]; old={b:m.Q0[b][j]*m.U[b].inv() for b in B}
        # 踢出的腳：離地前以前腳掌踩定，落地後不再拖
        a=ot[0]*(1-ST(t,*LIFT))+ot[j]*ST(t,*LIFT); fo=m.Q0[o+'Foot'][j]; oan=a-(ot[j]-oa[j])+[0,.07*np.sin(np.pi*np.clip((t-.39)/.18,0,1)),0]; wl=ST(t,*LAND); oan=oan*(1-wl)+of*wl; dO={b:sl(old[o+b],m.Q0[o+b][-1]*m.U[o+b].inv(),wl) for b in('Foot','ToeBase')}
        for x,an,ft in((s,ank,D),(o,oan,(dO['Foot'],dO['ToeBase']))):
            kp=m.P0[j,I[x+'Leg']]-(m.P0[j,I[x+'UpLeg']]+m.P0[j,I[x+'Foot']])/2
            if x==s:
                f=ft[0].apply([0,0,1]); f=un(f*[1,0,1]); w=ST(t,.25,.45)*(1-ST(t,1.45,1.7)); hf=(m.Q['Hips'][j]*m.U['Hips'].inv()).apply([0,0,1]); po=un(un(kp)*(1-w)+w*un(f+.35*un(hf*[1,.2,1])))
            else: r=m.Q['Hips'][j]*m.Q0['Hips'][j].inv(); po=un(r.apply(kp))
            u0=old[x+'Leg']; e=m.leg(j,x,an,po); worst=max(worst,e)
            if x==o and .70<t<1.3: # 踢完那段，腳掌有一部分跟著小腿走，腳踝才不會翻
                r=m.D(x+'Leg',j)*u0.inv(); w=.4*ST(t,.74,.82)*(1-ST(t,1.1,1.3)); ft=[sl(z,r*z,w) for z in ft]
            m.setD(x+'Foot',j,ft[0]); m.setD(x+'ToeBase',j,ft[1])
        m.fk(j)
    for b in B:
        if b!='Hips' and not(b in('Spine','Spine1','Spine2','Neck','Head') or any(z in b for z in('Leg','Foot','Toe'))): continue
        cI=B.index(b); L=np.array([((m.Q[PAR[b]][j].inv()*m.Q[b][j]) if b in PAR else m.Q[b][j]).as_quat() for j in range(n)])
        if b=='Hips':
            q0=R.from_quat(q[:,cI]); fix=(q0*R.from_quat(np.array([m.Q0[b][j].as_quat() for j in range(n)])).inv()); L=np.array([(fix[j]*m.Q[b][j]).as_quat() for j in range(n)])
        L*=np.sign((L*q[:,cI]).sum(1))[:,None]; q[:,cI]=L*1e4
    # 肩膀、手接在胸口上，跟著胸口走
    dp=(m.P[:,0]-m.P0[:,0]); ps+=dp/np.array(sc); print(k,'腿不夠長最多',round(worst*100,1),'cm；胯最多抬',round(dp[:,1].max()*100,1),'cm')
    F['q']=np.round(q).astype(int).reshape(-1).tolist(); F['p']=ps.round(4).reshape(-1).tolist()
# 對手：被踢前後的兩步改成一腳一腳抬起來踏（原本貼著地拖 22、10 公分）
for k,one,two in(('high_m','Left','Right'),('high_t','Right','Left')):
    T=d['takes'][k]; n=T['n']; m=Man(T,1,B,UP[T['who'][1]]); F=A['takes'][k]['f'][1]; q=np.array(F['q'],float).reshape(n,len(B),4); a,e=30,54
    for j in range(a+1,e+1):
        t=j/60
        for s,lo,hi,h in((one,.50,.71,.05),(two,.735,.90,.04)):
            fi=m.ix[s+'Foot']; w=ST(t,lo,hi); x0,x1=m.P0[a,fi],m.P0[e,fi]; an=x0*(1-w)+x1*w+[0,h*np.sin(np.pi*np.clip((t-lo)/(hi-lo),0,1)),0]
            if s==two: an[1]-=max(m.P0[a,m.ix[s+'ToeBase'],1]-.012,0)*ST(t,.50,.57)*(1-w) # 站著的那隻腳要踩到地
            kp=m.P0[j,m.ix[s+'Leg']]-(m.P0[j,m.ix[s+'UpLeg']]+m.P0[j,fi])/2; m.leg(j,s,an,un(kp))
            for b in('Foot','ToeBase'): m.Q[s+b][j]=sl(m.Q0[s+b][a],m.Q0[s+b][e],w)
        for s in(one,two):
            for b in(s+'UpLeg',s+'Leg',s+'Foot',s+'ToeBase'): c=B.index(b); L=(m.Q[PAR[b]][j].inv()*m.Q[b][j]).as_quat(); q[j,c]=L*np.sign(L@q[j,c])*1e4
    F['q']=np.round(q).astype(int).reshape(-1).tolist()
json.dump(A,open(sys.argv[3],'w'))
