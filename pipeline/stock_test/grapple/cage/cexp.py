"""籠邊：Harmony4D 雙人片段 → 兩人固定在畫面座標，籠面在 x=W。輸出格式與 gexp.py 相同。python3 cexp.py"""
import json,numpy as np
from gexp import seg,join,N,Ro,gf
def join_turn(A,B,D):
    """轉身用的接法：先把每個人的朝向分開處理，整個人一起轉；直接逐骨頭內插會有骨頭往反方向轉，腰會扭成麻花"""
    from gexp import xf
    hd=lambda q:np.unwrap(np.arctan2(*Ro.from_quat(q[:,0]).apply([0,0,1])[:,[0,2]].T)); pa=np.concatenate([J[-1] for _,J in A]); pb=np.concatenate([J[0] for _,J in B]); x=pb-pb.mean(0); y=pa-pa.mean(0)
    a=np.arctan2((x[:,2]*y[:,0]-x[:,0]*y[:,2]).sum(),(x[:,0]*y[:,0]+x[:,2]*y[:,2]).sum()); t=pa.mean(0)-Ro.from_euler('y',a).as_matrix()@pb.mean(0); t[1]=0; B=xf(B,a,t); out=[]; n=len(B[0][1]); u=np.clip(np.arange(1,n)/60/D,0,1); w=1-u**3*(u*(6*u-15)+10)
    for (qa,Ja),(qb,Jb) in zip(A,B):
        ya=hd(qa)[-1]; yb=hd(qb); dy=(ya-yb[0]+np.pi)%(2*np.pi)-np.pi; print('整個人轉',round(np.degrees(dy)))
        ra=Ro.from_euler('y',-ya)*Ro.from_quat(qa[-1]); rb=Ro.from_euler('y',-yb[0])*Ro.from_quat(qb[0]); dq=(ra*rb.inv()).as_rotvec(); Q=[]; J=[]; la=(Ja[-1]-Ja[-1][0]*[1,0,1])@Ro.from_euler('y',-ya).as_matrix().T; lb=(Jb[0]-Jb[0][0]*[1,0,1])@Ro.from_euler('y',-yb[0]).as_matrix().T; d0=(Ja[-1][0]-Jb[0][0])*[1,0,1]; va=(Ja[-1][0]-Ja[-4][0])/3; vb=(Jb[3][0]-Jb[0][0])/3
        for i in range(1,n):
            Y=Ro.from_euler('y',yb[i]+dy*w[i-1]); q=Ro.from_euler('y',-yb[i])*Ro.from_quat(qb[i]); Q.append((Y*Ro.from_rotvec(dq*w[i-1])*q).as_quat()); c=Jb[i][0]*[1,0,1]
            l=(Jb[i]-c)@Ro.from_euler('y',-yb[i]).as_matrix().T+(la-lb)*w[i-1]; J.append(l@Y.as_matrix().T+c+d0*w[i-1]+(va-vb)*[1,0,1]*i*np.exp(-i/6)*.8)
        out.append((np.concatenate([qa,Q]),np.concatenate([Ja,J])))
    return out
W=.45; f60=lambda s:int(round(s*60))
def off(S,w,keys):
    """把 w 沿兩人連線拉近（公尺），keys＝[(秒,量)]"""
    n=len(S[0][1]); a,b=S[w][1][:,0],S[1-w][1][:,0]; d=(b-a)*[1,0,1]; L=np.linalg.norm(d,axis=1,keepdims=True); u=gf(d/L,10,axis=0,mode='nearest'); m=gf(np.interp(np.arange(n)/60,*zip(*keys)),6,mode='nearest'); S=list(S); S[w]=(S[w][0],S[w][1]+(u*m[:,None])[:,None]); return S
