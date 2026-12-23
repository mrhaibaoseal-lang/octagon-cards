# 真正的前踢：膝先朝對手抬、小腿不從側面掃過來
from sm import *; import os,glob,json
from multiprocessing import Pool
from scipy.ndimage import gaussian_filter1d as gf
from find5 import segd,ang
def f(i):
    try: R=two(i)
    except Exception: return []
    m=min(len(R[0][1]),len(R[1][1])); out=[]
    if m<70: return []
    for w in(0,1):
        P,Q=R[w][1][:m],R[1-w][1][:m]
        fl=np.percentile(np.r_[P[:,[7,8],1].ravel(),Q[:,[7,8],1].ravel()],3)-.08
        d=gf((Q[:,0]-P[:,0])*[1,0,1],3,axis=0); gap=np.linalg.norm(d,axis=1); d/=np.maximum(gap,.05)[:,None]; r=np.cross(d,[0,1,0])
        if gap.min()>1.5: continue
        for s in(0,1):
            hp,kn,an,to=P[:,1+s],P[:,4+s],P[:,7+s],P[:,10+s]; ho=an+(an-kn)*.1; ext=((an-P[:,0])*d).sum(1)
            db=segd(an,Q[:,0],Q[:,9])
            for c in range(22,m-22):
                if ext[c]<ext[c-14:c+15].max()-1e-9 or ext[c]<.6 or an[c,1]-fl<.75: continue
                z=slice(c-18,c+1); air=an[z,1]-fl>.3
                if air.sum()<5: continue
                L=np.linalg.norm(an-kn,axis=1); T=np.linalg.norm(kn-hp,axis=1)
                sl=(np.abs(((an-kn)*r).sum(1))/L)[z][air].max(); tl=(np.abs(((kn-hp)*r).sum(1))/T)[z][air].max()
                ka=ang(hp,kn,an)[z][air].min(); kh=(kn[z,1]-fl).max(); v=(ext[c-6]-ext[c])/-.1
                sup=P[c-8:c+8,8-s,1].min()-np.percentile(P[:,8-s,1],5); j=P[c-10:c+10,8-s,1].max()-fl-.08
                out.append((round(float(sl+tl),2),i,w,'LR'[s],round(c/60,2),'v%.1f'%v,'h%.2f'%(an[c,1]-fl),'db%.2f'%db[c],'ka%d'%ka,'kh%.2f'%kh,'j%.2f'%j,'gap%.2f'%gap[c],'n%.0f'%(m/60)))
    return out
if __name__=='__main__':
    I=[os.path.basename(x)[:-4] for x in glob.glob('/tmp/w/dl/m/*.pkl')]
    I=[i for i in I if i.isdigit() and 500<=int(i)<=2000]
    with Pool(4) as p: A=[x for r in p.imap_unordered(f,I,8) for x in r]
    g=lambda x,k:float(x[k].lstrip('vhdbkajgpn'))
    A=[x for x in A if x[0]<1.0 and g(x,5)>1.5 and g(x,7)<.6 and g(x,10)<.14 and g(x,8)<115]; A.sort(key=lambda x:x[0]+g(x,7)-.12*g(x,5))
    for x in A[:50]: print(*x,'|',open(f'/tmp/w/dl/an/annots/{x[1]}.txt').readline()[:80].strip())
