"""把正式版對打試看頁（site/drapp.js）改成可切換 2000 年主機風的版本：python3 build.py → site/y2.html、site/y2app.js"""
import os,shutil,glob,json
H=os.path.dirname(os.path.abspath(__file__))+'/'; S='/tmp/w/site/'
def sub(t,*rs):
    for a,b,n in rs: assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
    return t
s=open(S+'drapp.js').read(); Y=open(H+'y2k.js').read().replace('/*fighters.json*/{}',json.dumps(json.load(open(H+'fighters.json')),ensure_ascii=False))+open(H+'hd.js').read()
Y=sub(Y,('if (!Y2) return R.render(SB, cam);','if (MD > 1) return drawHD(); if (!Y2) return R.render(SB, cam);',1))
s=sub(s,('R.render(SB, cam)','draw()',s.count('R.render(SB, cam)')),
 ("Promise.all([js('duo_takes.json'), loadWho('t'), loadWho('m')])",Y+"Promise.all([js('duo_takes.json'), loadWho('t'), loadWho('m'), loadY(), loadHD(), document.fonts ? document.fonts.load('italic 700 34px \"Chakra Petch\"').catch(() => 0) : 0])",1),
 ("pick(Object.keys(MO.takes)[0]); ready = 1;","setupY(); setupHD(); arenaHD(2); arenaHD(3); NEWB = 0; facesAll(); NEWB = 1; setStyle(3); sizeY(); pick(Object.keys(MO.takes)[0]); ready = 1;",1),
 ("trailAt(T); camera(T); fx(); };\nconst sfx","trailAt(T); camera(T); fx(); fxHD(); hud(T); };\nconst sfx",1),
 ("camera(T); fx(); $('bar').value","camera(T); fx(); fxHD(); hud(T); $('bar').value",1),
 ("const vo = imp && H == 2 ?","const vo = imp && H == 2 && !MD ?",1),
 ("R.setSize(innerWidth, innerHeight, false); };","R.setSize(innerWidth, innerHeight, false); if (ready) { sizeY(); if (MD > 1) sizeHD(); if (!play) camera(Math.min(now, (D.n - 1) / 60)); } };",1),
 ("if (b.id == 'play') play","if (b.dataset.y) { if (b.dataset.b) NEWB = +b.dataset.b; setStyle(b.dataset.y); if (!play) frz(Math.min(now, (D.n - 1) / 60)); } if (b.id == 'play') play",1),
 ("UF[imp.o.i].value = (H ? .34 : .20)","UF[imp.o.i].value = (MD ? [0, .10, .05, 0][MD] : H ? .34 : .20)",1),
 ("window.__g = {","window.__g = {"+(" tune: s => eval(s)," if os.environ.get("DEV") else "")+" style: setStyle, body: setBody, shn: v => { SITR = v; }, HL, get FACE() { return FACE; },",1))
