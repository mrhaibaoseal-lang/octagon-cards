"""把 GPT 做的站不穩.glb 接進 site/takes.json：python3 addwob.py 站不穩.glb。逐格照抄，不平滑、不改節奏"""
import json,sys,os
import numpy as np
sys.path.insert(0,os.environ.get('IMP','/home/user/octagon-cards/pipeline/stock_test/grapple/ground'))
from impglb import load
from scipy.ndimage import gaussian_filter1d as gf
P='/tmp/w/site/takes.json'; d=json.load(open(P)); n,F=load(sys.argv[1],d['bones'])
sc=(.912,.925); mid=[gf((F[0][1][:,c]+F[1][1][:,c])/2*s,14,mode='nearest') for c,s in((0,sc[0]),(2,sc[1]))]
HIT=float(os.environ.get('HIT','.5'))
t=dict(n=n,hits=[dict(t=HIT,w=0,l='RightHand',p='head',lv=2,bl=0)],raw=1,wide=.75,src='GPT v2（CMU 143_23、104_13）',miss=[],floor=0,mx=[round(float(x),3) for x in mid[0]],mz=[round(float(x),3) for x in mid[1]],
 snd=[[round(HIT-.13,3),'w1',.55],[round(HIT-.05,3),'e',.35]],f=[dict(q=[round(float(x),4) for x in q.ravel()],p=[round(float(x),4) for x in p.ravel()]) for q,p in F])
d['takes']['wob']=t; json.dump(d,open(P,'w'),separators=(',',':')); print(n)
