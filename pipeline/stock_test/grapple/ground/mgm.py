"""第一批地面動作：GrappleMap 整串姿勢 → site/grap.json。python3 mgm.py [只做哪幾段]"""
import sys,json; sys.path.insert(0,'/tmp/m')
_a=sys.argv; sys.argv=['x']; _s=open('/tmp/m/gm/gmexp.py').read(); exec(_s[:_s.index('# dt＝')]); sys.argv=_a
E=load()
exec(open('/tmp/m/mcfg.py').read())
def human(k,c):
    """真人雙人動作（InterHuman）：整段連續，不拼接。fwd/side＝紅方沿藍方身體方向平移（公尺），讓拳頭對準頭"""
    sys.path.insert(0,'/tmp/m/ih'); import sm as S_; h=c['ih']; D=S_.two(h['clip'])[::-1 if h.get('swap') else 1]; a,b=int(h['a']*60),int(h['b']*60); q=[gf(x[0],0) if 0 else x[0][a:b+1] for x in D]; J=[x[1][a:b+1].copy() for x in D]; n=b-a+1
    m=slice(int((h['ref']-h['a'])*60)-15,int((h['ref']-h['a'])*60)+15); B=J[1][m]; u=(B[:,15]-B[:,0]).mean(0)*[1,0,1]; u/=np.linalg.norm(u); r=np.cross(u,[0,1,0]); J[0]+=u*h.get('fwd',0)+r*h.get('side',0)
    fl=min(np.percentile(j[:,[7,8,10,11],1],3) for j in J); hold=int(h.get('hold',0)*60); y0=np.radians(c['yaw'])-np.arctan2(-u[2],u[0]); Y=Ro.from_euler('y',y0).as_matrix(); C0=(J[0][:,0]+J[1][:,0])/2; cc=gf(C0,25,axis=0,mode='nearest'); cc[:,1]=0
    # 結尾慢慢停住，不突然定格
    sr=np.arange(n,dtype=float); 
    if hold: e=n-1; K=18; k_=np.arange(1,hold+1); sr=np.r_[sr[:-K],(e-K)+K*(1-np.exp(-np.arange(0,hold+K)/K))]
    I=lambda A:(lambda i,z:A[i]*(1-z)+A[np.minimum(i+1,n-1)]*z)(sr.astype(int),(sr%1).reshape((-1,)+(1,)*(A.ndim-1))); N_=len(sr); cc=I(cc)
    R=dict(n=N_,marks=[0],air=c.get('air',[]),hit=0,gm=[],zoom=c['zoom'],tight=.8,snd=[],mat=1,name=c['name'],orb=c.get('orb',0),ot=c.get('ot',[0,1]),th=np.full(N_,y0).round(4).tolist(),c=cc[:,[0,2]].round(4).ravel().tolist(),f=[])
    for w in(0,1):
        Q=Ro.from_matrix(q[w].reshape(-1,3,3)).as_quat().reshape(n,22,4)
        for f in range(1,n): z=(Q[f]*Q[f-1]).sum(1)<0; Q[f][z]*=-1
        Q=I(gf(Q,1.0,axis=0,mode='nearest')); Q/=np.linalg.norm(Q,axis=-1,keepdims=True); Q=(Ro.from_matrix(Y)*Ro.from_quat(Q.reshape(-1,4))).as_quat().reshape(N_,22,4)
        for f in range(1,N_): z=(Q[f]*Q[f-1]).sum(1)<0; Q[f][z]*=-1
        j=(I(gf(J[w],1.0,axis=0,mode='nearest'))-[0,fl,0]-cc[:,None])@Y.T; R['f'].append(dict(q=Q.round(4).ravel().tolist(),p=j[:,0].round(4).ravel().tolist(),j=[]))
    print('==',k,'真人',N_,'格'); return R
