# 頭照新的站姿與光重畫一次：python p2_head.py <L|R>
import sys,json,numpy as np
SIDE=sys.argv[1]; import os; HL_=json.load(open(os.environ['FIGHTER'])).get('hair_lift',.13) if os.environ.get('FIGHTER') else .13;   # 頭髮提亮多少
from bw_light import setup
_,K0,C0=setup(SIDE); H=np.array(json.load(open("bw/out/pose.json"))["head"]); hd_=lambda d:(lambda b:np.array([b[0],b[2],-b[1]]))(H.T@d); KH_,CH_=hd_(K0),hd_(C0)   # 世界 → 頭的靜止方向 → GNM 座標
HEAD_=os.environ.get('HEAD_SRC')   # 量產版的頭：指到 pipeline/fighter（搭配 FIGHTER_CFG＝頭的設定檔）；沒指定就用工作資料夾裡的 e1_bold.py
if HEAD_: __file__=os.path.join(HEAD_,'paint.py'); s=open(__file__).read()
else: s=open('e1_bold.py').read()
a='KEY=np.array([-.55,.66,.52]); KEY/=np.linalg.norm(KEY); COOL=np.array([.92,.10,-.15]); COOL/=np.linalg.norm(COOL)'; assert a in s
s=s.replace(a,'KEY=KH_; COOL=CH_').replace("'site2/Bold_col.webp'","'site3/b_Head'+SIDE+'.webp'"); s=s[:s.index("rest=src_[")]
if not HEAD_ and os.environ.get('FIGHTER') and 'scalp_show' in (c_:=json.load(open(os.environ['FIGHTER']))): assert '(1-.42*sc_)' in s; s=s.replace('(1-.42*sc_)',f"(1-{c_['scalp_show']}*sc_)")   # 頭皮透出多少
import re; s=re.sub(r'val\*=\.\d+\+\.\d+\*ss\(\.15,\.85,aoT\); cool',lambda m:m.group(0)[:-5]+' val=.07+.93*val+HL_*np.clip(hair,0,1)*ss(lm[30,1],lm[57,1],p1[:,1]); cool',s); assert 'HL_*np.clip(hair' in s
exec(s); print('head',SIDE,KEY.round(2),COOL.round(2))
