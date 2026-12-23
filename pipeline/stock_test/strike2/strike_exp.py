"""站立踢擊、格擋、被擊倒：InterHuman 同一段連續真人對打 → 畫面座標。python3 strike_exp.py
每招只用一個連續來源，不拼接。輸出 site/strike.json（q 世界旋轉、p 臀部、foot 踩地腳、fa 0＝踩地 1＝照錄到的腿）"""
from sm import *; import json
from scipy.ndimage import gaussian_filter1d as gf
N=['Hips','LeftUpLeg','RightUpLeg','LowerBack','LeftLeg','RightLeg','Spine','LeftFoot','RightFoot','Spine1','LeftToeBase','RightToeBase','Neck','LeftShoulder','RightShoulder','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand']
SRC=open('moves.py').read(); HEAD=SRC[:SRC.index('# 拆成單招')]
# hits：(原片秒, 誰打, 肢體, 打在哪, 力道0-2, 擋住?)；fall：(原片秒, 誰倒)
TAKES={
 'hook':dict(clip='1867',a=34.30,b=35.36,at=34.88,hits=[(34.905,0,'LeftHand','head',2,0)]),
 'upper':dict(clip='1855',a=46.05,b=47.20,at=46.75,hits=[(46.467,0,'RightHand','guard',0,1),(46.790,0,'LeftHand','head',2,0,'up')]),
 'elbow':dict(clip='1702',a=23.12,b=24.72,at=23.62,near=-.10,view=-32,fast=[(23.95,24.40,1.3)],hits=[(23.697,0,'RightElbow','head',2,0)]),
 'knee':dict(clip='1702m',a=31.17,b=32.06,at=31.60,near=float(__import__('os').environ.get('NR','.0')),side=float(__import__('os').environ.get('SIDE','.06')),shove=.38,sv=.04,hits=[(31.62,0,'RightKnee','body',2,0)]),
 'teep':dict(clip='590',a=1.70,b=3.02,at=2.27,view=-14,near=.17,shove=.52,hits=[(2.283,0,'RightFoot','body',2,0,'teep')]),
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
        S=[x+[0]*(4-len(x)) for x in S]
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
        th=E['th']; f0=int(c['at']*60); s,T=warp(c); n=int(T[-1]*60); sr=np.interp(np.arange(n)/60,T,s)*60; sw=c.get('swap',0); ang=th[f0]+np.pi*sw+np.radians(c.get('view',0)); Y=Ro.from_euler('y',ang).as_matrix()
        X0,X1=E['D'][0][1],E['D'][1][1]; cc=(X0[f0,0]+X1[f0,0])/2*[1,0,1]
        sr0=sr; lin=lambda A:(lambda a,z:A[a]*(1-z)+A[np.minimum(a+1,len(A)-1)]*z)(sr.astype(int),(sr%1).reshape((-1,)+(1,)*(A.ndim-1)))
        R={'n':n,'th':[0]*n,'c':[0]*(2*n),'f':[],'hits':[],'src':c['clip']}
        for w_ in(0,1):
            w=1-w_ if sw else w_; sr=sr0
            if c.get('hold',(9,))[0]==w_:      # 這個人慢慢停住（下一個動作不要演出來），另一個人照常收腳
                u=np.clip((np.arange(n)/60-c['hold'][1])/(c['hold'][2]-c['hold'][1]),0,1); d=np.diff(sr0,prepend=sr0[0])*(1-u*u*(3-2*u)); sr=sr0[0]+np.cumsum(d)
            q,X=E['D'][w]
            q=lin(q); q/=np.linalg.norm(q,axis=-1,keepdims=True); G=Ro.from_matrix(np.einsum('ij,njk->nik',Y,Ro.from_quat(q.reshape(-1,4)).as_matrix())).as_quat().reshape(n,22,4)
            for f in range(1,n): z=(G[f]*G[f-1]).sum(1)<0; G[f][z]*=-1
            J=(lin(X)-cc)@Y.T
            # 骨盆朝向變化：支撐腳跟著轉
            hv=E['D'][w][1]; pv=X[:,1]-X[:,2]; py=np.unwrap(np.arctan2(-pv[:,2],pv[:,0]))   # 骨盆側軸的 yaw
            # 每個人的地面高度錄得不準（差可到 10 公分）：以腳踝最低的高度當地面，骨盆一起扣掉；站太高的再壓低，腳才踩得實
            an_=X[:,[7,8],1]; off=np.percentile(an_[max(0,int(c['a']*60)-120):int(c['fall'][0]*60-6 if 'fall' in c and c['fall'][1]==w_ else c['b']*60+60)],12)-.085; HK=lambda h,air:(lambda z:np.where(z>.93,.93+(z-.93)*(.3+.4*air),z))(h-off)
            fe=E['feet'](w); an=X[:,[7,8],1]; st=np.percentile(an,8,axis=0); A=np.clip((an-st-.05)/.13,0,1); A=A*A*(3-2*A); A=gf(A,1.6,axis=0)
            if 'fall' in c and c['fall'][1]==w_: u=np.clip((np.arange(len(X))/60-c['fall'][0])/.22,0,1); A=np.maximum(A,(u*u*(3-2*u))[:,None])
            a0=int(c['a']*60); F=[]
            for j,(ball,cl,Fw,pit) in enumerate(fe):
                yaw=np.unwrap(np.arctan2(Fw[:,0],Fw[:,2])); oth=gf(A[:,1-j]*(1-A[:,j]),3); base=gf(py,45)
                # 骨盆轉超過腳 35 度，腳就跟著轉（轉前腳掌）；不然大腿會被絞成麻花，髖部縮成一點
                y0=yaw+0; st=slice(a0,a0+12); dl=(py-np.median(py[st]))-(y0-np.median(y0[st])); ex=gf(dl-np.clip(dl,-.6,.6),2.5)
                if 'fall' in c and c['fall'][1]==w_: ex*=1-np.clip((np.arange(len(X))/60-c['fall'][0]+.3)/.3,0,1)
                yaw=y0+ex
                b=(lin(ball)-cc)@Y.T; yy=lin(yaw)+ang; F.append(np.stack([b[:,0],lin(cl),b[:,2],yy,np.radians(lin(pit))],1))
            F=np.stack(F,1); fa=lin(A)
            # 沒有真的抬腳時，腳底離地壓低；兩腳都離地就整個人往下放
            sp=np.stack([np.r_[0,np.linalg.norm(np.diff(gf(F[:,j][:,[0,2]],1.5,axis=0),axis=0),axis=1)]*60 for j in(0,1)],1); mv=gf(np.clip((sp-.25)/.6,0,1),2,axis=0)   # 在移動的腳照樣抬，不然會貼地滑
            z=np.clip(F[...,1]/.10,0,1); F[...,1]*=.25+.75*np.maximum(z*z*(3-2*z),mv)
            low=gf(F[...,1].min(1),1.5); F[...,1]-=low[:,None]; F[...,1]=np.maximum(F[...,1],.034*mv)
            va=np.radians(c.get('view',0)); ax=np.array([np.cos(va),-np.sin(va)]); sx=np.array([np.sin(va),np.cos(va)])
            if w_==1 and 'near' in c: 
                mvv=-c['near']*ax+c.get('side',0)*sx; J[...,[0,2]]+=mvv; F[...,[0,2]]+=mvv      # 兩人距離拉近，整段固定不變
                if 'shove' in c:      # 被踹退：後腳先退、前腳再跟，各抬一下，不是整個人平移
                    u=np.arange(n)/60-np.interp(c['hits'][-1][0],s,T)-c.get('sv',0); ss=lambda a,b:(lambda z:z*z*(3-2*z))(np.clip((u-a)/(b-a),0,1)); J[...,[0,2]]+=c['shove']*ss(0,.46)[:,None,None]*ax
                    rr=int(F[0,1,0]>F[0,0,0])
                    for j,(p0,p1) in ((rr,(.03,.27)),(1-rr,(.25,.50))): z=ss(p0,p1); F[:,j,0]+=c['shove']*z*ax[0]; F[:,j,2]+=c['shove']*z*ax[1]; F[:,j,1]+=.07*np.sin(np.pi*np.clip((u-p0)/(p1-p0),0,1))
            if w_==0 and 'back' in c:      # 出招的人收腿後也退半步，回到站架的距離
                u=np.arange(n)/60-np.interp(c['hits'][-1][0],s,T)-c['sv']; ss=lambda a,b:(lambda z:z*z*(3-2*z))(np.clip((u-a)/(b-a),0,1)); J[...,0]-=c['back']*.6*ss(.05,.42)[:,None]
                rr=int(F[-1,1,0]<F[-1,0,0]); z=ss(.08,.36); F[:,rr,0]-=c['back']*z; F[:,rr,1]+=.06*np.sin(np.pi*np.clip((u-.08)/.28,0,1))
            kh=[h for h in c['hits'] if h[1]==w_ and h[2][-4:] in('Foot','Knee')]; plant(F,fa,k+'紅藍'[w_],(0 if kh[0][2][0]=='L' else 1) if kh else None,np.interp(c['hits'][-1][0],s,T)*60 if w_==0 else 0)
            y=HK(J[:,0,1],np.clip(fa.max(1)*1.5-.5,0,1))
            if 'fall' in c and c['fall'][1]==w_:      # 倒下的過程漸漸換回錄到的高度，落地由 solve.js 貼墊子
                ft=np.interp(c['fall'][0],s,T); u=np.clip((np.arange(n)/60-ft)/.3,0,1); u=u*u*(3-2*u); y=np.where(J[:,0,1]-off>.93,y,J[:,0,1]-off*(1-u))
            J[:,0,1]=gf(y,1.5)
            print(k,'紅藍'[w_],'地面差cm',round(off*100,1),'骨盆',J[:,0,1].min().round(2),J[:,0,1].max().round(2));  R['f'].append(dict(q=G.round(4).ravel().tolist(),p=J[:,0].round(4).ravel().tolist(),foot=F.round(4).ravel().tolist(),fa=fa.round(3).ravel().tolist()))
            print(k,'紅藍'[w_],'離地腿最大',fa.max(0).round(2),'骨盆高',J[:,0,1].min().round(2),'骨盆轉',np.degrees(np.ptp(lin(py))).round())
        for t,w,l,p,lv,bl,*st in c['hits']: R['hits'].append(dict(**({'st':st[0]} if st else {}),t=round(float(np.interp(t,s,T)),3),w=w,l=l,p=p,lv=lv,bl=bl))
        if 'fall' in c: R['fall']=round(float(np.interp(c['fall'][0],s,T)),3)
        out['takes'][k]=R; print(k,n,'格',round(n/60,2),'秒',R['hits'])
    json.dump(out,open('/tmp/w/site/strike.json','w'),separators=(',',':'))
