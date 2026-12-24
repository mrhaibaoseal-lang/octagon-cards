"""換選手共用：代號從環境變數 FT 讀（預設 m），體型設定在 body.json"""
import os,json,numpy as np
K=os.environ.get('FT','m'); H=os.path.dirname(os.path.abspath(__file__))+'/'; W='/tmp/w/'; CFG=json.load(open(H+'body.json'))[K]; MIR=CFG['stance']=='right'
REST=json.load(open(W+f'site/{K}_rest.json')); J=lambda n:np.array(REST[n]['h'],float)
THIGH=CFG.get('thigh',[.655,.015])   # 短褲底下的大腿皮膚：切在哪個高度、往內縮多少。緊身褲要切低一點，不然抬腿會穿出來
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

def neck(p):   # 脖子高度：斜方肌那側要往上斜，貼近下巴變寬的地方直接看高度；1.522～1.556 是新舊皮膚交接帶
    return p[...,1]-np.minimum(2.6*np.maximum(0,np.abs(p[...,0])-.06),.065)

def front(p): z=np.clip((p[...,2]-.065)/.025,0,1); return z*z*(3-2*z)   # 0＝後頸和兩側，1＝喉嚨
def top(p):   # 新皮膚往上蓋到哪（0 是邊緣）：喉嚨到 1.556（再上去是下巴），兩側和後頸一路蓋到頭底下
    z=front(p); return z*(neck(p)-1.556)+(1-z)*(p[...,1]-1.603+.02*np.clip((p[...,2]-.03)/.035,0,1))
