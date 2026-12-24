"""轉身後踢重擺（原座標：Topuria 右腳出腿，對手在 +x）。背先對著對手、上身往反方向壓低、腳跟直線往後蹬，眼睛從右肩看回去。
參考：EA UFC 5 的轉身後踢畫面。python3 back.py d_w.json d_back.json"""
import sys; from pose import *
src=json.load(open(sys.argv[1])); U=json.load(open('upright.json'))['t']; T=json.loads(json.dumps(src['takes']['back'])); M=Man(T,0,src['bones'],U)
#        秒   骨盆朝向,前傾   胸朝向,前傾   頭轉,仰
A=curve([(.03, 15, 8,   14,25,   62, 0),(.10,  1, 8,    0,26,   44, 0),(.17,-31, 8,  -40,28,  -4,0),(.25,-76,12, -90,30, -34,-4),(.33,-98,24,-111,35,-52,-8),(.42,-109,43,-113,46,-56,-10),(.50,-115,55,-113,53,-54,-12),
         (.58,-117,56,-113,54,-52,-12),(.70,-122,44,-120,47,-50,-10),(.85,-150,26,-154,36,-52,-5),(1.0,-196,15,-205,29,-42,0),(1.15,-243,11,-244,27,-20,0),(1.3,-271,9,-263,25,6,0),(1.47,-284,9,-275,25,14,0)])
HP=curve([(.10,-.93,.83,.03),(.17,-.91,.87,.05),(.25,-.86,.90,.05),(.33,-.75,.905,.02),(.42,-.68,.885,-.01),(.50,-.59,.87,-.02),(.58,-.575,.865,-.01),(.70,-.66,.88,.02),(.85,-.74,.90,.10),(1.0,-.91,.895,.21),(1.15,-1.03,.86,.19)])
K=curve([(.10,-1.30,.10,.06),(.17,-1.27,.15,.03),(.25,-1.06,.33,-.10),(.33,-.70,.55,-.14),(.42,-.12,.86,-.10),(.50,.36,1.0,-.03),(.56,.40,1.0,-.02),(.64,.22,.96,-.03),(.76,-.24,.72,-.04),(.88,-.50,.52,.08),(1.0,-.72,.42,.42),(1.1,-1.04,.35,.62),(1.2,-1.42,.30,.62),(1.3,-1.52,.25,.47)])
W=lambda t:np.clip((t-.03)/.17,0,1)*np.clip((1.36-t)/.2,0,1); sm=lambda w:w*w*(3-2*w); miss=0
for n in range(M.n):
    t=n/60; w=sm(W(t))
    if w<=0: continue
    a=A(t); H1=body(a[0],a[1]); C1=body(a[2],a[3]); C0=M.D('Spine2',n); H0=M.D('Hips',n); arms={b:C0.inv()*M.D(b,n) for b in M.B if any(x in b for x in('Shoulder','Arm','Hand'))}
    # 轉身那段手臂改用開頭的護臉姿勢（相對胸口），手肘才不會往外張開
    g=float(np.interp(t,[.05,.34,.7,1.1],[0,.85,.85,0])); g=g*g*(3-2*g); C9=M.D0['Spine2'][0].inv()
    for b in arms: arms[b]=sl(arms[b],C9*M.D0[b][0],g)
    H=sl(H0,H1,w); C=sl(C0,C1,w); Hd=sl(M.D('Head',n),C*R.from_euler('yx',[a[4],a[5]],degrees=True),w); foot={s:(M.D(s+'Foot',n),M.D(s+'ToeBase',n)) for s in('Left','Right')}; ank={s:M.P0[n,M.ix[s+'Foot']].copy() for s in foot}; kn={s:M.P0[n,M.ix[s+'Leg']]-(M.P0[n,M.ix[s+'UpLeg']]+M.P0[n,M.ix[s+'Foot']])/2 for s in foot}
    M.P[n,0]=(1-w)*M.P0[n,0]+w*HP(t)
    M.setD('Hips',n,H)
    for b,x in(('Spine',.33),('Spine1',.7),('Spine2',1)): M.setD(b,n,sl(M.D0[b][n],sl(H,C,x),w))
    M.setD('Neck',n,sl(M.D0['Neck'][n],sl(C,Hd,.5),w)); M.setD('Head',n,Hd)
    for b,r in arms.items(): M.setD(b,n,C*r)
    ank['Right']=(1-w)*ank['Right']+w*K(t)
    fr=H.apply([0,0,1]); rt=H.apply([-1,0,0])
    # 膝蓋方向：跟著骨盆正面，出腿時微微往外
    pl={'Left':un(.75*fr*[1,0,1]+.25*foot['Left'][1].apply([0,0,1])),'Right':un(fr+.25*rt)}
    for s in pl: miss=max(miss,M.leg(n,s,ank[s],un((1-w)*un(kn[s])+w*pl[s])))
    # 踢出的腳：腳跟對著目標，腳尖朝下、略往骨盆正面；收腿後放鬆
    k=float(np.interp(t,[.25,.42,.62,.85],[0,1,1,0])); g=M.D('RightLeg',n); z=un(np.array([.12,-1,0])+.45*fr*[0,0,1]); S=R.from_matrix((lambda y:np.stack([np.cross(y,z),y,z],1))(un(np.array([-1.,0,0])+z*z[0]))); wf=w*float(np.clip((t-.15)/.13,0,1)); F=sl(sl(foot['Right'][0],g*R.from_euler('x',18,degrees=True),wf),S,k*w)
    M.setD('RightFoot',n,F); M.setD('RightToeBase',n,sl(foot['Right'][1],F,wf))
    M.fk(n)
# 對手：開頭兩手貼在胸口（會插進去），改成一直保持 0.4 秒那一刻的護臉
G=Man(T,1,src['bones'],U)
AR=[b for b in G.B if any(x in b for x in('Shoulder','Arm','Hand'))]
for n in range(G.n):
    C=G.D('Spine2',n); u=float(np.interp(n/60,[.36,.52,1.0,1.2],[1,0,0,.6])); u=u*u*(3-2*u) # 開頭、結尾手肘往前送，離開胸口
    for b in AR:
        r=G.D0['Spine2'][max(n,24) if n<24 else n].inv()*G.D0[b][max(n,24)]
        if 'Shoulder' not in b: r=R.from_euler('x',-16*u,degrees=True)*r
        G.setD(b,n,C*r)
    G.fk(n)
G.out()
print('腳伸不到',round(miss*100,1),'cm'); T['hits'][0]['t']=T['hits'][0]['t']; M.out(); json.dump({'bones':src['bones'],'takes':{'back':T}},open(sys.argv[2],'w'))
