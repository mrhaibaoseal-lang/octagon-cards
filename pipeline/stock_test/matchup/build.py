"""python3 build.py：不同選手的對打試看頁。拿 ../strike 的播放器與修正程式，改成每位選手各用自己的模型、比例、貼圖。
輸出 site/ds.html（修正用）、site/dr.html（試看頁）。../strike 改版後這裡的替換對不上會直接報錯，不會默默用錯。"""
import os,re
H=os.path.dirname(os.path.abspath(__file__)); K=H+'/../strike/'; S='/tmp/w/site/'
def sub(t,*rs):
    for a,b in rs: assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
    return t
s=open(S+'rapp.js').read(); top=s[:s.index('/* 站立打擊試看')]
top=sub(top,('const fighter = (S, g, s, M, clip, foot, k, rest) =>','const fighter = (S, g, s, M, clip, foot, k, rest, sc) =>'),('w.scale.set(...SC); S.add(w);','w.scale.set(...sc); S.add(w);'),
  ("const F = { s, w, B, o, pos,","const F = { sv: V(...sc), s, w, B, o, pos,"))
p=open(K+'player.js').read()
i=p.index("Promise.all([LD.loadAsync('./bold.glb')"); j=p.index("/*PREP*/")
LOAD='''const WHO = { t: { sc: [.912, .929, .925], hair: ['#150f20', '#38262f'], pipe: 0x8e1a26, one: 0 }, m: { sc: [.94, .97, .95], hair: ['#241a26', '#241a26'], pipe: 0x1c4494, one: 1, lining: 1 } }, ALL = {};
/* 每位選手左右兩邊各做一份（光的方向不同），要用哪兩個由動作決定 */
const seat = () => { D.who.forEach((k, i) => F[i] = ALL[k + i]); for (const k in ALL) ALL[k].w.visible = F.includes(ALL[k]); };
const loadWho = async k => { const W = WHO[k], sd = i => W.one ? 'R' : 'LR'[i]; const [b, rest, bh, bs, hl, hr, eb, ...bp] = await Promise.all([LD.loadAsync(`./${k}.glb`), js(k + '_rest.json'), ...['BodyH', 'BodyS', 'HeadL', 'HeadR', 'Eye'].map(n => tex(k + '_' + n)), ...[0, 1].flatMap(i => P.flatMap(p => ['H', 'S'].map(v => tex(`${k}_${p}${sd(i)}${v}`))))]);
  const K = rest.Hips.h[1] / .976, NB = fixNeck(b.scene, rest, [bh, bs]), hair = ramp(...W.hair); W.b = b; W.rest = rest; W.K = K; let hipIx = 0; b.scene.traverse(o => { if (o.isSkinnedMesh) hipIx = o.skeleton.bones.findIndex(x => /Hips$/.test(x.name)); });
  [1, -1].forEach((s, i) => { const MB = { Body: bold2(bh, bs, s, '7.'), Head: headMat([hl, hr][i], s, NB) }; P.forEach((p, q) => MB[p] = bold2(bp[i * 6 + q * 2], bp[i * 6 + q * 2 + 1], s, '3.', p == 'Shorts' ? 0 : 1)); MB.Tufts = bold({ map: hair }, s, 1); MB.Eye_L = MB.Eye_R = new THREE.MeshBasicMaterial({ map: eb }); MB.PipingL = MB.PipingR = bold({ color: W.pipe }, s); for (const m of new Set(Object.values(MB))) flashy(m, i); dqs(MB.Shorts, hipIx); if (W.lining) lining(MB.Shorts);
    const f = fighter(SB, b, s, n => MB[n], { tracks: [], duration: 1 }, Array(20).fill(0), K, rest, W.sc); f.i = i; f.K = K; f.k = k; f.o.traverse(x => { if (x.isMesh) x.renderOrder = 2; }); ALL[k + i] = f; }); };
Promise.all([js(/*SRC*/'duo_takes.json'), loadWho('t'), loadWho('m')]).then(([mo]) => { MO = mo; D = Object.values(mo.takes)[0]; seat(); let CB = null; /*RETARGET*/
  '''
