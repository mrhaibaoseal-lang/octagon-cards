import sys; sys.path.insert(0,'.'); from rz import op
import json,os
k=int(sys.argv[1]); z=op('https://huggingface.co/datasets/Hang19/Interhuman/resolve/main/motions.zip'); os.makedirs('../dl/m',exist_ok=True)
W=sorted((z.getinfo(n) for n in json.load(open('../want.json'))),key=lambda i:i.header_offset); W=W[k*len(W)//6:(k+1)*len(W)//6]
for i in W: open('../dl/m/'+os.path.basename(i.filename),'wb').write(z.read(i))
