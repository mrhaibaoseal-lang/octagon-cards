import numpy as np,sys
def fac(J): # 身體朝向（xy）
    l=J[:,16]-J[:,17]; f=np.cross(l,[0,0,1.]); f=f[:,:2]; return -f/np.linalg.norm(f,axis=1,keepdims=True)
for a in sys.argv[1:]:
    k,s,e,st=a.split(':'); z=np.load(f'd_{k}.npz'); s,e,st=int(s),int(e),int(st); A,B=[z[w+'_joints'][s:e:st,:24].astype(float) for w in '01']
    fa,fb=fac(A),fac(B); # 確認朝向正負：腳尖
    for J,f in((A,fa),(B,fb)):
        t=((J[:,10]-J[:,7])+(J[:,11]-J[:,8]))[:,:2]
        if (t*f).sum(1).mean()<0: f*=-1
    v=(B[:,0]-A[:,0])[:,:2]; d=np.linalg.norm(v,axis=1); ang=np.degrees(np.unwrap(np.arctan2(v[:,1],v[:,0]))); r=lambda f,v:np.degrees(np.arccos(np.clip((f*v).sum(1)/np.linalg.norm(v,axis=1),-1,1))).round().astype(int).tolist()
    print('\n',a,'\n 距離',d.round(2).tolist(),'\n 兩人連線角',(ang-ang[0]).round().astype(int).tolist(),'\n 紅偏離對手',r(fa,v),'\n 藍偏離對手',r(fb,-v),'\n 紅位移',[(x*100).round().astype(int).tolist() for x in (A[:,0]-A[0,0])[::2,:2]],'\n 藍位移',[(x*100).round().astype(int).tolist() for x in (B[:,0]-B[0,0])[::2,:2]])