# src：(片段,起,迄,藍方離地格)；swap：原片的藍變成我們的紅；pin：(起秒,迄秒,誰貼籠)；yaw：(秒,兩人連線的角度，0＝藍在籠子那邊，180＝紅在籠子那邊)
TAKES={
 'press':dict(src=[('001_mma4',108,124,()),('014_mma4',97,140,())],D=[.45],swap=1,pin=[(.72,9,1)],yaw=[(0,0),(9,0)],x0=[(0,-.75),(.72,0)]),
 'knee':dict(src=[('013_mma4',54,101,())],D=[],swap=1,pin=[(0,9,1)],yaw=[(0,0),(9,0)]),
 'throw':dict(src=[('014_mma4',134,186,())],D=[],swap=1,pin=[(0,1.25,1)],yaw=[(0,0),(1.0,0),(1.3,None)],air=[(168,181)]),
 'turn':dict(src=[('001_mma4',78,122,())],D=[],swap=1,pin=[(0,.55,1),(1.62,9,0)],yaw=[(0,0),(.35,0),(.6,None),(1.45,None),(1.75,180),(9,180)]),
 # 靠籠起身：GrappleMap 1930（蹲低撐腳）→ 1774（抱著一起站起來）→ 真人貼籠纏抱
 'rise':dict(gm=dict(es=[(1930,0,7),(1774,0,7)],dt=[[.30,.22,.17,.17,.20,.20],[.20,.15,.11,.10,.11,.13]],hold=[.30,.12],p0=.25),src=[None,('014_mma4',100,126,())],D=[.95],swap=0,sw1=1,pin=[(0,9,1)],yaw=[(0,0),(9,0)]),
}
if __name__=='__main__':
    out={'bones':N,'h0':.976,'takes':{}}
    for k,c in TAKES.items():
        s0=c['src'][0] or ('',0); air=[]
        if 'air' in c: a,b=c['air'][0]; air=range(a,b+1)
        def S_(s):
            if s is None:
                from cgm import gmseg; return gmseg(**c['gm'])
            r=seg(s[0],s[1],s[2]) if not(air and c['swap']) else seg_sw(s,air); return r[::-1] if c['swap'] else r
        def seg_sw(s,air):
            # seg 只會讓第二個人離地；被摔的是第一個人，所以貼地修正改用離地前後內插
            import gexp; z=np.load; o=np.load
            class Z(dict): pass
            src=np.load(f'd_{s[0]}.npz'); d={('1' if q[0]=='0' else '0')+q[1:]:src[q] for q in src.files if q[0] in '01'}; gexp.np=type('M',(),{**{a:getattr(np,a) for a in dir(np) if not a.startswith('__')},'load':staticmethod(lambda p:d)}); r=gexp.seg(s[0],s[1],s[2],air); gexp.np=np; return r[::-1]
        A=S_(c['src'][0])
        if 'pull' in c: A=off(A,*c['pull'])
        for s,D in zip(c['src'][1:],c['D']): A=(join_turn if c.get('sw1') else join)(A,S_(s)[::-1] if c.get('sw1') else S_(s),D)
        n=len(A[0][1]); t=np.arange(n)/60; a,b=A[0][1][:,0],A[1][1][:,0]; d=gf(b-a,6,axis=0,mode='nearest'); ph=np.degrees(gf(np.unwrap(np.arctan2(d[:,2],d[:,0])),6,mode='nearest'))
        sg=np.sign(ph[-1]-ph[0]) or 1; ks=[]; base=None
        # 角度修正量＝目標－原本；None＝不修正，沿用原本的轉動
        P=[(x,y) for x,y in c['yaw']]; cor=[]; near=lambda v,r:v+360*np.round((r-v)/360)
        last=None
        for x,y in P:
            i=min(n-1,f60(x)); 
            if y is None: cor.append((x,last)); continue
            v=y-ph[i]; v=near(v,last if last is not None else v); last=v; cor.append((x,v))
        if len(set(y for _,y in P))==1 and P[0][1] is not None: q=P[0][1]-ph
        else:
            q=np.interp(t,[x for x,_ in cor],[y for _,y in cor])
            for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]):
                if y0 is not None and y0==y1: m=(t>=x0)&(t<=x1); q[m]=near(y0-ph[m][0],q[m][0])+(ph[m][0]-ph[m])
        q=gf(q,9,mode='nearest'); R=Ro.from_euler('y',-np.radians(q)[:,None]).as_matrix()
        # 平移：貼籠的人背在籠面，其他時間保留原本的移動
        c0=gf((a+b)/2,8,axis=0,mode='nearest')*[1,0,1]; J=[np.einsum('nij,nkj->nki',R,j-c0[:,None]) for _,j in A]; X=np.zeros((n,3)); w=np.zeros(n); tx=np.zeros(n)
        for p0,p1,i in c['pin']: m=(t>=p0)&(t<=p1); w[m]=1; tx[m]=W-.15-J[i][m][:,[0,3,6,9]].max(1)[:,0]
        idx=np.where(w>0)[0]; X[:,0]=np.interp(np.arange(n),idx,tx[idx])
        if 'x0' in c: X[:,0]+=np.interp(t,*zip(*c['x0']))
        X[:,0]=gf(X[:,0],5,mode='nearest')
        if k=='throw': # 摔出去以後中心照原本走，只是用同一個轉角
            i1=idx[-1]; mv=np.einsum('nij,nj->ni',R,np.gradient(c0,axis=0)); mv[:i1]=0; X+=np.cumsum(mv,0)*.6
        T={'n':n,'marks':[0],'air':[],'hit':0,'snd':[],'wall':W,'pin':[[f60(p0),min(n-1,f60(p1)),i] for p0,p1,i in c['pin']],'th':[0]*n,'c':[0]*(2*n),'f':[]}
        if air: T['air']=[[f60((168-s0[1])/20),f60((181-s0[1])/20)]]
        for (Q,_),j in zip(A,J):
            G=(Ro.from_matrix(np.repeat(R,22,0))*Ro.from_quat(Q.reshape(-1,4))).as_quat().reshape(n,22,4)
            for f in range(1,n): m=(G[f]*G[f-1]).sum(1)<0; G[f][m]*=-1
            j=j+X[:,None]; T['f'].append({'q':G.round(4).ravel().tolist(),'p':j[:,0].round(4).ravel().tolist()})
        out['takes'][k]=T; l=[J[i][:,0]+X for i in(0,1)]; print(k,n,'格',round(n/60,2),'秒','紅 x',l[0][::12,0].round(2),'藍 x',l[1][::12,0].round(2),'藍 z',l[1][::12,2].round(2))
    json.dump(out,open('site/grap.json','w'),separators=(',',':'))
