import sys,json,os; sys.path.insert(0,'/home/user/octagon-cards/pipeline/stock_test/duel')
from rz import op
from multiprocessing import Process
D='/tmp/w/dl/m/'; os.makedirs(D,exist_ok=True)
W=json.load(open('/tmp/w/dl/want.json'))
def f(k,K=8):
    z=op('https://huggingface.co/datasets/Hang19/Interhuman/resolve/main/motions.zip'); L=sorted((z.getinfo(f'motions/{i}.pkl') for i in W if f'motions/{i}.pkl' in z.NameToInfo),key=lambda i:i.header_offset)
    if k==0: print(len(L),'files',sum(i.compress_size for i in L)//1000000,'MB',flush=True)
    for i in L[k*len(L)//K:(k+1)*len(L)//K]:
        p=D+os.path.basename(i.filename)
        if not os.path.exists(p): 
            try: open(p,'wb').write(z.read(i))
            except Exception as e: print(i.filename,repr(e)[:80])
P=[Process(target=f,args=(k,)) for k in range(8)]; [p.start() for p in P]; [p.join() for p in P]; print(len(os.listdir(D)))
