import hashlib,os,sys,shutil,json
D='/tmp/claude-tool-results/6c3bb6af-7ea3-59b7-80f3-5d88947a12c7/'
h={hashlib.sha256(open(D+f,'rb').read()).hexdigest():D+f for f in os.listdir(D)}
L=json.load(open('/tmp/w/src/files.json')); os.makedirs('/tmp/w/site',exist_ok=True)
for p,s in L.items():
    q=[v for k,v in h.items() if k.startswith(s)]
    if q: shutil.copy(q[0],'/tmp/w/site/'+p)
    else: print('missing',p)
