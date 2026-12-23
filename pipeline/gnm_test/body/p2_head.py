# 頭照新的站姿與光重畫一次：python p2_head.py <L|R>
import sys,json,numpy as np
SIDE=sys.argv[1]; from bw_light import setup
_,K0,C0=setup(SIDE); H=np.array(json.load(open("bw/out/pose.json"))["head"]); hd_=lambda d:(lambda b:np.array([b[0],b[2],-b[1]]))(H.T@d); KH_,CH_=hd_(K0),hd_(C0)   # 世界 → 頭的靜止方向 → GNM 座標
s=open('e1_bold.py').read(); a='KEY=np.array([-.55,.66,.52]); KEY/=np.linalg.norm(KEY); COOL=np.array([.92,.10,-.15]); COOL/=np.linalg.norm(COOL)'; assert a in s
s=s.replace(a,'KEY=KH_; COOL=CH_').replace("'site2/Bold_col.webp'","'site3/b_Head'+SIDE+'.webp'"); s=s[:s.index("rest=src_[")]
s=s.replace('val*=.42+.58*ss(.15,.85,aoT); cool','val*=.42+.58*ss(.15,.85,aoT); val=.07+.93*val+.13*np.clip(hair,0,1)*ss(lm[30,1],lm[57,1],p1[:,1]); cool'); assert '.13*np.clip(hair' in s
exec(s); print('head',SIDE,KEY.round(2),COOL.round(2))
