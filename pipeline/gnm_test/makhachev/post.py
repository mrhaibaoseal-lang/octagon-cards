# usage: post.py base|cari  -> add the neck unfold correction and keep a pre-skull copy
import sys,numpy as np
k=sys.argv[1]; c=dict(np.load(k+'.npz')); d=np.load('delta.npy')
for n in c:
    if (k=='base' and n=='v') or (k=='cari' and n.startswith('v')): c[n]=c[n]+d
np.savez(k+'_fit.npz',**c)
