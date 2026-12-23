from sm import *; import os,json,glob
from multiprocessing import Pool
from scipy.ndimage import gaussian_filter1d as gf
def segd(p,a,b):
    ab=b-a; t=np.clip(((p-a)*ab).sum(1)/((ab*ab).sum(1)+1e-9),0,1); return np.linalg.norm(p-(a+ab*t[:,None]),axis=1)
def ang(a,b,c):
    u=a-b; v=c-b; return np.degrees(np.arccos(np.clip((u*v).sum(1)/np.linalg.norm(u,axis=1)/np.linalg.norm(v,axis=1),-1,1)))
def f(i):
    try: R=two(i)
    except Exception: return []
    out=[]
    m=min(len(R[0][1]),len(R[1][1]))
    if m<70: return []
    for w in(0,1):
        P,Q=R[w][1][:m],R[1-w][1][:m]; G,H=R[w][0][:m],R[1-w][0][:m]
        fl=np.percentile(np.r_[P[:,[7,8],1].ravel(),Q[:,[7,8],1].ravel()],3)-.08
        d=gf((Q[:,0]-P[:,0])*[1,0,1],3,axis=0); gap=np.linalg.norm(d,axis=1); d/=np.maximum(gap,.05)[:,None]; r=np.cross(d,[0,1,0])
        if gap.min()>1.4: continue
        head=Q[:,15]+np.einsum('nij,j->ni',H[:,15],np.array([0,.07,.03])); mh=P[:,15]+np.einsum('nij,j->ni',G[:,15],np.array([0,.07,.03]))
        guard=np.minimum(np.linalg.norm(P[:,20]-mh,axis=1),9)
        gr={0:gf(np.linalg.norm(P[:,20]-mh,axis=1),4),1:gf(np.linalg.norm(P[:,21]-mh,axis=1),4)}
        tor=segd(np.zeros((m,3)),Q[:,0],Q[:,9])
        def T(p): return segd(p,Q[:,0],Q[:,9]),np.linalg.norm(p-head,axis=1)
        def add(k,s,pt,sp,mask,score):
            for c in range(20,m-22):
                if not mask[c]: continue
                if score[c]<score[max(0,c-20):c+21].max()-1e-9: continue
                db,dh=T(pt); 
                out.append(dict(k=k,i=i,w=w,s='LR'[s],t=round(c/60,2),sc=round(float(score[c]),2),v=round(float(sp[max(0,c-8):c+3].max()),1),h=round(float(pt[c,1]-fl),2),db=round(float(db[c]),2),dh=round(float(dh[c]),2),gap=round(float(gap[c]),2),g=round(float(gr[1-s][c-15:c+5].mean()),2),oh=round(float(head[c,1]-fl),2),n=round(m/60,1)))
        for s in(0,1):
            sh,el,wr=P[:,16+s],P[:,18+s],P[:,20+s]; hand=wr+(wr-el)*.35; hp,kn,an,to=P[:,1+s],P[:,4+s],P[:,7+s],P[:,10+s]
            V=lambda p:np.gradient(gf(p-P[:,0],1,axis=0),axis=0)*60
            vh=V(hand); sh_=np.linalg.norm(vh,axis=1); ea=ang(sh,el,wr); u=vh/np.maximum(sh_,.1)[:,None]
            lag=lambda x,k=4:np.r_[[x[0]]*k,x[:-k]]
            sp=np.maximum(sh_,lag(sh_)); lat=np.abs((u*r).sum(1)); up=u[:,1]; fw=(u*d).sum(1)
            db,dh=T(hand); near=np.minimum(db-.13,dh-.11)
            # 勾拳
            sc=sp*.35-np.maximum(near,0)*6+lat*2-np.abs(ea-95)/45; add('hook',s,hand,sp,(sp>5)&(near<.18)&(ea<130)&(ea>55)&(lat>.65)&(up<.55)&(hand[:,1]-fl>1.1),sc)
            rise=hand[:,1]-np.array([hand[max(0,c-15):c+1,1].min() for c in range(m)])
            sc=sp*.35-np.maximum(near,0)*6+up*2+rise*2-np.abs(ea-85)/45; add('upper',s,hand,sp,(sp>4)&(near<.2)&(ea<125)&(up>.6)&(rise>.22)&(hand[:,1]-fl>1.),sc)
            ve=V(el); se=np.linalg.norm(ve,axis=1); se=np.maximum(se,lag(se)); db,dh=T(el); near=np.minimum(db-.15,dh-.12)
            sc=se*.6-np.maximum(near,0)*7-ea/60; add('elbow',s,el,se,(se>2.8)&(near<.25)&(ea<85)&(el[:,1]-fl>1.15),sc)
            vk=V(kn); sk=np.linalg.norm(vk,axis=1); sk=np.maximum(sk,lag(sk,6)); db,dh=T(kn); ka=ang(hp,kn,an); near=np.minimum(db-.13,dh-.12)
            sc=sk*.4-np.maximum(near,0)*6+(kn[:,1]-fl)*2-ka/90; add('knee',s,kn,sk,(sk>2.5)&(near<.25)&(kn[:,1]-fl>.72)&(ka<115),sc)
            tip=(an+to)/2; vf=V(tip); sf=np.linalg.norm(vf,axis=1); uf=vf/np.maximum(sf,.1)[:,None]; fk=np.maximum((uf*d).sum(1),lag((uf*d).sum(1),3)); sd=np.abs((uf*r).sum(1)); sf=np.maximum(sf,lag(sf,6)); db,dh=T(tip)
            leg=an-hp; Ld=(leg*d).sum(1)/np.linalg.norm(leg,axis=1); Ls=np.abs((leg*r).sum(1))/np.linalg.norm(leg,axis=1); rot=np.abs((np.cross(P[:,2]-P[:,1],[0,1,0])*d).sum(1))/.12
            sc=sf*.25-np.maximum(db-.13,0)*5+Ld*2-Ls*2+np.minimum(rot,1); add('teep',s,tip,sf,(sf>3.5)&(db<.36)&(tip[:,1]-fl>.75)&(tip[:,1]-fl<1.35)&(Ld>.6)&(Ls<.4),sc)
    return out
if __name__=='__main__':
    I=[os.path.basename(x)[:-4] for x in glob.glob('/tmp/w/dl/m/*.pkl')]
    with Pool(4) as p: A=[x for r in p.imap_unordered(f,I,8) for x in r]
    json.dump(A,open('/tmp/w/five.json','w')); T=lambda i:open(f'/tmp/w/dl/an/annots/{i}.txt').readline()[:90].strip()
    for k in('hook','upper','elbow','knee','teep'):
        L=sorted([x for x in A if x['k']==k],key=lambda x:-(x['sc']-3*max(0,x['g']-.3)))[:45] ; print('==',k,sum(x['k']==k for x in A))
        for x in L: print(*[x[c] for c in('i','w','s','t','sc','v','h','db','dh','gap','g','oh','n')],'|',T(x['i']))
