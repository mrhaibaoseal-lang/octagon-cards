"""把試看頁變成「並排比較」頁：第一個按鈕同時播全部段落（直式上下排、橫式左右排），其他按鈕單看一段。
python3 trio.py 來源 輸出 標題 段=名稱 …　（先用 mkpage.py 做出基本頁，再改 app.js 和 index.html）"""
import sys,re,subprocess,os
src,out,title,*L=sys.argv[1:]; D=os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable,f'{D}/mkpage.py',src,out,title,*L],check=True); N=[x.split('=') for x in L]
p=f'{out}/app.js'; a=open(p).read()
def sub(o,n):
    global a
    assert a.count(o)==1,(a.count(o),o); a=a.replace(o,n)
sub("cam.aspect = innerWidth / innerHeight","cam.aspect = AR || innerWidth / innerHeight")
sub("let KX = 1, CX = 0, CY = .9;","""let KX = 1, CX = 0, CY = .9;
/* 並排：每段有自己的時鐘，都播完才一起重來；畫面切成幾塊，同一組人輪流擺姿勢、各畫一次 */
let AR = 0, ALL = 1; const LB = [...document.querySelectorAll('.lb')], ST = LB.map(e => ({ k: e.dataset.k, now: 0, hs: 0, last: 0 })), CW = [0, 0];
const swap = (s, fn) => { const o = [TK, D, now, hs, last]; TK = s.k; D = MO.takes[s.k]; now = s.now; hs = s.hs; last = s.last; fn(); s.now = now; s.hs = hs; s.last = last; [TK, D, now, hs, last] = o; };
const panes = () => { const W = innerWidth, H = innerHeight, land = W > H, t = document.querySelector('header').getBoundingClientRect().bottom + 8, b = document.querySelector('nav').getBoundingClientRect().top - 4, n = ST.length; return ST.map((_, i) => land ? [W / n * i, t, W / n - 3, b - t] : [0, t + (b - t) / n * i, W, (b - t) / n - 3]); };
const drawAll = () => { const P = panes(); R.setScissorTest(false); R.setViewport(0, 0, innerWidth, innerHeight); R.setClearColor(0x15171c, 1); R.clear(); R.setScissorTest(true); ST.forEach((s, i) => { const [x, y, w, h] = P[i], Y = innerHeight - y - h; LB[i].style.cssText = `left:${x + 10}px;top:${y + 6}px`; R.setViewport(x, Y, w, h); R.setScissor(x, Y, w, h); swap(s, () => { AR = w / h; show(Math.min(now, (D.n - 1) / 60)); shot(Math.min(now, (D.n - 1) / 60)); cam.zoom = 1.36; cam.rotateX(-.04); cam.updateProjectionMatrix(); R.render(SB, cam); cam.zoom = 1; AR = 0; }); }); R.setScissorTest(false); R.setViewport(0, 0, innerWidth, innerHeight); };
const lenAll = () => Math.max(...ST.map(s => (MO.takes[s.k].n - 1) / 60)) + 1.1;
let nowA = 0; const stepAll = d => { if (play) { nowA += d * (slow ? .3 : 1); for (const s of ST) swap(s, () => { adv(d); if (snd && s.k == SK) for (const [h, k, g] of D.snd || []) if (h > last && h <= now) snd.play(k, g); last = now; }); if (nowA >= lenAll() + .2) seekAll(0); } $('bar').value = nowA / lenAll() * 1000; $('fade').style.opacity = 0; };
const seekAll = t => { nowA = t; for (const s of ST) { s.now = s.last = t; s.hs = 0; } }, SK = ST.at(-1).k;""")
# 時鐘前進抽出來共用
sub("if (play) { let left = d; if (hs > 0)","if (ALL) return stepAll(d); if (play) { adv(d); if (now >= RL()) { now = 0; last = 0; hs = 0; } } frame(now); };\nconst adv = d => { { let left = d; if (hs > 0)")
sub("now = b; if (now >= RL()) { now = 0; last = 0; hs = 0; } } frame(now); };","now = b; } };")
sub("step(d); R.render(SB, cam); });","step(d); if (ALL) drawAll(); else R.render(SB, cam); });")
sub("b.dataset.t == TK)","b.dataset.t == (ALL ? 'all' : TK))); document.documentElement.classList.toggle('all', !!ALL")
sub("{ pick(b.dataset.t); play = 1; }","{ ALL = +(b.dataset.t == 'all'); if (ALL) seekAll(0), ui(); else pick(b.dataset.t); play = 1; }")
sub("play = 0; now = +$('bar').value / 1000 * RL(); last = now; ui();","play = 0; if (ALL) seekAll(+$('bar').value / 1000 * lenAll()); else { now = +$('bar').value / 1000 * RL(); last = now; } ui();")
sub("ready = 1; frame(0); R.render(SB, cam);","ready = 1; ui(); if (ALL) drawAll(); else { frame(0); R.render(SB, cam); }")
sub("set(k, t, o = 0) {","all(t, o = 0) { window.HOLD_ = 1; ALL = 1; orb = o; ui(); seekAll(t); drawAll(); }, set(k, t, o = 0) { ALL = 0;")
open(p,'w').write(a)
p=f'{out}/index.html'; h=open(p).read()
h=h.replace('<div class="mv">','<div class="mv"><button data-t="all">並排</button>',1).replace('<div id="ui">',''.join(f'<span class="lb" data-k="{k}">{n}</span>' for k,n in N)+'<div id="ui">',1)
h=h.replace('</style>','.lb{position:fixed;display:none;padding:1px 8px;border-radius:4px;background:#15171ccc;font-size:14px;font-weight:700;pointer-events:none}.all .lb{display:block}</style>',1)
open(p,'w').write(h)
