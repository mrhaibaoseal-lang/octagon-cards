"""第一批地面動作：GrappleMap 整串姿勢 → site/grap.json。python3 mgm.py [只做哪幾段]"""
import sys,json
_a=sys.argv; sys.argv=['x']; _s=open('/tmp/m/gm/gmexp.py').read(); exec(_s[:_s.index('# dt＝')]); sys.argv=_a
E=load()
exec(open('/tmp/m/mcfg.py').read())
out={'bones':N,'h0':.976,'takes':{}}
for k,c in TAKES.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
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
        R['f'].append(dict(q=Q.round(4).ravel().tolist(),p=((j[:,8]+j[:,9])/2+[0,.04,0]).round(4).ravel().tolist(),j=[]))
    v=(X[:,1]-X[:,0]).mean(1); print('  標記',marks,round(n/60,2),'秒 雙方方向(度)',np.degrees(np.arctan2(v[::40,2],v[::40,0])).round().tolist())
    out['takes'][k]=R
json.dump(out,open('/tmp/m/site/grap.json','w'),separators=(',',':'))
