# 正面直膝：膝蓋從中線頂進肚子，大腿、小腿一路不碰到對方的手臂
import json; from sm import *; from multiprocessing import Pool
def sg(a,b,c,d,k=7):
    u=np.linspace(0,1,k)[:,None]; x=a+(b-a)*u; y=c+(d-c)*u; return np.linalg.norm(x[:,None]-y[None],axis=2).min()
def one(x):
    R=two(x['i']); w=x['w']; s=0 if x['s']=='L' else 1; (G,P),(H,Q)=R[w],R[1-w]; t=round(x['t']*60); m=min(len(P),len(Q))
    if t<75 or t>m-50: return None
    d=(Q[t,0]-P[t,0])*[1,0,1]; d/=np.linalg.norm(d); r=np.cross(d,[0,1,0]); kn,an,hp=P[:,4+s],P[:,7+s],P[:,1+s]
    c=Q[t,[0,6,9]].mean(0); lat=abs((kn[t]-c)@r); fl=abs((an[t]-kn[t])@r); far=min(sg(p,q,Q[f,a],Q[f,b]) for f in range(t-9,min(m,t+16),3) for p,q in((hp[f],kn[f]),(kn[f],an[f])) for a,b in((16,18),(18,20),(17,19),(19,21)))
    fw=lambda G,s_:(G[t,9]@[0,0,1.])@d*s_; dp=sg(kn[t],kn[t],Q[t,0],Q[t,9]); hh=np.linalg.norm(P[t,15]-Q[t,15])
    arms=min(sg(P[f,a],P[f,b],Q[f,p],Q[f,q]) for f in range(t-9,min(m,t+16),4) for a,b in((16,18),(18,20),(17,19),(19,21)) for p,q in((16,18),(18,20),(17,19),(19,21),(9,12)))
    x.update(lat=round(float(lat),2),fl=round(float(fl),2),far=round(float(far),2),fa=round(float(fw(G,1)),2),fb=round(float(fw(H,-1)),2),dp=round(float(dp),2),hh=round(float(hh),2),arms=round(float(arms),2))
    x['s2']=x['v']*.25-lat*5-fl*3+min(far,.16)*14+min(arms,.12)*8-max(dp-.18,0)*6+min(x['fa'],.8)+min(x['fb'],.8)+x['h']+min(hh,.35)*3
    return x
A=[x for x in json.load(open('/tmp/w/five.json')) if x['k']=='knee' and x['v']>3 and x['oh']>1.25]
with Pool(4) as p: B=[x for x in p.imap_unordered(one,A,4) if x]
B=[x for x in B if x['fa']>.4 and x['fb']>.4]; B.sort(key=lambda x:-x['s2']); json.dump(B,open('/tmp/w/knee2.json','w'))
T=lambda i:open(f'/tmp/w/dl/an/annots/{i}.txt').readline()[:100].strip()
print(len(A),len(B)); seen={}
O=[]
for x in B:
    if seen.get(x['i'],0)>1: continue
    seen[x['i']]=seen.get(x['i'],0)+1; O.append(x)
    if len(O)<=26: print(*[f'{c}={x[c]}' for c in('i','w','s','t','v','h','lat','fl','far','arms','dp','hh','fa','fb')],round(x['s2'],2),'|',T(x['i']))
open('/tmp/w/k2.txt','w').write(' '.join(f"{x['i']}:{x['w']}{x['s']}@{x['t']}" for x in O[:12]))