def mix(h,Q,j,o):
    """下半身照騎乘姿勢；腰以上整段用真人出拳（頭、肩、兩手同一段錄影，不拆開）。只加一個固定前傾，把往前打變成往下打"""
    sys.path.insert(0,'/tmp/m/ih'); import sm as S_; D=S_.two(h['clip'])[::-1 if h.get('swap') else 1]; g,x=D[0]; n=len(Q); t=np.clip(h['a']+np.maximum(0,np.arange(n)/60-h.get('t0',0))*h['rate'],0,h['b'])
    v=1-np.exp(-np.maximum(0,t-(h['b']-.12))/.05); t=t-v*0; d=D[1][1][:,15]-x[:,12]; psi=gf(np.unwrap(np.arctan2(d[:,0],d[:,2])),25,mode='nearest'); f=t*60; i=f.astype(int); z=f-i
    G=[]
    for k in range(22): r=Ro.from_matrix(g[i,k]); G.append((Ro.from_rotvec((Ro.from_matrix(g[i+1,k])*r.inv()).as_rotvec()*z[:,None])*r))
    u=(o[:,22]-(j[:,8]+j[:,9])/2).mean(0); ph=np.arctan2(u[0],u[2]); ax=np.cross([0,1,0],[np.sin(ph),0,np.cos(ph)]); M=Ro.from_rotvec(ax*np.radians(h['lean']))
    # 打完收回一開始的架式
    r0=(np.arange(n)/60-h['end'])/.55; r0=np.clip(r0,0,1); r0=r0**3*(10+r0*(6*r0-15)); back=lambda W:(lambda b:Ro.from_rotvec((b*W.inv()).as_rotvec()*r0[:,None])*W)(Ro.from_quat(np.repeat(W[0].as_quat()[None],n,0)))
    out=Q.copy()
    for k,w in [(3,.35),(6,.7)]+[(k,1) for k in (9,12,13,14,15,16,17,18,19,20,21)]:
        W=M*Ro.from_euler('y',(ph-psi[i]).reshape(-1,1))*G[k]; W=back(W); b=Ro.from_quat(Q[:,k]); W=Ro.from_rotvec((W*b.inv()).as_rotvec()*w)*b; q=gf(np.array([a if m==0 else a for m,a in enumerate(W.as_quat())]),0) if 0 else W.as_quat()
        for m in range(1,n):
            if (q[m]*q[m-1]).sum()<0: q[m]*=-1
        out[:,k]=q
    return out
out={'bones':N,'h0':.976,'takes':{}}
for k,c in TAKES.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    if 'h4' in c:
        from h4d import h4d; out['takes'][k]=h4d(c); continue
    if 'ih' in c: out['takes'][k]=human(k,c); continue
    print('==',k); K=None; t=[0.]; marks=[]; P0=c.get('p0',.3)
    for (e,a,b,d),h in zip(c['e'],c['hold']):
        q=E[e][2][a:b]; q=q[::-1] if c.get('rev') and e in c['rev'] else q
        if K is None: K=[q[0]]+list(q); d=np.broadcast_to(d,len(q)-1); t+=[P0]+list(P0+np.cumsum(d))
        else: q=align(K[-1],q); d=np.broadcast_to(d,len(q)-1); K+=list(q[1:]); t+=list(t[-1]+np.cumsum(d))
        marks.append(round(t[-1],3))
        if h: K.append(K[-1]); t.append(t[-1]+h)
    K=np.array(K); T=np.arange(0,t[-1]+1e-6,1/60); X=PchipInterpolator(t,K,axis=0)(T); X=gf(X,c.get('sm',2.4),axis=0,mode='nearest')
    if c['red']: X=X[:,::-1]
    X[...,1]-=gf(X[...,1].min((1,2)),4)[:,None,None]
    n=len(X); y0=np.radians(c['yaw']); cc=gf(X.mean((1,2)),25,axis=0,mode='nearest'); cc[:,1]=0; Y=Ro.from_euler('y',y0).as_matrix()
    R=dict(n=n,marks=[0],air=c.get('air',[]),hit=0,gm=marks,zoom=c['zoom'],tight=.8,snd=[],mat=1,name=c['name'],orb=c.get('orb',0),ot=c.get('ot',[0,1]),th=np.full(n,y0).round(4).tolist(),c=cc[:,[0,2]].round(4).ravel().tolist(),f=[])
    for w in (0,1):
        Q=(Ro.from_matrix(Y)*Ro.from_quat(rots(X[:,w]).reshape(-1,4))).as_quat().reshape(n,22,4)
        for f in range(1,n): m=(Q[f]*Q[f-1]).sum(1)<0; Q[f][m]*=-1
        Q=gf(Q,1.6,axis=0,mode='nearest'); Q/=np.linalg.norm(Q,axis=-1,keepdims=True); j=(X[:,w]-cc[:,None])@Y.T
        if w==0 and 'mix' in c: Q=mix(c['mix'],Q,j,(X[:,1]-cc[:,None])@Y.T)
        R['f'].append(dict(q=Q.round(4).ravel().tolist(),p=((j[:,8]+j[:,9])/2+[0,.04,0]).round(4).ravel().tolist(),j=[]))
    v=(X[:,1]-X[:,0]).mean(1); print('  標記',marks,round(n/60,2),'秒 雙方方向(度)',np.degrees(np.arctan2(v[::40,2],v[::40,0])).round().tolist())
    out['takes'][k]=R
json.dump(out,open('/tmp/m/site/grap.json','w'),separators=(',',':'))
