import re,json,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
S='/tmp/claude-0/s/780789901600/scratchpad/stock/'
# 泳褲側邊的文字條紋拿掉，換成素黑
D='/home/user/microsoft/microsoft-rocketbox/Assets/Avatars/Professions/Sports_Male_01/Textures/'
a=np.array(Image.open(D+'m021_body_color.tga').convert('RGB')).astype(float); m=np.zeros(a.shape[:2]); m[84:288,150:440]=1; m[84:288,1610:1880]=1
dark=np.array([33,33,36.]); lum=a.mean(2); b=(m>0)&((lum>52)|(np.ptp(a,axis=2)>18)); w=np.clip(gf(b.astype(float),3)*2.2,0,1)[...,None]*m[...,None]; n=np.random.default_rng(1).normal(0,2,a.shape[:2])[...,None]
Image.fromarray(np.clip(a*(1-w)+(dark+n)*w,0,255).astype(np.uint8)).save(S+'site/s_body_color.webp',quality=86,method=5)
s=open(S+'c_motion.py').read()
s=s.replace("'14_01',140,380,'foot'","'14_01',140,380,'face'").replace("'13_17',1200,2300,'foot'","'13_17',1200,2300,'face'").replace("'135_04',250,520","'135_04',292,440")
s=s.replace("    if w=='foot':","    fw=np.einsum('nij,j->ni',G['Hips'][idx]@G['Hips'][0].T,np.array([0,0,1.])); ya=np.unwrap(np.arctan2(fw[:,0],fw[:,2]))\n    if w=='face': t=ya.mean()+np.radians(38); d=np.array([np.sin(t),0,np.cos(t)])\n    elif w=='foot':")
s=s.replace("'開場面向'","'轉身範圍',np.degrees(np.ptp(ya)).round(),'開場面向'").replace("    q=np.stack","    if n=='kick': P[:,[0,2]]-=np.linspace(0,1,len(P))[:,None]*P[-1,[0,2]]\n    q=np.stack")
open(S+'c_motion2.py','w').write(s)
j=open(S+'../topuria/site3/app.js').read()
def r(a,b):
    global j; assert j.count(a)==1,(j.count(a),a[:60]); j=j.replace(a,b)
