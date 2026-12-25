"""換選手共用：代號從環境變數 FT 讀（預設 m），體型設定在 body.json"""
import os,json,numpy as np
K=os.environ.get('FT','m'); H=os.path.dirname(os.path.abspath(__file__))+'/'; W='/tmp/w/'; CFG=json.load(open(H+'body.json'))[K]; CFG={**CFG,**json.loads(os.environ.get('FTCFG','{}'))};   # FTCFG：試極端值用，不改設定檔
MIR=CFG['stance']=='right'
REST=json.load(open(W+f'site/{K}_rest.json')); J=lambda n:np.array(REST[n]['h'],float)
# 標準身體：軀幹關節照真人底模的位置（公尺，中性姿勢），原本骨架腰椎往前凸、肩膀往前，皮膚硬套上去肚子會凸、上背會駝。脖子和頭不動
DY=-.022   # 脖子加長：真人下巴離鎖骨比原本骨架多約 2 公分。脖子和頭的座標不動，等於身體整個往下
WD=dict(shoulder=0,waist=-1.0,belly=-1.7,rib=0,hip=0,lat=0); WD={k:v+CFG.get('width',{}).get(k,0) for k,v in WD.items()}   # 每人可調的寬度（公分）：肩寬、腰寬是單邊，belly 肚子前後、rib 胸廓前後、hip 髖寬單邊、lat 上背（闊背肌）寬單邊
DJ={'Hips':(0,DY,.012),'Spine':(0,DY,-.012),'Spine1':(0,DY,-.012),'Spine2':(0,DY,.020),'Shoulder':(-.010,DY+.008,.002),'Arm':(.002+WD['shoulder']/100,DY+.012,-.017)}
for n_ in REST:
    s_=n_[:4]=='Left' or n_[:5]=='Right'; m_=1 if n_[:4]=='Left' else -1; b_=n_.replace('Left','').replace('Right','')
    d_=DJ.get(n_) or (DJ['Shoulder'] if b_=='Shoulder' else DJ['Arm'] if s_ and not any(x in b_ for x in('Leg','Foot','Toe')) else DJ['Hips'] if s_ else (0,0,0))
    REST[n_]['d']=[d_[0]*(m_ if s_ else 1),d_[1],d_[2]]; REST[n_]['h0']=REST[n_]['h']; REST[n_]['h']=[a+b for a,b in zip(REST[n_]['h'],REST[n_]['d'])]
THIGH=CFG.get('thigh',[.655,.015]); THIGH=[THIGH[0]+DY,THIGH[1]]   # 短褲底下的大腿皮膚：切在哪個高度、往內縮多少。緊身褲要切低一點，不然抬腿會穿出來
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

def width(y):
    """肩寬走關節，這裡調軀幹：腰寬、肚子和胸廓的前後厚度、髖寬。手臂不動"""
    y=y.copy(); ax=np.abs(y[:,0]); h=y[:,1]; g=lambda a,b:np.exp(-((h-a)/b)**2); t=ss(.26,.20,ax)*ss(.60,.75,h); s=np.sign(y[:,0])*ss(0,.12,ax)*t/100; f=ss(.0,.07,y[:,2])*t/100
    y[:,0]+=s*(WD['lat']*g(1.31,.10)+WD['waist']*g(1.11,.085)+WD['hip']*g(.90,.09)); y[:,2]+=f*(WD['belly']*g(1.17,.095)+WD['rib']*g(1.30,.09)); return y

def neck(p):   # 脖子高度：斜方肌那側要往上斜，貼近下巴變寬的地方直接看高度；1.522～1.556 是新舊皮膚交接帶
    return p[...,1]-np.minimum(2.6*np.maximum(0,np.abs(p[...,0])-.06),.065)

def front(p): z=np.clip((p[...,2]-.065)/.025,0,1); return z*z*(3-2*z)   # 0＝後頸和兩側，1＝喉嚨
def top(p):   # 新皮膚往上蓋到哪（0 是邊緣）：底模自己的脖子一路用到頭底下，喉嚨到下巴底、後頸到髮際下
    return p[...,1]-np.interp(p[...,2],[-.02,.03,.07,.10],[1.632,1.612,1.585,1.572])
