"""站立踢擊、格擋、被擊倒：InterHuman 同一段連續真人對打 → 畫面座標。python3 strike_exp.py
每招只用一個連續來源，不拼接。輸出 site/strike.json（q 世界旋轉、p 臀部、foot 踩地腳、fa 0＝踩地 1＝照錄到的腿）"""
from sm import *; import json
from scipy.ndimage import gaussian_filter1d as gf
N=['Hips','LeftUpLeg','RightUpLeg','LowerBack','LeftLeg','RightLeg','Spine','LeftFoot','RightFoot','Spine1','LeftToeBase','RightToeBase','Neck','LeftShoulder','RightShoulder','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand']
SRC=open('moves.py').read(); HEAD=SRC[:SRC.index('# 拆成單招')]
# hits：(原片秒, 誰打, 肢體, 打在哪, 力道0-2, 擋住?)；fall：(原片秒, 誰倒)
TAKES={
 # pin：(誰, 左0右1, 起, 迄) 成品秒數，這段時間腳釘在原地（可以轉）；起點是 0 就釘在迄那一刻的位置
 # step：(誰, 左0右1, 抬腳, 落地) 成品秒數，指定這一步什麼時候踏，落地後踩死到下一步或結束
 # spin：出招的人會轉身，腳的方向照真人；jump：真的騰空；raw：這些人整段照真人的腿（走路、慶祝）；lie：全程躺著或趴著的人
'back':dict(clip='1253',a=22.80,b=24.05,at=23.30,spin=1,lead=(1,.24),near=.31,shove=.42,sv=.02,hits=[(23.31,0,'RightFoot','body',2,0,'back')]),
 'heel':dict(clip='1702',a=53.42,b=54.86,at=54.2,spin=1,near=.0,step=[(1,0,.80,1.01),(1,1,1.02,1.20)],hits=[(54.27,0,'RightFoot','head',2,0,'heel')]),
 'spinelb':dict(clip='1596',a=40.72,b=42.02,at=41.2,spin=1,near=.075,pin=[(0,1,0,.13),(0,0,.45,.90)],step=[(0,1,.62,.88),(0,0,.90,1.24)],stepin=(.17,(40.80,41.10),(41.33,41.60)),hits=[(41.235,0,'RightElbow','head',2,0)]),
 'fly':dict(clip='1788',a=53.72,b=55.05,at=54.4,jump=(54.22,54.66),near=.0,shove=.32,sv=.0,step=[(1,1,.80,.94),(1,0,.95,1.14)],hits=[(54.50,0,'LeftKnee','head',2,0,'fly')]),
 'feint':dict(clip='1571',a=1.08,b=2.36,at=1.6,swap=1,near=.14,miss=[(1.50,0,'LeftHand')],hits=[(1.925,0,'LeftHand','head',1,0)]),
 'enter':dict(clip='W:SwingShoulders:2.2:6.6',a=.50,b=3.78,at=2.1,raw=(0,1),solo=1,view=-90,hits=[]),
 'win':dict(clip='1788',a=70.12,b=71.95,at=70.6,raw=(0,1),lie=1,solo=1,view=-25,fast=[(70.50,71.00,.5)],hits=[]),
}
def plant(F,fa,tag,kick=None,after=0):
    """踩地就釘住：不動的時段位置固定；慢慢漂的改成抬腳走一小步。不會貼地滑"""
    n=len(F); ss=lambda z:(lambda z:z*z*(3-2*z))(np.clip(z,0,1))
    ALL=[]
    for j in (0,1):
        P=F[:,j][:,[0,2]].copy(); Q=gf(P,1.5,axis=0); v=np.r_[0,np.linalg.norm(np.diff(Q,axis=0),axis=1)]*100
        ok=(v<1.15)&(F[:,j,1]<.055)&(fa[:,j]<.35); S=[]; i=0
        while i<n:
            if not ok[i]: i+=1; continue
            e=i+1
            while e<n and ok[e] and np.linalg.norm(Q[e]-Q[i])<.055: e+=1
            if e-i>=4: S.append([i,e-1,Q[i:e].mean(0)])
            i=e
        # 支撐腳在原地磨來磨去（出腿、出膝時常見）：前後不到 10 公分、又沒真的抬起來，就當成同一個踩點
        M=[]; sup=kick is not None and j!=kick
        for s,e,m in S:
            if M and s-M[-1][1]<(30 if sup else 16) and np.linalg.norm(m-M[-1][3])<(.17 if sup else .10) and F[M[-1][1]:s+1,j,1].max()<(.09 if sup else .05):
                x=M[-1]; F[x[1]:s+1,j,1]*=.25; fa[x[1]:s+1,j]*=.1; L0,L1=x[1]-x[0]+1,e-s+1; x[2]=(x[2]*L0+m*L1)/(L0+L1); x[1]=e
            else: M.append([s,e,m,m])
        S=[x[:3] for x in M]
        if not S: continue
        for x,y in zip(S,S[1:]):      # 兩段踩地緊接著：中間讓出 8 格跨過去
            g=y[0]-x[1]
            if g<8: d=(9-g)//2+1; x[1]=max(x[0]+1,x[1]-d); y[0]=min(y[1]-1,y[0]+d)
        ALL.append((j,P,S))
    # 兩腳同時跨步會像跳起來：錯開，先動的先落地，後動的等它踩到才起步（真的抬高的踢腿不動）
    if len(ALL)==2:
        for a0,a1 in zip(ALL[0][2],ALL[0][2][1:]):
            for b0,b1 in zip(ALL[1][2],ALL[1][2][1:]):
                lo,hi=max(a0[1],b0[1]),min(a1[0],b1[0])
                if hi-lo<5 or lo<after: continue      # 出招前的轉身踏步照真人的，只整理打完之後的步子
                if max(fa[a0[1]:a1[0]+1,0].max(),fa[b0[1]:b1[0]+1,1].max())>(.85 if kick is not None else 2): continue
                mv=(a1[2]+b1[2]-a0[2]-b0[2])/2; f,g=((a0,a1),(b0,b1)) if a0[2]@mv>=b0[2]@mv else ((b0,b1),(a0,a1))      # 往哪邊走，那一側的腳先踩出去，兩腳才不會併在一起
                s0,e0=min(f[0][1],g[0][1]),max(f[1][0],g[1][0]); mid=(s0+e0)//2
                f[0][1]=max(f[0][0]+1,min(f[0][1],mid-8)); f[1][0]=mid+1; g[0][1]=mid-1; g[1][0]=min(g[1][1]-1,max(g[1][0],mid+8)); print(tag,'兩腳錯開',round(s0/60,2),round(mid/60,2),round(e0/60,2)); f[1].append(1); g[1].append(1)
    for j,P,S in ALL:
        S=[(x+[0]*4)[:4] for x in S]
        off=np.zeros((n,2)); w=np.zeros(n)
        for s,e,m,_ in S: off[s:e+1]=m-P[s:e+1]
        for s,e,_,_ in S: fa[s:e+1,j]*=.15; F[s:e+1,j,1]*=.3
        for x,y in zip([None]+S,S+[None]):
            if x is None: off[:y[0]]=off[y[0]]*ss(np.arange(y[0])/max(1,y[0]))[:,None] if y[0]>12 else off[y[0]]; continue
            if y is None:
                r=np.arange(x[1]+1,n); off[r]=off[x[1]]*(1-ss((r-x[1])/14))[:,None]; continue
            r=np.arange(x[1]+1,y[0]); z=(r-x[1])/(y[0]-x[1]); dd=np.linalg.norm(y[2]-x[2])
            if dd<.13 or y[3]: P[r]=x[2]+(y[2]-x[2])*ss(z)[:,None]; off[r]=0
            else: off[r]=off[x[1]]+(off[y[0]]-off[x[1]])*ss(z)[:,None]
            F[r,j,1]=np.maximum(F[r,j,1],np.sin(np.pi*z)*np.clip(dd*.45,.02,.06))
            fm=fa[r,j].max() if len(r) else 0
            if fm<.85 or kick is None and x[1]>=after: fa[r,j]*=.1; F[r,j,4]=np.minimum(F[r,j,4],.35)      # 走步用抬腳的路徑，不用錄到的腿：錄到的腿會拖著地
        F[:,j][:,[0,2]]=gf(P+off,1.0,axis=0); F[:,j,4]=gf(F[:,j,4],1.5); fa[:,j]=gf(fa[:,j],1.5)
        print(tag,'LR'[j],'踩地段',[(round(s/60,2),round(e/60,2)) for s,e,*_ in S])
