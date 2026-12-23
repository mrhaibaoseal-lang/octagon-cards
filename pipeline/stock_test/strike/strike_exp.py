"""站立踢擊、格擋、被擊倒：InterHuman 同一段連續真人對打 → 畫面座標。python3 strike_exp.py
每招只用一個連續來源，不拼接。輸出 site/strike.json（q 世界旋轉、p 臀部、foot 踩地腳、fa 0＝踩地 1＝照錄到的腿）"""
from sm import *; import json
from scipy.ndimage import gaussian_filter1d as gf
N=['Hips','LeftUpLeg','RightUpLeg','LowerBack','LeftLeg','RightLeg','Spine','LeftFoot','RightFoot','Spine1','LeftToeBase','RightToeBase','Neck','LeftShoulder','RightShoulder','Head','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand']
SRC=open('moves.py').read(); HEAD=SRC[:SRC.index('# 拆成單招')]
# hits：(原片秒, 誰打, 肢體, 打在哪, 力道0-2, 擋住?)；fall：(原片秒, 誰倒)
TAKES={
 'low':dict(clip='1788',a=5.72,b=7.30,at=6.60,hits=[(6.587,0,'RightFoot','leg',2,0)]),
 'mid':dict(clip='1573',a=8.95,b=10.22,at=9.65,hold=(1,.86,1.06),hits=[(9.633,0,'RightFoot','body',2,0)]),
 'high':dict(clip='1654',a=19.34,b=21.15,at=20.12,hits=[(20.075,0,'RightFoot','head',2,0)]),
 'block':dict(clip='1702',a=19.80,b=21.75,at=20.8,hits=[(20.02,0,'LeftHand','guard',0,1),(20.27,0,'RightHand','guard',1,1),(20.50,0,'LeftHand','guard',0,1),(21.085,0,'RightFoot','guard',1,1)]),
 'ko':dict(clip='1619',a=50.75,b=53.35,at=51.45,swap=1,hits=[(51.383,0,'RightFoot','body',2,0)],fall=(51.80,1),fast=[(51.75,52.1,1.12),(52.1,52.75,1.5)]),
}
def warp(c):
    """原片時間 → 成品時間：重擊命中前加速，命中後稍慢再恢復"""
    s=np.arange(c['a'],c['b'],1/480); v=np.ones(len(s))
    for t,_,_,_,lv,_ in c['hits']:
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
            an_=X[:,[7,8],1]; off=np.percentile(an_[int(c['a']*60)-120:int(c['fall'][0]*60-6 if 'fall' in c and c['fall'][1]==w_ else c['b']*60+60)],12)-.085; HK=lambda h,air:(lambda z:np.where(z>.93,.93+(z-.93)*(.3+.4*air),z))(h-off)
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
            y=HK(J[:,0,1],np.clip(fa.max(1)*1.5-.5,0,1))
            if 'fall' in c and c['fall'][1]==w_:      # 倒下的過程漸漸換回錄到的高度，落地由 solve.js 貼墊子
                ft=np.interp(c['fall'][0],s,T); u=np.clip((np.arange(n)/60-ft)/.3,0,1); u=u*u*(3-2*u); y=np.where(J[:,0,1]-off>.93,y,J[:,0,1]-off*(1-u))
            J[:,0,1]=gf(y,1.5)
            print(k,'紅藍'[w_],'地面差cm',round(off*100,1),'骨盆',J[:,0,1].min().round(2),J[:,0,1].max().round(2));  R['f'].append(dict(q=G.round(4).ravel().tolist(),p=J[:,0].round(4).ravel().tolist(),foot=F.round(4).ravel().tolist(),fa=fa.round(3).ravel().tolist()))
            print(k,'紅藍'[w_],'離地腿最大',fa.max(0).round(2),'骨盆高',J[:,0,1].min().round(2),'骨盆轉',np.degrees(np.ptp(lin(py))).round())
        for t,w,l,p,lv,bl in c['hits']: R['hits'].append(dict(t=round(float(np.interp(t,s,T)),3),w=w,l=l,p=p,lv=lv,bl=bl))
        if 'fall' in c: R['fall']=round(float(np.interp(c['fall'][0],s,T)),3)
        out['takes'][k]=R; print(k,n,'格',round(n/60,2),'秒',R['hits'])
    json.dump(out,open('/tmp/w/site/strike.json','w'),separators=(',',':'))
