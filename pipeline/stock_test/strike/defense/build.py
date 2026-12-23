"""python3 build.py：site/s.html（修正用）與 site/r.html（試看頁）"""
S='/tmp/w/site/'; s=open(S+'app.js').read(); top=s[:s.index('/* 拆招試玩：每招')]
def r(a,b):
    global top; assert top.count(a)==1,(a,top.count(a)); top=top.replace(a,b)
r("const F = { s, w, B, o, pos, aim: [], hurt: [] }","const F = { s, w, B, o, pos, aim: [], hurt: [], ik, setq, setHip, upd, turn, rq, LR }")
r("const SB = arena(true);","const SB = cage(true);")
r("LR[n] = { up: fl('UpLeg'),","LR[n] = { lq: tp('Leg'), up: fl('UpLeg'),")
r("low = Math.max(low, h.y - t.y - Math.sqrt(Math.max(.01, R * R - dx * dx)));","low = Math.max(low, (h.y - t.y - Math.sqrt(Math.max(.01, R * R - dx * dx))) * (1 - (F.airW ? F.airW[l.j] : 0)));")
p=open('player.js').read().replace('/*HAND*/',open('hand.js').read()).replace('/*FX*/',open('fx.js').read())
open(S+'rapp.js','w').write(top+p.replace('/*SRC*/',''))
d=p.replace("/*SRC*/'takes.json'","'strike.json'").replace('/*RETARGET*/',"CB = {}; for (const [k, t] of Object.entries(mo.takes)) CB[k] = retarget(b.scene, { bones: mo.bones, k: K, clips: { a: { ...t.f[0], n: t.n }, b: { ...t.f[1], n: t.n } } }, OURS, rest);").replace('/*PREP*/',"F.forEach((f, i) => { f.trk = {}; for (const k in CB) f.trk[k] = CB[k]['ab'[i]].tracks.map(t => { const j = t.name.lastIndexOf('.'), n = t.name.slice(0, j).replace('mixamorig', ''); return { b: f.B[n], q: t.name.slice(j + 1) == 'quaternion', f: t.createInterpolant() }; }); }); poseAll = T => { const A = AD[TK]; if (A && A.pose) { react(); A.pose(Math.round(T * 60)); } else F.forEach(f => { f.pt = [0, 0]; body(f, T); f.fin(); }); }; window.__dev = { solve, bake, AD };").replace('const fs = [0, 1, 2, 3]',open('solve.js').read()+'const fs = [0, 1, 2, 3]',1)
open(S+'sapp.js','w').write(top+d)
h=open(S+'cage_index.html').read(); i=h.index('<div class="mv">'); j=h.index('<div class="ct">')
NM=[('left','左繞步'),('right','右繞步'),('slip','後仰閃躲'),('check','提膝擋踢'),('wob','站不穩')]
h=h[:i]+'<div class="mv">'+''.join(f'<button data-t="{k}">{n}</button>' for k,n in NM)+'</div>'+h[j:]
import re
h=re.sub(r'content="兩位.*?"','content="兩位手繪風格鬥選手的站立防守和移動動畫試看：左右繞步、後仰閃躲、提膝擋低踢、被打到站不穩。可以播放、慢動作、拖時間條、左右拖曳換角度、開聲音。"',h).replace('籠邊纏鬥試看','站立防守與移動試看')
open(S+'r.html','w').write(h.replace('./app.js','./rapp.js')); open(S+'s.html','w').write(h.replace('./app.js','./sapp.js'))