def warp(c):
    """原片時間 → 成品時間：重擊命中前加速，命中後稍慢再恢復"""
    s=np.arange(c['a'],c['b'],1/480); v=np.ones(len(s))
    for t,_,_,_,lv,*_ in c['hits']:
        if lv>0: v*=1+(.55 if lv==2 else .25)*np.exp(-((s-(t-.055))/np.where(s<t-.055,.09,.035))**2)
        if lv==2: v*=1-.16*np.exp(-((s-(t-.42))/.12)**2)      # 蓄力稍微沉住
    for a,b,m in c.get('fast',[]): v*=1+(m-1)/((1+np.exp(-(s-a)/.04))*(1+np.exp((s-b)/.04)))
    u=np.clip((s-(c['b']-.22))/.22,0,1); v*=1-.8*u*u*(3-2*u)      # 結尾慢慢停下來
    T=np.r_[0,np.cumsum(1/v)[:-1]/480]; return s,T
if __name__=='__main__':
    out={'bones':N,'h0':.976,'takes':{}}
    for k,c in TAKES.items():
        m_=two(c['clip'])[0][1]; E={}; exec(HEAD.replace("i,t0,t1='1800',1.,62.",f"i,t0,t1='{c['clip']}',.1,{len(m_)/60-.2}").replace("print(","(lambda *a:0)("),E)
        if c.get('solo'): E=dict(E,D=[E['D'][0]]*2)   # 單人招：看不見的另一人直接用同一份，免得檢查到沒出場的人
        th=E['th']; f0=int(c['at']*60); s,T=warp(c); n=int(T[-1]*60); sr=np.interp(np.arange(n)/60,T,s)*60; sw=c.get('swap',0); ang=(np.median(th) if c.get('solo') else th[f0])+np.pi*sw+np.radians(c.get('view',0)); Y=Ro.from_euler('y',ang).as_matrix()
        X0,X1=E['D'][0][1],E['D'][1][1]; cc=(X0[f0,0] if c.get('solo') else (X0[f0,0]+X1[f0,0])/2)*[1,0,1]
        sr0=sr; lin=lambda A:(lambda a,z:A[a]*(1-z)+A[np.minimum(a+1,len(A)-1)]*z)(sr.astype(int),(sr%1).reshape((-1,)+(1,)*(A.ndim-1)))
        R={'n':n,'th':[0]*n,'c':[0]*(2*n),'f':[],'hits':[],'src':c['clip']}
        for w_ in(0,1):
            w=1-w_ if sw else w_; sr=sr0
            if c.get('hold',(9,))[0]==w_:      # 這個人慢慢停住（下一個動作不要演出來），另一個人照常收腳
                u=np.clip((np.arange(n)/60-c['hold'][1])/(c['hold'][2]-c['hold'][1]),0,1); d=np.diff(sr0,prepend=sr0[0])*(1-u*u*(3-2*u)); sr=sr0[0]+np.cumsum(d)
            if c.get('lead',(9,))[0]==w_: sr=np.minimum(sr0+c['lead'][1]*60,len(E['D'][w][1])-2)      # 這個人整段早一點
            q,X=E['D'][w]
            q=lin(q); q/=np.linalg.norm(q,axis=-1,keepdims=True); G=Ro.from_matrix(np.einsum('ij,njk->nik',Y,Ro.from_quat(q.reshape(-1,4)).as_matrix())).as_quat().reshape(n,22,4)
            for f in range(1,n): z=(G[f]*G[f-1]).sum(1)<0; G[f][z]*=-1
            J=(lin(X)-cc)@Y.T
            # 骨盆朝向變化：支撐腳跟著轉
            hv=E['D'][w][1]; pv=X[:,1]-X[:,2]; py=np.unwrap(np.arctan2(-pv[:,2],pv[:,0]))   # 骨盆側軸的 yaw
            # 每個人的地面高度錄得不準（差可到 10 公分）：以腳踝最低的高度當地面，骨盆一起扣掉；站太高的再壓低，腳才踩得實
            an_=X[:,[7,8],1]; off=np.percentile(an_[max(0,int(c['a']*60)-120):int(c['fall'][0]*60-6 if 'fall' in c and c['fall'][1]==w_ and not c.get('lie') else c['b']*60+60)],12)-.085; HK=lambda h,air:(lambda z:np.where(z>.93,.93+(z-.93)*(.3+.4*air),z))(h-off)
            fe=E['feet'](w); an=X[:,[7,8],1]; st=np.percentile(an,8,axis=0); A=np.clip((an-st-.05)/.13,0,1); A=A*A*(3-2*A); A=gf(A,1.6,axis=0)
            if 'fall' in c and c['fall'][1]==w_: u=np.clip((np.arange(len(X))/60-c['fall'][0])/.22,0,1); A=np.maximum(A,(u*u*(3-2*u))[:,None])
            a0=int(c['a']*60); F=[]
            if c.get('spin') and w_==0:
                Gr=Ro.from_quat(E['D'][w][0].reshape(-1,4)).as_matrix().reshape(-1,22,3,3); fe2=[]
                for j,(ball,cl,Fw,pit) in enumerate(fe):
                    f_=Gr[:,7+j]@[0,0,1.]; f_[:,1]=0; ry=np.unwrap(np.arctan2(gf(f_[:,0],2),gf(f_[:,2],2))); ry+=2*np.pi*np.round((py[a0]-ry[a0])/2/np.pi); d_=ry-py; d_-=2*np.pi*np.round(np.median(d_[a0-10:a0+100])/2/np.pi); ry=py+np.clip(d_,*((-.35,1.15) if j==0 else (-1.15,.35))); ry=gf(ry,2)
                    Fr=np.stack([np.sin(ry),0*ry,np.cos(ry)],1); fe2.append((X[:,7+j]+Fr*.15,cl,Fr,pit))
                fe=fe2
            for j,(ball,cl,Fw,pit) in enumerate(fe):
                yaw=np.unwrap(np.arctan2(Fw[:,0],Fw[:,2])); oth=gf(A[:,1-j]*(1-A[:,j]),3); base=gf(py,45)
                # 骨盆轉超過腳 35 度，腳就跟著轉（轉前腳掌）；不然大腿會被絞成麻花，髖部縮成一點
                y0=yaw+0; st=slice(a0,a0+12); dl=(py-np.median(py[st]))-(y0-np.median(y0[st])); ex=gf(dl-np.clip(dl,-.6,.6),2.5)
                if 'fall' in c and c['fall'][1]==w_: ex*=1-np.clip((np.arange(len(X))/60-c['fall'][0]+.3)/.3,0,1)
                yaw=y0 if c.get('spin') and w_==0 else y0+ex
                b=(lin(ball)-cc)@Y.T; yy=lin(yaw)+ang; F.append(np.stack([b[:,0],lin(cl),b[:,2],yy,np.radians(lin(pit))],1))
            F=np.stack(F,1); fa=lin(A)
            # 沒有真的抬腳時，腳底離地壓低；兩腳都離地就整個人往下放
            sp=np.stack([np.r_[0,np.linalg.norm(np.diff(gf(F[:,j][:,[0,2]],1.5,axis=0),axis=0),axis=1)]*60 for j in(0,1)],1); mv=gf(np.clip((sp-.25)/.6,0,1),2,axis=0)   # 在移動的腳照樣抬，不然會貼地滑
            z=np.clip(F[...,1]/.10,0,1); F[...,1]*=.25+.75*np.maximum(z*z*(3-2*z),mv)
            jp=np.zeros(n)
            if 'jump' in c and w_==0: t0_,t1_=np.interp(c['jump'],s,T); u=np.arange(n)/60; jp=(lambda z:z*z*(3-2*z))(np.clip((u-t0_)/.12,0,1))*(lambda z:z*z*(3-2*z))(np.clip((t1_-u)/.12,0,1))
            low=gf(F[...,1].min(1),1.5)*(1-jp); F[...,1]-=low[:,None]; F[...,1]=np.maximum(F[...,1],.034*mv)
            va=np.radians(c.get('view',0)); ax=np.array([np.cos(va),-np.sin(va)]); sx=np.array([np.sin(va),np.cos(va)])
            if w_==1 and 'near' in c: 
                mvv=-c['near']*ax+c.get('side',0)*sx; J[...,[0,2]]+=mvv; F[...,[0,2]]+=mvv      # 兩人距離拉近，整段固定不變
                if 'shove' in c:      # 被踹退：後腳先退、前腳再跟，各抬一下，不是整個人平移
                    u=np.arange(n)/60-np.interp(c['hits'][-1][0],s,T)-c.get('sv',0); ss=lambda a,b:(lambda z:z*z*(3-2*z))(np.clip((u-a)/(b-a),0,1)); J[...,[0,2]]+=c['shove']*ss(0,.46)[:,None,None]*ax
                    rr=int(F[0,1,0]>F[0,0,0])
                    for j,(p0,p1) in ((rr,(.03,.27)),(1-rr,(.25,.50))): z=ss(p0,p1); F[:,j,0]+=c['shove']*z*ax[0]; F[:,j,2]+=c['shove']*z*ax[1]; F[:,j,1]+=.07*np.sin(np.pi*np.clip((u-p0)/(p1-p0),0,1))
            if w_==0 and 'stepin' in c:      # 踏進去的步子跨大一點：哪隻腳正在走，就在那時候多走
                d_,*W_=c['stepin']; u=np.arange(n)/60; Z=[(lambda z:z*z*(3-2*z))(np.clip((u-np.interp(p0,s,T))/(np.interp(p1,s,T)-np.interp(p0,s,T)),0,1)) for p0,p1 in W_]; h_=gf(.72*Z[0]+.28*Z[1],3); J[...,[0,2]]+=d_*h_[:,None,None]*ax
                for j in (0,1): F[:,j,0]+=d_*Z[j]*ax[0]; F[:,j,2]+=d_*Z[j]*ax[1]
            if w_==0 and 'back' in c:      # 出招的人收腿後也退半步，回到站架的距離
                u=np.arange(n)/60-np.interp(c['hits'][-1][0],s,T)-c['sv']; ss=lambda a,b:(lambda z:z*z*(3-2*z))(np.clip((u-a)/(b-a),0,1)); J[...,0]-=c['back']*.6*ss(.05,.42)[:,None]
                rr=int(F[-1,1,0]<F[-1,0,0]); z=ss(.08,.36); F[:,rr,0]-=c['back']*z; F[:,rr,1]+=.06*np.sin(np.pi*np.clip((u-.08)/.28,0,1))
            if c.get('spin') and w_==0 and c['hits'][-1][2].endswith('Foot'):      # 單腳轉身時支撐腳會漂：整個人（骨盆和兩腳）一起扣回去，腳就釘在原地，打完也不會滑回來
                ki=0 if c['hits'][-1][2][0]=='L' else 1; hn=int(np.interp(c['hits'][-1][0],s,T)*60); p0=p1=hn
                while p0>0 and fa[p0-1,ki]>.3: p0-=1
                while p1<n-1 and fa[p1+1,ki]>.3: p1+=1
                q_=np.clip(np.arange(n),p0,p1); d_=gf(F[:,1-ki][:,[0,2]],1.5,axis=0); d_=gf(d_[q_]-d_[hn],2,axis=0); print(k,'支撐腳漂',np.abs(d_).max(0).round(2),p0,p1)
                J[...,[0,2]]-=d_[:,None]; F[...,[0,2]]-=d_[:,None]
            kh=[h for h in c['hits'] if h[1]==w_ and h[2][-4:] in('Foot','Knee')]; (lambda *a:0 if w_ in c.get('raw',()) or c.get('lie') or c.get('solo') else plant(*a))(F,fa,k+'紅藍'[w_],(0 if kh[0][2][0]=='L' else 1) if kh else None,np.interp(c['hits'][-1][0],s,T)*60 if w_==0 and c['hits'] else 0)
            for w2,j,t0,t1 in c.get('pin',[]):
                if w2==w_: a_,b_=int(t0*60),int(t1*60); F[a_:b_+1,j][:,[0,2]]=F[a_ if a_ else b_,j,[0,2]]; F[a_:b_+1,j,1]*=.1; fa[a_:b_+1,j]*=.1
            for w2,j,t0,t1 in c.get('step',[]):
                if w2!=w_: continue
                a_,b_=int(t0*60),int(t1*60); z=np.clip((np.arange(n)-a_)/(b_-a_),0,1); e_=z*z*(3-2*z); P0,P1=F[a_].copy(),F[-1].copy(); I=np.arange(n)>=a_
                for x_ in (0,2,3): F[I,j,x_]=(P0[j,x_]+(P1[j,x_]-P0[j,x_])*e_)[I]
                h_=min(.11,.04+.12*np.linalg.norm(P1[j,[0,2]]-P0[j,[0,2]])); F[I,j,1]=(P0[j,1]*(1-e_)+h_*np.sin(np.pi*z))[I]; F[I,j,4]=(P0[j,4]*(1-e_)+(.08+.25*np.sin(np.pi*z))*e_)[I]; fa[I,j]*=(1-e_)[I]*.3
            if c.get('spin') and w_==0:      # 另一隻腳在空中時，支撐腳前腳掌要踩死在地上轉，不能跟著離地
                for j in (0,1): g_=gf(np.clip((fa[:,1-j]-.15)/.35,0,1),2)*(1-np.clip((fa[:,j]-.5)/.3,0,1)); F[:,j,1]*=1-g_; fa[:,j]*=1-g_
            y=HK(J[:,0,1],np.clip(fa.max(1)*1.5-.5,0,1)); y=y*(1-jp)+(J[:,0,1]-off)*jp
            if w_ in c.get('raw',()): fa[:]=1; y=J[:,0,1]-off
            if c.get('lie') and w_==1: fa[:]=1
            if c.get('lie') and w_==1: y=J[:,0,1]-off
            elif 'fall' in c and c['fall'][1]==w_:      # 倒下的過程漸漸換回錄到的高度，落地由 solve.js 貼墊子
                ft=np.interp(c['fall'][0],s,T); u=np.clip((np.arange(n)/60-ft)/.3,0,1); u=u*u*(3-2*u); y=np.where(J[:,0,1]-off>.93,y,J[:,0,1]-off*(1-u))
            J[:,0,1]=gf(y,1.5)
            print(k,'紅藍'[w_],'地面差cm',round(off*100,1),'骨盆',J[:,0,1].min().round(2),J[:,0,1].max().round(2));  R['f'].append(dict(q=G.round(4).ravel().tolist(),p=J[:,0].round(4).ravel().tolist(),foot=F.round(4).ravel().tolist(),fa=fa.round(3).ravel().tolist()))
            print(k,'紅藍'[w_],'離地腿最大',fa.max(0).round(2),'骨盆高',J[:,0,1].min().round(2),'骨盆轉',np.degrees(np.ptp(lin(py))).round())
        for t,w,l,p,lv,bl,*st in c['hits']: R['hits'].append(dict(**({'st':st[0]} if st else {}),t=round(float(np.interp(t,s,T)),3),w=w,l=l,p=p,lv=lv,bl=bl))
        if 'fall' in c: R['fall']=.001 if c.get('lie') else round(float(np.interp(c['fall'][0],s,T)),3)
        for z in ('solo','lie','spin'): 
            if c.get(z): R[z]=1
        if 'jump' in c: R['jump']=[round(float(v),3) for v in np.interp(c['jump'],s,T)]
        if 'raw' in c: R['raw']=list(c['raw'])
        R['miss']=[dict(t=round(float(np.interp(t,s,T)),3),w=w,l=l) for t,w,l in c.get('miss',[])]
        out['takes'][k]=R; print(k,n,'格',round(n/60,2),'秒',R['hits'])
    json.dump(out,open('/tmp/w/site/strike.json','w'),separators=(',',':'))
