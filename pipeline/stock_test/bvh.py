import numpy as np,re
def load(fn):
    L=open(fn,errors='ignore').read().replace('\r','').split('\n'); J=[];st=[];i=0
    while not L[i].startswith('MOTION'):
        t=L[i].split()
        if t and t[0] in('ROOT','JOINT'): J.append(dict(n=t[1],p=st[-1] if st else -1,ch=[])); cur=len(J)-1
        elif t and t[0]=='End': J.append(dict(n=J[cur]['n']+'_End',p=cur,ch=[])); cur=len(J)-1
        elif t and t[0]=='{': st.append(cur)
        elif t and t[0]=='}': st.pop(); cur=st[-1] if st else 0
        elif t and t[0]=='OFFSET': J[cur]['o']=np.array(list(map(float,t[1:4])))
        elif t and t[0]=='CHANNELS': J[cur]['ch']=t[2:]
        i+=1
    n=int(L[i+1].split()[1]); M=np.array([list(map(float,l.split())) for l in L[i+3:i+3+n]]); return J,M
def rot(a,ax):
    c,s=np.cos(a),np.sin(a); R=np.zeros((len(a),3,3)); i,j=[(1,2),(2,0),(0,1)][ax]; R[:,ax,ax]=1; R[:,i,i]=c; R[:,j,j]=c; R[:,i,j]=-s; R[:,j,i]=s; return R
def fk(J,M):
    """回傳全域旋轉 G[名]、位置 X[名]"""
    k=0;G=[];X=[]
    for j in J:
        R=np.tile(np.eye(3),(len(M),1,1)); T=np.tile(j['o'],(len(M),1))
        for c in j['ch']:
            v=M[:,k]; k+=1
            if 'position' in c: T[:,'XYZ'.index(c[0])]=v+(0 if j['p']<0 else 0)
            else: R=R@rot(np.radians(v),'XYZ'.index(c[0]))
        if j['p']<0: G.append(R); X.append(T)
        else: p=j['p']; X.append(X[p]+np.einsum('nij,nj->ni',G[p],T)); G.append(G[p]@R)
    return {j['n']:g for j,g in zip(J,G)},{j['n']:x for j,x in zip(J,X)}
