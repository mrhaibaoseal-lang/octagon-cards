import csv,re,sys,numpy as np
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../keyed'))
from scipy.spatial.transform import Rotation as Ro
src=open('/mnt/project-files/gameplay/影片轉3D試驗/fit.py').read(); a=src.index('def bvh'); b=src.index("if __name__"); exec(src[a:b])
J=['nose','left_eye','right_eye','left_ear','right_ear']+[f'{s}_{j}' for j in('shoulder','elbow','wrist','hip','knee','ankle') for s in('left','right')]; EX=J+['neck']+[f'{s}_{j}' for j in('big_toe_tip','heel','middle_third_joint') for s in('left','right')]
I={k:i for i,k in enumerate(EX)}
W=np.diag([1.,-1,-1]) # 相機 → x 右、y 上、z 朝鏡頭
def load(n):
    r=list(csv.reader(open(f'/tmp/vid/{n}.csv'))); H=r[0]; ix=[H.index(j+'_x') for j in EX]; T=[float(x) for x in open(f'/tmp/vid/{n}.t').read().split()]
    cams=[]
    for m in re.finditer(r'person\[(\d+)\]\s+bbox=\[[^\]]+\]\s+focal=\S+\s+cam_t=\[([^\]]+)\]',open(f'/tmp/vid/{n}.log',errors='ignore').read()):
        if m[1]=='0': cams.append({})
        cams[-1][int(m[1])]=np.array([float(x) for x in m[2].split(',')])
    fs=sorted({int(q[0]) for q in r[1:]}); X=np.full((len(fs),2,len(EX),3),np.nan)
    for q in r[1:]:
        k=fs.index(int(q[0])); w=int(q[1])
        if w<2 and k<len(cams): X[k,w]=(np.array([[float(q[i+d]) for d in range(3)] for i in ix])+cams[k][w])@W
    return np.array(T[:len(fs)]),X
def rots(n):
    o=[]
    for w in(0,1): nm,R,P=bvh(f'/tmp/vid/{n}_{w}.bvh'); o.append((nm,R,P))
    return o