p=p[:i]+open(H+'/dqs.js').read()+LOAD+p[j:]
p=sub(p,("const pick = k => { TK = k; D = MO.takes[k];","const pick = k => { TK = k; D = MO.takes[k]; seat();"),("window.HOLD_ = 1; TK = k; D = MO.takes[k]; orb = o;","window.HOLD_ = 1; TK = k; D = MO.takes[k]; seat(); orb = o;"),("orb = o; frz(t); R.render(SB, cam); }","orb = o; if (window.NOR) return show(t); frz(t); R.render(SB, cam); }"),
  # 躺平時影子收窄、往身體底下縮，不然看起來像浮著
  ("(h.z + c.z) / 2); LEGS","(h.z + c.z) / 2); { const k = 1 - sm(.22, .5, h.y), a = Math.atan2(cam.position.x - s.position.x, cam.position.z - s.position.z); s.position.x -= Math.sin(a) * .13 * k; s.position.z -= Math.cos(a) * .13 * k; s.scale.set(1 + .2 * k, 1 - .45 * k, 1); } LEGS"),
  ("let TK = 'low'","let TK = 'low_m'"),
  ("document.querySelectorAll('[data-t]').forEach(b => b.setAttribute('aria-pressed', b.dataset.t == TK));","const [mv, wh] = TK.split('_'); document.querySelectorAll('[data-t]').forEach(b => b.setAttribute('aria-pressed', b.dataset.t == mv)); document.querySelectorAll('[data-w]').forEach(b => b.setAttribute('aria-pressed', b.dataset.w == wh));"),
  ("if (b.dataset.t) { pick(b.dataset.t); play = 1; }","if (b.dataset.t || b.dataset.w) { const [mv, wh] = TK.split('_'); pick((b.dataset.t || mv) + '_' + (b.dataset.w || wh)); play = 1; }"))
p=p.replace('/*HAND*/',open(K+'hand.js').read()).replace('/*FX*/',open(K+'fx.js').read())
v=open(K+'solve.js').read()
# 躺平後貼墊子的是背和臀部，不是腳：不然腳先碰地，整個人會浮起來七八公分
v=sub(v,("-lowY(F[1]) * sm(","-(lowB(F[1]) * (1 - lie(n)) + lowT(F[1]) * lie(n)) * sm("),("const evs = ","const TB = new Map(), lowOf = (f, re) => { let m = 9; const v = V(); f.o.traverse(x => { if (!x.isSkinnedMesh || !/^(Body|Shorts)/.test(x.name)) return; const key = x.uuid + re; let L = TB.get(key); if (!L) { const a = x.geometry.attributes, B = x.skeleton.bones; L = []; for (let i = 0; i < a.position.count; i += 5) if (re.test(B[a.skinIndex.getComponent(i, 0)].name)) L.push(i); TB.set(key, L); } for (const i of L) { x.getVertexPosition(i, v); v.applyMatrix4(x.matrixWorld); m = Math.min(m, v.y); } }); return m; }, lowT = f => lowOf(f, /Hips|Spine|Shoulder|UpLeg/), lowB = f => lowOf(f, /Hips|Spine|Shoulder|Leg|Foot|Toe/), lie = n => sm(D.fall + .5, D.fall + .85, n / 60);\nconst evs = "),
  # 對手倒下後看他的身體，不要把下巴貼在胸口看自己腳前
  ("tg = F.map((f, i) => f.local(at(F[1 - i], 'Head')));","tg = F.map((f, i) => f.local(at(F[1 - i], 'Head').lerp(at(F[1 - i], 'Hips').add(V(0, .35, 0)), D.fall && !i ? sm(D.fall - .1, D.fall + .4, T) : 0)));"),
  ("py = Math.asin(cl(d.y, -1, 1)) - .10,","py = Math.max(-.62, Math.asin(cl(d.y, -1, 1)) - .10),"),
  # 躺平後手臂鬆掉，前臂往外倒在墊子上
  ("  return rep; };\nconst bake","  if (D.fall) { const a = new Float32Array(N_ * 12), g_ = F[1]; for (let n = 0; n < N_; n++) { const w = sm(D.fall + .75, D.fall + 1.3, n / 60); if (!w) continue; pose(n); const c = at(g_, 'Spine2'); SDS.forEach((s, j) => { const e = at(g_, s + 'ForeArm'), h = at(g_, s + 'Hand'), L = h.distanceTo(e), o = e.clone().sub(c).setY(0).normalize().lerp(h.clone().sub(e).setY(0).normalize(), .35).normalize(), dy = Math.max(-L, Math.min(0, .07 - e.y)), t = e.clone().addScaledVector(o, Math.sqrt(L * L - dy * dy) * .97).setY(Math.max(.07, e.y + dy)), d = t.sub(h).multiplyScalar(w); a[n * 12 + 6 + j * 3] = d.x; a[n * 12 + 7 + j * 3] = d.y; a[n * 12 + 8 + j * 3] = d.z; }); } const g = gsm(a, 12, 2); for (let q = 0; q < g.length; q++) fix[1][q] += g[q]; }\n  return rep; };\nconst bake"))
