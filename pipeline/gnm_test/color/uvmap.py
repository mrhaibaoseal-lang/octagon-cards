# 每個貼圖像素對應到網格上哪個點；再到各張照片量顏色（只拿來定眉毛／鬍子／髮線的範圍）
import numpy as np
from gnm.shape import gnm_numpy as G, gnm_landmarks as L
from PIL import Image, ImageDraw
g=G.GNM.from_remote(version=G.GNMMajorVersion.V4,variant=G.GNMVariant.HEAD); print(g.vertex_group_names)
m=np.load('mesh.npz'); T=np.asarray(g.triangles); ti=np.asarray(g.triangle_udim_tiles); uv=np.asarray(g.triangle_uvs_udim)
sk=ti==1001; T=T[sk]; uv=uv[sk]; print('skin tris',len(T),uv.min((0,1)),uv.max((0,1)))
S=2048; idx=np.full((S,S),-1,np.int32); im=Image.new('I',(S,S),0); dr=ImageDraw.Draw(im)
px=np.stack([uv[...,0]*S-.5,(1-uv[...,1])*S-.5],-1)
for k,p in enumerate(px): dr.polygon([tuple(q) for q in p],fill=k+1,outline=k+1)
idx=np.array(im)-1; ys,xs=np.where(idx>=0); k=idx[ys,xs]; a,b,c=px[k,0],px[k,1],px[k,2]; q=np.c_[xs,ys]
d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]); d[abs(d)<1e-9]=1e-9
w1=((q[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(q[:,1]-a[:,1]))/d; w2=((b[:,0]-a[:,0])*(q[:,1]-a[:,1])-(q[:,0]-a[:,0])*(b[:,1]-a[:,1]))/d
W=np.clip(np.stack([1-w1-w2,w1,w2],1),0,1); W/=W.sum(1,keepdims=True)
np.savez('uv.npz',ys=ys,xs=xs,tri=T[k],W=W.astype(np.float32),T=T,uv=uv)
def at(v): return (v[T[k]]*W[...,None]).sum(1)
from scipy.ndimage import map_coordinates
import scipy.spatial as sp
def nrm(v,F): 
    n=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); o=np.zeros_like(v); [np.add.at(o,F[:,i],n) for i in range(3)]; return o/np.linalg.norm(o,axis=1,keepdims=True).clip(1e-12)
f=5760; out=[]
for i in range(6):
    v=m[f'c{i}'].astype(float); n=nrm(v,np.asarray(g.triangles)); P=at(v); N=at(n); N/=np.linalg.norm(N,axis=1,keepdims=True); vd=P/np.linalg.norm(P,axis=1,keepdims=True); fc=-(N*vd).sum(1)
    x=f*P[:,0]/P[:,2]+384; y=f*P[:,1]/P[:,2]+480
    # 深度測試
    gx=(x/4).astype(int).clip(0,191); gy=(y/4).astype(int).clip(0,239); zb=np.full((240,192),9.); np.minimum.at(zb,(gy,gx),P[:,2]); vis=(P[:,2]<zb[gy,gx]+.012)&(fc>.15)&(x>0)&(x<767)&(y>0)&(y<959)
    A=np.array(Image.open(f'set/{i}.png').convert('RGB'))/255.; C=np.stack([map_coordinates(A[...,c],[y,x],order=1,mode='nearest') for c in range(3)],1); out.append(np.c_[C,np.where(vis,fc,0)])
O=np.stack(out).astype(np.float32); np.save('samp.npy',O)
s=Image.new('RGB',(1024*3,2048))
for i in range(6):
    z=np.zeros((S,S,3),np.uint8); z[ys,xs]=(O[i,:,:3]*(O[i,:,3:]>0)*255).astype(np.uint8); s.paste(Image.fromarray(z).resize((1024,1024)),(i%3*1024,i//3*1024))
s.save('uvsamp.jpg'); lm=[l.split() for l in open('/home/user/google/gnm/gnm/shape/data/landmarks/head_sparse_68.txt')]; print(lm[:4],len(lm))
