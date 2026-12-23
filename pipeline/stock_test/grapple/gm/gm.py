import re,numpy as np,collections
B={c:i for i,c in enumerate("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")}
J="LToe RToe LHeel RHeel LAnk RAnk LKnee RKnee LHip RHip LSho RSho LElb RElb LWri RWri LHand RHand LFin RFin Core Neck Head".split()
def load(p='/home/user/eelis/grapplemap/GrappleMap.txt'):
    ent=[];cur=[];data=[]
    for ln,l in enumerate(open(p).read().split('\n'),1):
        if l.startswith('    '): data.append(l.strip())
        elif l.strip():
            if data: ent.append((cur,data));cur=[];data=[]
            cur.append(l)
    ent.append((cur,data)); out=[]
    for h,d in ent:
        s=''.join(d); v=np.array([B[s[i]]*62+B[s[i+1]] for i in range(0,len(s),2)])/1000.
        a=v.reshape(-1,2,23,3); a[...,0]-=2; a[...,2]-=2
        out.append((h[0].replace('\\n',' '),' '.join(h[1:]),a))
    return out
MIR=[1,0,3,2,5,4,7,6,9,8,11,10,13,12,15,14,17,16,19,18,20,21,22]
def variants(p):  # yields (swap,mirror,pose)
    for s in (0,1):
        for m in (0,1):
            q=p[::-1] if s else p
            if m: q=q[:,MIR]*np.array([-1,1,1])
            yield s,m,q
def sig(q):
    x=q.reshape(46,3); return np.linalg.norm(x[:,None]-x[None],axis=-1)[np.triu_indices(46,1)]
