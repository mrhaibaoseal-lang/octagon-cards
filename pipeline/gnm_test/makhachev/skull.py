# his own skull proportions, average-head roundness; face and ears stay as fitted
import numpy as np
from gnm.shape import gnm_numpy as G
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD)
b=dict(np.load('base_fit.npz')); v,lm,ears=b['v'],b['lm'],b['ears']>.5
mean=np.asarray(g(),float); skin=np.asarray(g.vertex_group_mask('skin_exterior'))>.5
ss=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
ez=v[ears,2].mean(); ey0,ey1=v[ears,1].min(),v[ears,1].max()
y,z=v[:,1],v[:,2]
top=ss(lm[24,1]+.008,lm[24,1]+.045,y); back=ss(ez,ez-.035,z)*ss(ey0-.01,ey0+.03,y)
w=np.maximum(top,back)*skin*~ears
cr=(w>.9)
fit=np.zeros_like(mean)
for i in range(3):
    A=np.c_[mean[cr,i],np.ones(cr.sum())]; s=np.linalg.lstsq(A,v[cr,i],rcond=None)[0]; fit[:,i]=mean[:,i]*s[0]+s[1]; print('axis',i,'scale',s[0].round(3),'offset mm',(s[1]*1e3).round(1))
delta=(fit-v)*(w*.75)[:,None]
print('ears y',ey0.round(3),ey1.round(3),'z',ez.round(3),'brow y',lm[24,1].round(3),'top',v[skin,1].max().round(3),'back',v[skin&(v[:,1]>ey0),2].min().round(3),'moved mm max',(np.linalg.norm(delta,axis=1).max()*1e3).round(1))
np.save('delta_skull.npy',delta)
b['v']=v+delta; np.savez('base.npz',**b)
c=dict(np.load('cari_fit.npz'))
for k in c:
    if k.startswith('v'): c[k]=c[k]+delta
np.savez('cari.npz',**c)
np.savez('/tmp/t/sk.npz',tri=g.triangles,a=v-[0,.27,0],b=b['v']-[0,.27,0])
