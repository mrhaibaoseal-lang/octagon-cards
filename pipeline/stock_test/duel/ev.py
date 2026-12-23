from sm import *; import sys
# 用拳的前端（腕＋手長 9cm）量打中：到頭、到胸腹
def ev(i,t0,t1):
    R=two(i); out=[]; n=len(R[0][1])
    for w in(0,1):
        (G,P),(GQ,Q)=R[w],R[1-w]
        for h,e in((20,18),(21,19)):
            f=P[:,h]-P[:,e]; f/=np.linalg.norm(f,axis=1)[:,None]; tip=P[:,h]+f*.09; ext=np.linalg.norm(P[:,h]-P[:,h-4],axis=1)
            hd=Q[:,15]+GQ[:,15]@[0,.06,.03]; v=np.r_[0,np.linalg.norm(np.diff(tip-P[:,9],axis=0),axis=1)]*60
            for a in range(int(t0*60),min(n-2,int(t1*60))):
                if ext[a]>=ext[max(0,a-14):a+15].max() and ext[a]>.42:
                    fw=(Q[a,9]-P[a,9])*[1,0,1]; fw/=np.linalg.norm(fw)
                    if f[a]@fw>.45:
                        hv=np.linalg.norm(np.diff(Q[a-3:a+16,15],axis=0),axis=1).max()*60
                        out.append((round(a/60,2),'紅藍'[w],'左右'[h-20],'頭%.2f'%np.linalg.norm(tip[a]-hd[a]),'胸%.2f'%np.linalg.norm(tip[a]-Q[a,9]),'速%.1f'%v[a-14:a+1].max(),'伸%.2f'%ext[a],'頭速%.1f'%hv,'拳高%.2f 頭高%.2f'%(tip[a,1],hd[a,1])))
    return sorted(out),R
for s in sys.argv[1:]:
    i,a,b=s.split(':'); o,R=ev(i,float(a),float(b)); print('==',i); [print(*x) for x in o]
    J=[(np.linalg.norm(np.diff(X,2,axis=0),axis=2).max(1)) for _,X in R]; print('抖動最大的時刻',[ [round(float(t)/60,2) for t in np.argsort(-j)[:6]] for j in J],[j[int(float(a)*60):int(float(b)*60)].max().round(3) for j in J])
    print('骨長/腿長',[round(float(X[0,[1,4],1].mean()),2) for _,X in R])