s=sub(s,('land ? 2.7 : 2.25 + (','land ? 2.7 : 2.25 + (D.mw ? .9 * L1(D.mw, x, 1, 0) : 0) + (',1))   # 直式畫面：兩人拉開時照動作檔裡抹平過的 mw 放寬
# 喉嚨的法線：手繪版故意不讓它朝下，寫實打光會變成亮斑；平滑範圍放大，下巴到脖子的明暗才連續
s=sub(s,('rest, S = .022','rest, S = .05',1),('Math.max(o.y, .24)','Math.max(o.y, -.15)',1))
# 手指資料每格有 10 個數字（左右手各 5 指）；舊的讀法當成 2 個，會讀到別格的手指，手型亂跳
s=sub(s,('L1(A.g, x, 2, j)','(A.g.length > D.n * 5 ? L1(A.g, x, 10, j * 5 + k) : L1(A.g, x, 2, j))',1))
# 沒有手指資料的招要把手握回拳頭，不然播過十字固後手指會一直張開
s=sub(s,("j * 5 + k) : L1(A.g, x, 2, j)) / 100))); f.w.updateMatrixWorld(true); }","j * 5 + k) : L1(A.g, x, 2, j)) / 100))); f.w.updateMatrixWorld(true); } else if (f.hd) { ['Left', 'Right'].forEach(s => fingers(f, s, [0, 0, 0, 0, 0])); f.w.updateMatrixWorld(true); }",1))
s=sub(s,('NB = fixNeck(b.scene, rest, [bh, bs])',"NB = (b.scene.traverse(o => { if (o.isSkinnedMesh) { let p = o; while (p && !/^(Body|Head)/.test(p.name)) p = p.parent; if (p && /^Head/.test(p.name) && !p.isBone) W.raw = Object.fromEntries(['position', 'normal', 'skinIndex', 'skinWeight'].map(n => [n, o.geometry.attributes[n].clone()])); } }), fixNeck(b.scene, rest, [bh, bs]))",1))
_c="const i = await createImageBitmap(await r.blob(), { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(i);"; assert s.count(_c)==1
s=s.replace(_c,"let i = await createImageBitmap(await r.blob(), { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); if (i.width > 2048 && navigator.maxTouchPoints > 1) { const k = await createImageBitmap(i, { resizeWidth: 2048, resizeHeight: 2048, resizeQuality: 'high' }); i.close(); i = k; } /* 手機的貼圖縮到 2K，4K 太吃記憶體 */ const t = new THREE.Texture(i);")
open(S+'y2app.js','w').write(s)
h=open(S+'dr.html').read(); i=h.index('<header>'); j=h.index('</header>')+9
HUD='''<div class="st" role="group" aria-label="畫面風格"><button data-y="3" data-b="1">新身體</button><button data-y="3" data-b="0">舊身體</button><button data-y="1">2000 年</button></div><div id="hud" aria-hidden="true"><div class="p"><img id="f0" alt=""><div><b id="n0"></b><i><u id="l0"></u><s id="h0"></s></i></div></div><div class="t"><em>ROUND 1</em><strong id="tm">5:00</strong></div><div class="p r"><img id="f1" alt=""><div><b id="n1"></b><i><u id="l1"></u><s id="h1"></s></i></div></div></div><div id="ko" aria-hidden="true">K.O.</div>'''
CSS='''
.st{position:fixed;left:0;right:0;top:calc(8px + env(safe-area-inset-top));display:flex;justify-content:center;gap:0}.st button{flex:none;width:min(92px,24vw);padding:0;min-height:44px;font-size:14px;background:#1c1f27d0;color:var(--dim);border-radius:0}.st button:first-child{border-radius:4px 0 0 4px}.st button:last-child{border-radius:0 4px 4px 0}
#hud,#ko{display:none;position:fixed;pointer-events:none;font-family:"Chakra Petch",Arial,sans-serif;font-style:italic}.y2 #hud{display:grid}
#hud{left:8px;right:8px;top:calc(62px + env(safe-area-inset-top));grid-template-columns:1fr 62px 1fr;gap:4px;align-items:start;max-width:760px;margin:auto}
.p{display:flex;gap:5px;align-items:flex-end}.p>div{flex:1}.r{flex-direction:row-reverse}.r b{text-align:right}.p img{flex:none;width:44px;height:44px;border:2px solid #d8deea;outline:1px solid #000;image-rendering:pixelated;background:#222}.p b{display:block;font-size:14px;line-height:1.1;font-weight:700;color:#fff;text-shadow:1px 1px 0 #000,2px 2px 0 #0009;margin-bottom:3px}
.p i{display:block;position:relative;height:15px;background:#200407;border:2px solid #d8deea;outline:1px solid #000;transform:skewX(-14deg);overflow:hidden}.p.r i{transform:skewX(14deg)}.p u,.p s{position:absolute;inset:0;transform-origin:100% 0}.r u,.r s{transform-origin:0 0}.p u{background:#fff2c0}.p s{background:linear-gradient(#ffef9a,#f6b91c 45%,#c86a00 50%,#ffc23a)}.p s.low{background:linear-gradient(#ffb09a,#e8301c 45%,#8e0a04 50%,#ff5a3a)}
.t{text-align:center;color:#fff;text-shadow:1px 1px 0 #000,2px 2px 0 #0009}.t em{display:block;font-size:13px;line-height:1.1;font-weight:700;color:#ffd24a;white-space:nowrap}.t strong{font-size:24px;line-height:1.05;font-weight:700}
#ko{left:0;right:0;top:15.5%;text-align:center;font-size:min(24vw,16vh);line-height:1;font-weight:700;opacity:0;padding-right:.08em;background:linear-gradient(#fff 22%,#ffd24a 46%,#b3400a 52%,#ffdf7a 78%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(3px 3px 0 #000)}.y2 #ko{display:block}
.st button[aria-pressed=true]{background:var(--on);color:#1b1408}.y2 nav button{border-radius:0}@media(max-height:500px){.st{display:grid;grid-template-columns:100px 100px;justify-content:start;left:12px;right:auto;top:8px}.st button{width:100px;min-height:40px;font-size:13px;border-radius:0!important}#hud{left:228px;right:264px;top:8px}.p img{display:none}#ko{left:12px;right:auto;top:30%;font-size:88px;transform-origin:0 50%}}

.s2 .p img,.s3 .p img{image-rendering:auto}.s2 #hud,.s2 #ko{font-style:normal}.s2 .p img{border:1px solid #cfd3d8;border-radius:3px}.s2 .p i{transform:none;height:11px;border:1px solid #cfd3d8;background:#0b0c0ecc;border-radius:2px}.s2 .p u{background:#d9d2c0}.s2 .p s{background:linear-gradient(#f3f5f7,#aeb6bf 48%,#6f7882 52%,#a9b1ba)}.s2 .p s.low{background:linear-gradient(#ff9a86,#c8281a 48%,#7c0d06 52%,#c23324)}.s2 .t{background:linear-gradient(#3a3f46e0,#0c0e11e0);border:1px solid #8b929b;border-radius:3px;padding:2px 0}.s2 .t em{color:#cfd3d8;font-size:12px}.s2 .t strong{font-size:20px}
.s2 #ko{background:linear-gradient(#fff,#b9bec5 50%,#7c838c 52%,#e6e9ec);-webkit-background-clip:text;background-clip:text;filter:drop-shadow(0 2px 6px #000)}
.s3 #hud,.s3 #ko{font-family:"Barlow Condensed","Arial Narrow",Arial,sans-serif;font-style:normal}.s3 .p b,.s3 .t{text-shadow:0 1px 3px #000a}.s3 .p img{border:0;outline:0;border-radius:2px;width:40px;height:40px}.s3 .p b{font-size:16px;font-weight:600;letter-spacing:.02em}.s3 .p i{transform:none;height:5px;border:0;outline:0;background:#ffffff2e;border-radius:1px}.s3 .p u{background:#ffffff80}.s3 .p s{background:#e23b3b}.s3 .p.r s{background:#3f7bea}.s3 .p s.low{background:#ffb020}.s3 .t em{color:#fffc;font-size:13px;font-weight:600}.s3 .t strong{font-size:24px;font-weight:600;font-variant-numeric:tabular-nums}
.s3 #ko{background:none;color:#fff;font-weight:700;letter-spacing:.02em;font-size:min(20vw,14vh);filter:drop-shadow(0 2px 14px #000c)}@media(max-aspect-ratio:1/1){.s2 #ko,.s3 #ko{top:13.2%;font-size:min(15vw,8.5vh)}}.s2 nav button,.s3 nav button{border-radius:3px}
</style>'''
h=h[:i]+HUD+h[j:]; h=h.replace('</style>',CSS,1); h=sub(h,('./drapp.js','./y2app.js',1),('Makhachev 對 Topuria','寫實精細對 2000 年風',h.count('Makhachev 對 Topuria')))
import re
h=re.sub(r'(name="claude:search" content=)".*?"',r'\1"Makhachev 對 Topuria 對打的畫風對照：寫實精細和 2000 年主機風，一鍵切換。有低踢、中踢、高踢、格擋、被擊倒，可慢動作、拖時間條、換角度。"',h)
h=sub(h,('<button data-t="block">','<button data-t="back">轉身後踢</button><button data-t="block">',1),('被擊倒</button>','被擊倒</button><button data-t="dbl">雙腿抱摔</button><button data-t="gnp">騎乘砸拳</button><button data-t="tap">十字固</button>',1)).replace('</style>','.mv{display:grid!important;grid-template-columns:repeat(3,1fr);max-width:560px;width:100%;margin:auto}@media(max-height:500px){.mv{grid-template-columns:repeat(9,1fr);max-width:none}}\n</style>',1)
h=h.replace('<style>','<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Chakra+Petch:ital,wght@1,700&family=Barlow+Condensed:wght@600;700&display=swap">\n<style>',1)
open(S+'y2.html','w').write(h)
for f in glob.glob(H+'out/*.webp')+glob.glob(H+'out_hd/*.webp')+glob.glob(H+'out_real/*.webp')+[H+'mid.bin',H+'mid.json',H+'low.bin',H+'low.json']: shutil.copy(f,S)
