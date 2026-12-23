exec(open('../anim/build.py').read().split("m=open('main.js')")[0].replace("rt=r(rt,\"(root, mo","if 0: rt=r(rt,\"(root, mo") if 0 else open('../anim/build.py').read().split("\nrt=open(")[0])
# 籠子做成完整一圈，放進可以轉的群組
head=r(head,"if (p.z > .3 && q.z > .3) continue; ",""); head=r(head,"1, true, Math.PI * .5, Math.PI)","1, true)"); head=r(head,"map: back, side: 1","map: (back.wrapS = 1002, back.repeat.x = 2, back), side: 1")
i=head.index("const SB_") if "const SB_" in head else len(head)
head+="""const cage = B => { const S = arena(B), G = new THREE.Group(), sh = S.userData.sh; for (const x of [...S.children]) if (!sh.includes(x)) G.add(x); S.add(G); S.userData.cage = G; S.userData.side = G.children.filter(x => Math.hypot(x.position.x, x.position.z) > 3); return S; };
"""
rt=open(S+'stock/retarget.js').read(); rt=rt[:rt.index("const YAWM")]
rt=r(rt,"Arm: [.9903, -.139, 0], ForeArm: [.9903, -.139, 0], UpLeg: [0, -1, 0], Leg: [0, -1, 0]","Arm: [.2553, -.0156, -.0229], ForeArm: [.2657, .0127, -.0074], UpLeg: [.0435, -.3865, .008], Leg: [-.0148, -.4269, -.0374]")
rt=r(rt,"a = V(s == 'Left' ? .9903 : -.9903, -.139, 0)","a = V(s == 'Left' ? .9985 : -.9985, .0477, -.0278)")
rt=r(rt,"T.push(f / 30)","T.push(f / 60)")
rt=r(rt,"s += low[f + k]; n++;","n++;")   # 高度直接用真人的，不逐格貼地
rt=r(rt,"V(c.p[f * 3] * legH, c.p[f * 3 + 1] * legH, c.p[f * 3 + 2] * legH)","V(c.p[f * 3] * mo.k, c.p[f * 3 + 1] * mo.k - .02, c.p[f * 3 + 2] * mo.k)")
m=open('main.js').read(); m=m.replace('/*QUAD*/',cut("qs.add(new THREE.Mesh","\nconst draw")).replace('/*DRAW*/',cut("const draw","\n")); i=m.index("/* 時間")
open('site/app.js','w').write(head+rt+m[:i]+open('fight.js').read()+m[i:])
h=open('../anim/site/index.html').read(); h=h.replace('<p>動作 CMU mocap＋調整</p>','<p>真人對打動作（InterHuman）</p>').replace('<button id="cam" hidden>回到轉播鏡頭</button>','<button id="snd" aria-pressed="false">聲音</button>')
h=h.replace('</style>','#fade{position:fixed;inset:0;background:#000;opacity:0;pointer-events:none}</style>',1).replace('<div id="ui">','<div id="fade"></div><div id="ui">',1)
open('site/index.html','w').write(h)