v=sub(v,(", sv = V(...SC)",""),("n).divide(sv))","n).divide(f.sv))"),("j * 3, 12).divide(sv); if (d","j * 3, 12).divide(f.sv); if (d"),("6 + j * 3, 12).divide(sv)","6 + j * 3, 12).divide(f.sv)"),
  # 踢的腳、被踢的腿：照這一招的設定，不寫死右腳
  ("A.kick = { j: 0, x: .12, z: -.07,","A.kick = { j: D.hj, x: .12, z: D.ks ? -.07 : .07,"),("F[0].pt = [0, A.pt(n / 60)];","F[0].pt = [0, 1].map(j => j == D.ks ? A.pt(n / 60) : 0); F[1].pt = [0, 0];"),
  ("A.nrm = best.x.P.clone().sub(best.x.Q).normalize();","{ A.nrm = best.x.P.clone().sub(best.x.Q).normalize(); /* 腿已經穿過去時方向會相反：一律朝踢來的那一側（左腳從遠側、右腳從鏡頭側） */ if (A.nrm.z * (D.ks ? 1 : -1) < 0) A.nrm.negate(); }"),("(am && kh.p == 'guard' || D.fall)","(kh.p == 'guard' || D.fall)"),("it < 8; it++)","it < 18; it++)"),("v.multiplyScalar(.55); const z","const z"),("add[1 - i][n * 12 + z] -= v.x; add[1 - i][n * 12 + z + 1] -= v.y; add[1 - i][n * 12 + z + 2] -= v.z; }","add[1 - i][n * 12 + z] -= v.x * .9; add[1 - i][n * 12 + z + 1] -= v.y * .9; add[1 - i][n * 12 + z + 2] -= v.z * .9; v.multiplyScalar(.35); }"),("[CAPS.leg[0]]","[CAPS.leg[D.hj]]"),("i == 0 && j == 1 &&","i == 0 && j == D.ks &&"),("T_.push(at(F[0], 'LeftToeBase')); hs.push([F[0].airW[0], F[0].airW[1]]);","T_.push(at(F[0], SDS[1 - D.ks] + 'ToeBase')); hs.push([F[0].airW[1 - D.ks], F[0].airW[D.ks]]);"),
  ("add[0][n * 12] += e.x * w; add[0][n * 12 + 2] += e.z * w;","const c0 = (1 - D.ks) * 3; add[0][n * 12 + c0] += e.x * w; add[0][n * 12 + c0 + 2] += e.z * w;"),
  ("const solve = k => { TK = k; D = MO.takes[k];","const solve = k => { TK = k; D = MO.takes[k]; seat();"),("for (const k in MO.takes) { TK = k; D = MO.takes[k];","for (const k in MO.takes) { TK = k; D = MO.takes[k]; seat();"),
  ("const { n, hits, fall, src } = D; out.takes[k] = { n,","const { n, hits, fall, src, who, orb } = D; out.takes[k] = { who, orb, n,"))
open(S+'drapp.js','w').write(top+p.replace('/*SRC*/','').replace('/*RETARGET*/','').replace('/*PREP*/',''))
d=p.replace("/*SRC*/'duo_takes.json'","'duo.json'").replace('/*RETARGET*/',"CB = {}; for (const [k, t] of Object.entries(mo.takes)) CB[k] = ['a', 'b'].map((c, i) => { const W = WHO[t.who[i]]; return retarget(W.b.scene, { bones: mo.bones, k: W.K, clips: { [c]: { ...t.f[i], n: t.n } } }, OURS, W.rest)[c]; });")
d=d.replace('/*PREP*/',"for (const w in ALL) ALL[w].trk = {}; for (const k in CB) mo.takes[k].who.forEach((w, i) => { const f = ALL[w + i]; f.trk[k] = CB[k][i].tracks.map(t => { const j = t.name.lastIndexOf('.'), n = t.name.slice(0, j).replace('mixamorig', ''); return { b: f.B[n], q: t.name.slice(j + 1) == 'quaternion', f: t.createInterpolant() }; }); }); poseAll = T => { const A = AD[TK]; if (A && A.pose) { react(); A.pose(Math.round(T * 60)); } else F.forEach(f => { f.pt = [0, 0]; body(f, T); f.fin(); }); }; window.__dev = { solve, bake, AD };").replace('const fs = [0, 1, 2, 3]',v+'const fs = [0, 1, 2, 3]',1)
open(S+'dsapp.js','w').write(top+d)
h=open(S+'index.html').read(); i=h.index('<div class="ct">')
h=h[:i]+'<div class="wh"><button data-w="m">Makhachev 出手</button><button data-w="t">Topuria 出手</button></div>'+h[i:]
h=re.sub(r'(name="claude:search" content=)".*?"',r'\1"手繪風格的 Makhachev 對 Topuria 站立對打動畫試看：低踢、中踢、高踢、格擋、被擊倒，兩人都可以當出手的一方。可以慢動作、拖時間條、換角度、開聲音。"',h).replace('站立打擊試看','Makhachev 對 Topuria').replace('.ct button{min-height:44px;','.wh button{max-width:200px;font-size:14px}@media(max-height:500px){.ct{position:fixed;right:calc(12px + env(safe-area-inset-right));top:10px}.ct button{min-width:76px}}.ct button{min-height:44px;')
for a,b in(('dr.html','./drapp.js'),('ds.html','./dsapp.js')): open(S+a,'w').write(h.replace('./rapp.js',b))
