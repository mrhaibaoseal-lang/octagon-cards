exec(open('/tmp/claude-0/s/780789901600/scratchpad/stock/bvh.py').read())
from PIL import Image,ImageDraw
C='/home/user/una-dinosauria/cmu-mocap/data/'
L=[('143_23',20,120),('143_23',95,195),('143_23',180,280),('143_23',270,370),('143_23',365,465),('143_23',460,560),('143_23',555,655),('143_23',645,745),('17_10',2100,2200),('17_10',2220,2330),('14_02',1740,1840),('14_03',2430,2530),('13_17',2380,2520),('135_04',310,470),('135_04',470,660),('141_14',300,440)]
W,H,n=125,150,14; im=Image.new('RGB',(W*n+80,H*len(L)),(25,25,30)); d=ImageDraw.Draw(im); ca={}
for r,(nm,a,b) in enumerate(L):
    if nm not in ca: J,M=load(C+f'{int(nm.split("_")[0]):03d}/{nm}.bvh'); ca[nm]=(J,)+fk(J,M)
    J,G,X=ca[nm]; h=np.ptp(np.stack([X[k][0,1] for k in X])); d.text((2,r*H+4),f'{nm}\n{a}-{b}',fill=(255,255,0)); hp=X['Hips'][a]
    s=(X['LeftUpLeg']-X['RightUpLeg'])[a:b].mean(0); q0=np.arctan2(s[2],s[0])+1.1; u=np.array([np.cos(q0),0,np.sin(q0)])
    for c,t in enumerate(np.linspace(a,b,n).astype(int)):
        for j in J:
            if j['p']<0: continue
            A,B=X[J[j['p']]['n']][t]-hp,X[j['n']][t]-hp; q=lambda P:(80+c*W+W/2-15+P@u/h*125,r*H+80-P[1]/h*125); d.line([q(A),q(B)],fill=(255,120,90) if j['n'][0]=='L' and j['n']!='LowerBack' else (110,190,255) if j['n'][0]=='R' else (230,230,230),width=2)
        d.text((84+c*W,r*H+136),str(t),fill=(150,150,150))
im.save('out/strip.png')
