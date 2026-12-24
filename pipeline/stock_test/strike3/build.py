"""python3 build.py：site/s.html（修正用）與 site/r.html（試看頁）"""
S='/tmp/w/site/'; s=open(S+'app.js').read(); top=s[:s.index('/* 拆招試玩：每招')]
def r(a,b):
    global top; assert top.count(a)==1,(a,top.count(a)); top=top.replace(a,b)
r("const F = { s, w, B, o, pos, aim: [], hurt: [] }","const F = { s, w, B, o, pos, aim: [], hurt: [], ik, setq, setHip, upd, turn, rq, LR }")
r("const SB = arena(true);","const SB = cage(true);")
r("LR[n] = { up: fl('UpLeg'),","LR[n] = { lq: tp('Leg'), up: fl('UpLeg'),")
r("low = Math.max(low, h.y - t.y - Math.sqrt(Math.max(.01, R * R - dx * dx)));","low = Math.max(low, (h.y - t.y - Math.sqrt(Math.max(.01, R * R - dx * dx))) * (1 - (F.airW ? F.airW[l.j] : 0)));")
r('cq*${rim ?','cq*(1.-clamp(vK,0.,1.))*${rim ?')      # 皺摺裡也不要冷色補光
p=open('player.js').read().replace('/*HAND*/',open('hand.js').read()).replace('/*FX*/',open('fx.js').read())
# 脖子：頭和身體漸層融合、喉嚨抹順（../matchup 的 neckblend.js、neckfade.js；使用者嫌過銜接縫）
def pr(a,b):
    global p; assert p.count(a)==1,(a,p.count(a)); p=p.replace(a,b)
pr("Promise.all([LD.loadAsync('./bold.glb')",open('neckblend.js').read()+open('neckfade.js').read()+"let NKB;\nPromise.all([LD.loadAsync('./bold.glb')")
pr("NB = fixNeck(b.scene, rest, [bt[0], bt[1]]);","NB = fixNeck(b.scene, rest, [bt[0], bt[1]]); NKB = neckBlend(b.scene, rest); neckFade(b.scene, rest);")
pr("Body: bold2(bt[0], bt[1], s, '7.'), Head: headMat(bt[2 + i], s, NB) }","Body: throatMat(bold2(bt[0], bt[1], s, '7.')), Head: fadeMat(headMat(bt[2 + i], s, NB), s) }")
pr("x.renderOrder = 2;","x.renderOrder = x.geometry.attributes.fa ? 3 : 2;")
THROAT="neckShape(NKB, [['back', 0], ['fly', 1.7], ['spinelb', 0], ['feint', 0], ['enter', 1]].map(([a, t]) => () => { TK = a; D = MO.takes[a]; show(t); SB.updateMatrixWorld(true); return F[0]; })); neckNormals(b.scene, rest);"
open(S+'rapp.js','w').write(top+p.replace('/*SRC*/','').replace('/*PREP*/',THROAT))
d=p.replace("/*SRC*/'takes.json'","'strike.json'").replace('/*RETARGET*/',"CB = {}; for (const [k, t] of Object.entries(mo.takes)) CB[k] = retarget(b.scene, { bones: mo.bones, k: K, clips: { a: { ...t.f[0], n: t.n }, b: { ...t.f[1], n: t.n } } }, OURS, rest);").replace('/*PREP*/',"F.forEach((f, i) => { f.trk = {}; for (const k in CB) f.trk[k] = CB[k]['ab'[i]].tracks.map(t => { const j = t.name.lastIndexOf('.'), n = t.name.slice(0, j).replace('mixamorig', ''); return { b: f.B[n], q: t.name.slice(j + 1) == 'quaternion', f: t.createInterpolant() }; }); }); poseAll = T => { const A = AD[TK]; if (A && A.pose) { react(); A.pose(Math.round(T * 60)); } else F.forEach(f => { f.pt = [0, 0]; body(f, T); f.fin(); }); }; window.__dev = { solve, bake, AD };").replace('const fs = [0, 1, 2, 3]',open('solve.js').read()+'const fs = [0, 1, 2, 3]',1)
open(S+'sapp.js','w').write(top+d)
h=open(S+'cage_index.html').read(); i=h.index('<div class="mv">'); j=h.index('<div class="ct">')
NM=[('back','轉身後踢'),('heel','後旋踢'),('spinelb','轉身肘'),('fly','飛膝'),('feint','假動作'),('enter','進場'),('win','勝利慶祝')]
h=h[:i]+'<div class="mv">'+''.join(f'<button data-t="{k}">{n}</button>' for k,n in NM)+'</div>'+h[j:]
import re
h=re.sub(r'content="兩位.*?"','content="兩位手繪風格鬥選手的動畫試看：轉身後踢、後旋踢、轉身肘、飛膝、假動作、進場、勝利慶祝。可以播放、慢動作、拖時間條、左右拖曳換角度、開聲音。"',h).replace('籠邊纏鬥試看','轉身踢、飛膝和進場試看')
h=h.replace('左右拖曳畫面可以換角度</p>','左右拖曳畫面可以換角度。轉身後踢：肩膀凹陷要等換新身體才修得好，先看動作。轉身肘：這一下打在對手護臉的手臂上。進場走路動捕：100STYLE（Ian Mason，CC BY 4.0）</p>')
open(S+'r.html','w').write(h.replace('./app.js','./rapp.js')); open(S+'s.html','w').write(h.replace('./app.js','./sapp.js'))
