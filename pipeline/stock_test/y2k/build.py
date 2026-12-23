"""把正式版對打試看頁（site/drapp.js）改成可切換 2000 年主機風的版本：python3 build.py → site/y2.html、site/y2app.js"""
import os,shutil,glob
H=os.path.dirname(os.path.abspath(__file__))+'/'; S='/tmp/w/site/'
def sub(t,*rs):
    for a,b,n in rs: assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
    return t
s=open(S+'drapp.js').read(); Y=open(H+'y2k.js').read()
s=sub(s,('R.render(SB, cam)','draw()',s.count('R.render(SB, cam)')),
 ("Promise.all([js('duo_takes.json'), loadWho('t'), loadWho('m')])",Y+"Promise.all([js('duo_takes.json'), loadWho('t'), loadWho('m'), loadY(), document.fonts ? document.fonts.load('italic 700 34px \"Chakra Petch\"').catch(() => 0) : 0])",1),
 ("pick(Object.keys(MO.takes)[0]); ready = 1;","setupY(); style(1); faces(); sizeY(); pick(Object.keys(MO.takes)[0]); ready = 1;",1),
 ("trailAt(T); camera(T); fx(); };\nconst sfx","trailAt(T); camera(T); fx(); hud(T); };\nconst sfx",1),
 ("camera(T); fx(); $('bar').value","camera(T); fx(); hud(T); $('bar').value",1),
 ("const vo = imp && H == 2 ?","const vo = imp && H == 2 && !Y2 ?",1),
 ("R.setSize(innerWidth, innerHeight, false); };","R.setSize(innerWidth, innerHeight, false); if (ready) { sizeY(); if (!play) camera(Math.min(now, (D.n - 1) / 60)); } };",1),
 ("if (b.id == 'play') play","if (b.dataset.y) { style(b.dataset.y); if (!play) frz(Math.min(now, (D.n - 1) / 60)); } if (b.id == 'play') play",1),
 ("UF[imp.o.i].value = (H ? .34 : .20)","UF[imp.o.i].value = (Y2 ? .10 : H ? .34 : .20)",1),
 ("window.__g = {","window.__g = { style, faces, get FACE() { return FACE; },",1))
open(S+'y2app.js','w').write(s)
h=open(S+'dr.html').read(); i=h.index('<header>'); j=h.index('</header>')+9
HUD='''<div class="st" role="group" aria-label="畫面風格"><button data-y="1">2000 年主機</button><button data-y="0">現在手繪</button></div><div id="hud" aria-hidden="true"><div class="p"><img id="f0" alt=""><div><b id="n0"></b><i><u id="l0"></u><s id="h0"></s></i></div></div><div class="t"><em>ROUND 1</em><strong id="tm">5:00</strong></div><div class="p r"><img id="f1" alt=""><div><b id="n1"></b><i><u id="l1"></u><s id="h1"></s></i></div></div></div><div id="ko" aria-hidden="true">K.O.</div>'''
CSS='''
.st{position:fixed;left:0;right:0;top:calc(8px + env(safe-area-inset-top));display:flex;justify-content:center;gap:0}.st button{flex:none;width:124px;min-height:44px;font-size:14px;background:#1c1f27d0;color:var(--dim);border-radius:0}.st button:first-child{border-radius:4px 0 0 4px}.st button:last-child{border-radius:0 4px 4px 0}
#hud,#ko{display:none;position:fixed;pointer-events:none;font-family:"Chakra Petch",Arial,sans-serif;font-style:italic}.y2 #hud{display:grid}
#hud{left:8px;right:8px;top:calc(62px + env(safe-area-inset-top));grid-template-columns:1fr 62px 1fr;gap:4px;align-items:start;max-width:760px;margin:auto}
.p{display:flex;gap:5px;align-items:flex-end}.p>div{flex:1}.r{flex-direction:row-reverse}.r b{text-align:right}.p img{flex:none;width:44px;height:44px;border:2px solid #d8deea;outline:1px solid #000;image-rendering:pixelated;background:#222}.p b{display:block;font-size:14px;line-height:1.1;font-weight:700;color:#fff;text-shadow:1px 1px 0 #000,2px 2px 0 #0009;margin-bottom:3px}
.p i{display:block;position:relative;height:15px;background:#200407;border:2px solid #d8deea;outline:1px solid #000;transform:skewX(-14deg);overflow:hidden}.p.r i{transform:skewX(14deg)}.p u,.p s{position:absolute;inset:0;transform-origin:100% 0}.r u,.r s{transform-origin:0 0}.p u{background:#fff2c0}.p s{background:linear-gradient(#ffef9a,#f6b91c 45%,#c86a00 50%,#ffc23a)}.p s.low{background:linear-gradient(#ffb09a,#e8301c 45%,#8e0a04 50%,#ff5a3a)}
.t{text-align:center;color:#fff;text-shadow:1px 1px 0 #000,2px 2px 0 #0009}.t em{display:block;font-size:13px;line-height:1.1;font-weight:700;color:#ffd24a;white-space:nowrap}.t strong{font-size:24px;line-height:1.05;font-weight:700}
#ko{left:0;right:0;top:15.5%;text-align:center;font-size:min(24vw,16vh);line-height:1;font-weight:700;opacity:0;padding-right:.08em;background:linear-gradient(#fff 22%,#ffd24a 46%,#b3400a 52%,#ffdf7a 78%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(3px 3px 0 #000)}.y2 #ko{display:block}
.st button[aria-pressed=true]{background:var(--on);color:#1b1408}.y2 nav button{border-radius:0}@media(max-height:500px){.st{justify-content:flex-start;left:12px;top:8px}.st button{width:104px;min-height:40px;font-size:13px}#hud{left:228px;right:264px;top:8px}.p img{display:none}#ko{left:12px;right:auto;top:30%;font-size:88px}}
</style>'''
h=h[:i]+HUD+h[j:]; h=h.replace('</style>',CSS,1); h=sub(h,('./drapp.js','./y2app.js',1),('Makhachev 對 Topuria','2000 年主機風對打',h.count('Makhachev 對 Topuria')))
import re
h=re.sub(r'(name="claude:search" content=)".*?"',r'\1"2000 年前後主機格鬥遊戲畫風的 Makhachev 對 Topuria 對打試看：低面數選手、照片貼圖、血條、看台閃光燈，可一鍵切回手繪風對照。有低踢、中踢、高踢、格擋、被擊倒，可慢動作、拖時間條、換角度。"',h)
h=h.replace('<style>','<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Chakra+Petch:ital,wght@1,700&display=swap">\n<style>',1)
open(S+'y2.html','w').write(h)
for f in glob.glob(H+'out/*.webp')+[H+'low.bin',H+'low.json']: shutil.copy(f,S)
