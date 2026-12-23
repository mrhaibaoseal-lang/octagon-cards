import numpy as np,glob
P=[]
for f in glob.glob('d_*_mma4.npz'):
    z=np.load(f)
    for w in '01':
        V=z[w+'_vertices']; i=V[:,:,2].argmin(1); P.append(V[np.arange(len(V)),i])
P=np.concatenate(P); A=np.c_[P[:,:2],np.ones(len(P))]; w=np.ones(len(P))
for _ in range(30):
    c=np.linalg.lstsq(A*w[:,None],P[:,2]*w,rcond=None)[0]; r=P[:,2]-A@c; w=np.where(abs(r)<.03,1,.03/np.maximum(abs(r),1e-6))**.5
print(c,'傾斜角',np.degrees(np.arctan(np.hypot(*c[:2]))),'殘差 5/50/95',np.percentile(r,[5,50,95]).round(3)); np.save('plane.npy',c)
