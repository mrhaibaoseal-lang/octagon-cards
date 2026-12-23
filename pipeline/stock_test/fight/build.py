import re
S='/tmp/claude-0/s/780789901600/scratchpad/'; j=open(S+'topuria/site3/app.js').read()
def cut(a,b): i=j.index(a); return j[i:j.index(b,i)]
head=j[:j.index("const SB = arena(true)")]
def r(s,a,b): assert s.count(a)==1,(s.count(a),a[:50]); return s.replace(a,b)
head=r(head,"for (const s of [-1, 1]) { const o = mk(","S.userData.sh = []; for (const s of [-1, 1]) { const o = mk("); head=r(head,"s * GAP, .006, -.02); o.rotation.x = -Math.PI / 2;","s * GAP, .006, -.02); S.userData.sh.push(o); o.rotation.x = -Math.PI / 2;")
rt=open(S+'stock/retarget.js').read(); rt=rt[:rt.index("const YAWM")]
rt=r(rt,"(root, mo, name, rest) =>","(root, mo, name, rest, off = 0) =>"); rt=r(rt,"D[b] = Q(c.q[k], c.q[k + 1], c.q[k + 2], c.q[k + 3]);","D[b] = Q(c.q[k], c.q[k + 1], c.q[k + 2], c.q[k + 3]).premultiply(OF);"); rt=r(rt,"root.updateMatrixWorld(true);","root.updateMatrixWorld(true); const OF = Q().setFromAxisAngle(V(0, 1, 0), off);"); rt=r(rt,"T.push(f / 30)","T.push(f / 60)"); rt=r(rt,"c.p[f * 3 + 2] * legH);","c.p[f * 3 + 2] * legH).applyQuaternion(OF);")
m=open('main.js').read(); m=m.replace('/*QUAD*/',cut("qs.add(new THREE.Mesh","\nconst draw")).replace('/*DRAW*/',cut("const draw","\n").replace("R.render(SY, cam)","R.render(SY, cam)"))
i=m.index("/* 時間"); 
open('site/app.js','w').write(head+rt+m[:i]+open('fight.js').read()+m[i:])
h=open(S+'topuria/site3/index.html').read()
h=h.replace('全身站姿測試','對打動畫').replace('<header>','<div id="ui"><header>'); h=re.sub(r'<nav.*?</nav>','<nav aria-label="播放控制"><div id="track"><i id="bar"></i></div><div><button data-m="0">手繪</button><button data-m="1">2000 年</button><button id="play">暫停</button><button id="slow">慢動作</button><button id="cam" hidden>回到轉播鏡頭</button></div></nav></div>',h,flags=re.S).replace('<p id="info">載入中</p>','<p>動作 CMU mocap＋調整</p>')
h=h.replace('@media(max-height','nav #track{display:block;height:3px;background:#ffffff26;border-radius:2px;overflow:hidden}#bar{display:block;height:100%;width:0;background:var(--on)}button[hidden]{display:none}.clean #ui{display:none}\n@media(max-height',1).replace('nav{display:flex;justify-content:center}nav div{flex:0 1 auto}','').replace('<script type="importmap">','<script>if(location.hash=="#clean")document.documentElement.classList.add("clean")</script><script type="importmap">')
open('site/index.html','w').write(h)
