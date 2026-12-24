"""量照片姿勢有沒有擰：python posecheck.py 代號（先跑 fitpose、refit_head）。站著拍照的人胸對骨盆扭轉應在 10 度內、頭對胸 35 度內，超過是標記點逼出來的，不要交"""
import sys,json; K=sys.argv[1]; import fitpose as fp; from fitpose import *
def meas(R,t,lab):
    J=np.einsum('bij,bj->bi',R,G.J)+t; j=lambda n:J[G.ix[n]]; yaw=lambda M:np.degrees(np.arctan2(M[0,2],M[2,2])); r=lambda n:R[G.ix[n]]
    e=Ro.from_matrix(r('Hips').T@r('Spine2')).as_euler('YXZ',degrees=True); h=Ro.from_matrix(r('Spine2').T@r('Head')).as_euler('YXZ',degrees=True)
    s=j('LeftArm')-j('RightArm'); print(K,lab,'骨盆朝向 %.0f 胸朝向 %.0f 頭朝向 %.0f'%(yaw(r('Hips')),yaw(r('Spine2')),yaw(r('Head'))),'| 胸對骨盆 扭轉/前後彎/側彎 %.0f/%.0f/%.0f'%tuple(e),'| 頭對胸 %.0f/%.0f/%.0f'%tuple(h),'| 兩肩高差 %.1f cm 肩寬 %.1f cm 半寬 左%.1f 右%.1f'%(s[1]*100,np.linalg.norm(s)*100,*[np.linalg.norm(j(q+'Arm')-j('Neck'))*100 for q in('Left','Right')]),'| 骨盆側傾 %.0f'%np.degrees(np.arcsin(r('Hips')[1,0])))
x=np.load(H+f'pose_{K}.npz')['x']; rot,rt=un(x); meas(*G.fk({**G.fist,**rot},rt),'照片姿勢'); z=G.fk(G.fist,np.zeros(3)); meas(*z,'中性')
R,t=G.fk({**G.fist,**rot},rt); g=lambda a,b:np.degrees(np.linalg.norm(Ro.from_matrix(R[G.ix[a]].T@R[G.ix[b]]).as_rotvec())); u,v=g('Hips','Spine2'),g('Spine2','Head'); bad=u>10 or v>35; print(K,'✗ 擰到了' if bad else '✓',round(u),round(v)); sys.exit(bad)