r("GAP = .60","GAP = .74")
i0=j.index("const SB = arena(true)"); i1=j.index("const mixers = []"); 
j=j[:i0]+"""const SB = arena(true), SY = arena(false), SS = arena(false), SM = arena(true);
for (const S of [SS, SM]) { S.add(new THREE.HemisphereLight(0xc9d6ff, 0x5a4238, 1.5)); for (const [c, i, x, y, z] of [[0xfff0dc, 3.0, .5, 4, 3.2], [0x7fb4ff, 2.4, -3, 2, -2.5], [0xff9a7a, 1.5, 3, 1.6, -2.5]]) { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); S.add(l); } }
"""+j[i1:]
i0=j.index("const put = "); i1=j.index("const MODES"); 
j=j[:i0]+open(S+'retarget.js').read()+j[i1:]
i0=j.index("const mixers = []"); i1=j.index("\n",i0); j=j[:i0]+"const mixers = [];"+j[i1:]
i0=j.index("const MODES"); i1=j.index("let mode = 0"); j=j[:i0]+"""const MODES = ['手繪', '2000 年', '現成', '並排'], ACTS = [['idle', '待機'], ['jab', '刺拳'], ['cross', '直拳'], ['combo', '連打'], ['kick', '踢腿'], ['shadow', '影子拳']], VIEWS = [['對戰', 0, .92, 2.15, 2.75], ['左', -GAP, .92, 2.1, 1.5], ['右', GAP, .92, 2.1, 1.5]];
"""+j[i1:]
r("let mode = 0, vi = 0","let mode = 3, act = 'idle', vi = 0"); r("[SB, SY, SG][mode]","[SB, SY, SS, SM][mode]")
i0=j.index("const INFO"); i1=j.index("\n",i0); j=j[:i0]+"const INFO = ['我們的托普莉雅，大膽手繪', '我們的托普莉雅，2000 年主機風', '網路現成的寫實模型', '左：現成模型　右：我們的手繪版'];"+j[i1:]
r("$('views').innerHTML","$('acts').innerHTML = ACTS.map(([k, v]) => `<button data-a=\"${k}\" aria-pressed=\"${k == act}\">${v}</button>`).join(''); $('views').innerHTML")
r("if (b.dataset.v)","if (b.dataset.a) setAct(b.dataset.a); if (b.dataset.v)")
r("document.querySelector('nav')","document.querySelector('#ui')")
r("setMode: m => { mode = m; ui(); }","setMode: m => { mode = m; ui(); }, setAct, seek: t => { setAct(act); mixers.forEach(m => m.seek(t)); window.PAUSE = 1; }")
r("tex('EyeBold'), tex('EyeY2k', 1)])","tex('EyeBold'), tex('EyeY2k', 1), L.loadAsync('./stock.glb'), Promise.all(['head_color', 'head_normal', 'body_color', 'body_normal'].map(n => tex('s_' + n))), fetch('./motion.json').then(r => r.json()), fetch('./ours_rest.json').then(r => r.json())])")
r(".then(([b, y, bt, yt, ys, eb, ey]) => {",".then(([b, y, bt, yt, ys, eb, ey, st, sx, mo, rest]) => {\n  for (const i of [1, 3]) sx[i].colorSpace = THREE.NoColorSpace; const MS = {}; ['head', 'body'].forEach((k, i) => MS[k] = new THREE.MeshStandardMaterial({ map: sx[i * 2], normalMap: sx[i * 2 + 1], roughness: .58, envMapIntensity: 0 })); const cb = retarget(b.scene, mo, OURS, rest), cy = retarget(y.scene, mo, OURS, rest), cs = retarget(st.scene, mo, STOCK, null), ms = n => /head/.test(n) ? MS.head : MS.body;")
i0=j.index("put(SB, b, s"); i1=j.index("});\n  ready = 1"); j=j[:i0]+"put(SB, b, s, n => MB[n], cb, SC); put(SY, y, s, n => MY[n], cy, SC); put(SS, st, s, ms, cs, [1, 1, 1]); s > 0 ? put(SM, st, s, ms, cs, [1, 1, 1]) : put(SM, b, s, n => MB[n], cb, SC); "+j[i1:]
r("ready = 1; go(0, true);","ready = 1; setAct('idle'); go(0, true);")
r("if (!still) mixers.forEach(m => m.update(dt));","if (!still && !window.PAUSE) mixers.forEach(m => m.S == sc() && m.tick(dt));")
open(S+'site/app.js','w').write(j)
h=open(S+'../topuria/site3/index.html').read()
h=h.replace('全身站姿測試','現成素材對照').replace('<header>','<div id="ui"><header>').replace('</nav>','</nav></div>').replace('<div id="modes"></div><div id="views"></div>','<div id="acts"></div><div id="views"></div>').replace('</header>','</header><div id="modes" role="group" aria-label="模型"></div>').replace('aria-label="檢視控制"','aria-label="動作與鏡頭"')
i0=h.index('@media(max-height'); i1=h.index('\n',i0)
h=h[:i0]+"""#modes{position:fixed;left:12px;right:12px;top:calc(72px + env(safe-area-inset-top));display:flex;gap:6px}#modes button{max-width:none}
#acts button,#views button{font-size:14px}
@media(max-height:500px){#modes{left:auto;right:calc(14px + env(safe-area-inset-right));top:12px;width:330px}nav{display:flex;justify-content:space-between;padding:0 calc(14px + env(safe-area-inset-right)) calc(12px + env(safe-area-inset-bottom)) calc(14px + env(safe-area-inset-left))}nav div{flex:0 1 auto}nav button{min-width:62px}#views button{min-width:52px}}"""+h[i1:]
open(S+'site/index.html','w').write(h)
