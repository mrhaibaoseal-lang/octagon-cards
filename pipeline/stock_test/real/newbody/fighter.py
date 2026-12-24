"""換選手共用：代號從環境變數 FT 讀（預設 m），體型設定在 body.json"""
import os,json,numpy as np
K=os.environ.get('FT','m'); H=os.path.dirname(os.path.abspath(__file__))+'/'; W='/tmp/w/'; CFG=json.load(open(H+'body.json'))[K]; MIR=CFG['stance']=='right'
REST=json.load(open(W+f'site/{K}_rest.json')); J=lambda n:np.array(REST[n]['h'],float)
# 關節取左右平均，當成左邊的座標
def jl(n): a,b=J('Left'+n),J('Right'+n); return (a+b*[-1,1,1])/2
AR,EL,WR=jl('Arm'),jl('ForeArm'),jl('Hand')
f=lambda n:H+f'{n}_{K}.npz'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def size(y):
    """每個頂點要往外推多少（公尺）。部位範圍用綁定姿勢的座標"""
    s=CFG['size']; ax=np.abs(y[:,0]); h=y[:,1]; z=y[:,2]; g=lambda q,a,b:np.exp(-((q-a)/b)**2); d=WR-EL; fa=(np.c_[ax,y[:,1:]]-EL)@d/(d@d); d=EL-AR; ua=(np.c_[ax,y[:,1:]]-AR)@d/(d@d); arm=ax>.2
    R=dict(shoulder=g(ua,.12,.35)*ss(.14,.19,ax),arm=g(ua,.6,.3)*arm*(fa<.2),forearm=g(fa,.28,.28)*(ax>.33),chest=g(h,1.38,.09)*ss(.0,.04,z)*ss(.22,.17,ax),back=g(h,1.36,.14)*ss(.0,-.05,z)*ss(.24,.18,ax),waist=g(h,1.16,.08)*ss(.22,.18,ax),thigh=g(h,.80,.14)*(ax<.3),calf=g(h,.38,.10)*(ax<.4))
    bad=set(s)-set(R); assert not bad,('沒有這個部位',bad,list(R)); return sum((R[k]*v/100 for k,v in s.items()),np.zeros(len(y)))
