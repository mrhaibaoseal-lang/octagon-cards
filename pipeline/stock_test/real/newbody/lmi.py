"""68 個臉部特徵點各對應頭模型哪個頂點：python lmi.py 代號 工作資料夾 → lmi_代號.npy"""
import sys; s=open('/tmp/bodies/newhead.py').read().split("X=np.c_")[0]; exec(s)
P0=oS if 0 else nS; X=nS['POSITION'][i].astype(float); lm=np.load(sys.argv[2]+'/base.npz')['lm']
d,j=cKDTree(X).query(lm); print(K,'最遠 mm',(d*1000).max().round(1),(d*1000)[[8,30,33,36,39,42,45,48,51,54]].round(1),len(X)); np.save(H+f'lmi_{K}.npy',j); np.save(H+f'xg_{K}.npy',X)
