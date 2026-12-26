"""python3 arm.py 段 秒,秒：誰的哪段手腳外皮陷進對方身體多深（公分）、在對方哪根骨頭旁、該往哪推"""
import sys,os,collections
name=sys.argv[1]; TS=[float(x) for x in sys.argv[2].split(',')]
src=open('relax.py').read(); src=src[:src.index('SG=float')]; sys.argv=['relax.py',name,'0']; os.environ.pop('NEW',None); exec(src)
def inside(P,V,Nm,T):
    d,k=T.query(P,k=4); w=1/(d+.004); w/=w.sum(1,keepdims=True); nn=(Nm[k]*w[...,None]).sum(1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; s=(((P[:,None]-V[k])*w[...,None]).sum(1)*nn).sum(1); return -s,nn,k[:,0]
for t in TS:
    O=solve(RG,m.K,t); M=[RG[i].mesh(O[i]['p'],O[i]['R']) for i in(0,1)]; NN=[nrm(M[i],RG[i].F) for i in(0,1)]; T=[cKDTree(v) for v in M]
    for i in(0,1):
        j=1-i; d=RG[i].dom.astype(str)
        for b in('LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand','LeftUpLeg','RightUpLeg','LeftLeg','RightLeg'):
            q=np.where(np.char.startswith(d,b))[0][::4]
            if not len(q): continue
            s,nn,k=inside(M[i][q],M[j],NN[j],T[j]); x=s>.02
            if x.sum()<3: continue
            kk=np.where(x)[0]; print(f'{t:.2f}','紅藍'[i],b,'最深%.0f'%(s.max()*100),'佔%.0f%%'%(x.mean()*100),collections.Counter(RG[j].dom.astype(str)[k[kk]]).most_common(2),'推向',nn[s.argsort()[-10:]].mean(0).round(2).tolist())
