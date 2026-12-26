"""用定案的標準身體做「並排比較」頁：兩段同時播、同角度；直式上下排、橫式左右排，也能單看一段。
python3 cmpnew.py 標準身體試看頁資料夾 輸出 標題 副標 段=名稱 段=名稱
先用 real/dbl_merge.py 把新段烘進試看頁的 duo_takes.json。兩段的打中時間要一樣，並排才看得出差別。"""
import sys,os,json,re,glob,shutil
src,out,title,sub_,*L=sys.argv[1:]; N=[x.split('=') for x in L]; os.makedirs(out,exist_ok=True)
for f in glob.glob(src+'/*'): # 只留第一組選手用的檔，其他選手（a h p 資料夾）不帶
    b=os.path.basename(f)
    if os.path.isfile(f) and b not in('duo_takes.json','index.html','y2app.js'):
        p=f'{out}/{b}'; os.path.lexists(p) and os.remove(p); shutil.copy(f,p)
d=json.load(open(src+'/duo_takes.json')); keep={'low_m','low_t','high_m','mid_t'}|{k+s for k,_ in N for s in('_m','_t')} # 前四段是載入時校正脖子要用的
first=N[0][0]+'_t'; d['takes']={k:d['takes'][k] for k in sorted(keep,key=lambda k:k!=first)}
for s in('_m','_t'): # 舊格式的打中時間 [秒,力道] 換成這頁用的格式
    for k,_ in N:
        D=d['takes'][k+s]
        if isinstance(D['hits'][0],list): D['hits']=[dict(st=k,t=h[0],w=0,l=n,p='head',lv=1,bl=0) for h,n in zip(D['hits'],[h['l'] for h in d['takes'][N[0][0]+s]['hits']])]
json.dump(d,open(out+'/duo_takes.json','w'),separators=(',',':'))
a=open(src+'/y2app.js').read()
def sub(o,n):
    global a
    assert a.count(o)==1,(a.count(o),o); a=a.replace(o,n)
sub("const camera = T => { const a = cam.aspect = innerWidth / innerHeight,","""/* 並排：每段有自己的時鐘和特效，畫面切兩塊，同一組人輪流擺姿勢、各畫一次 */
let AR = 0, DUO = 1; const LBL = [...document.querySelectorAll('.lb')], SEGS = LBL.map(e => ({ mv: e.dataset.k, s: [0, -1, null, 0, 0] }));
const panes = () => { const W = innerWidth, H = innerHeight, land = W > H, t = document.querySelector('header').getBoundingClientRect().bottom + 6, b = document.querySelector('nav').getBoundingClientRect().top - 4; return SEGS.map((_, i) => land ? [W / 2 * i, t, W / 2 - 2, b - t] : [0, t + (b - t) / 2 * i, W, (b - t) / 2 - 2]); };
const swap = (s, fn) => { const o = [TK, D, now, last, imp, stop, rush]; TK = s.mv + '_' + TK.split('_')[1]; D = MO.takes[TK]; seat(); [now, last, imp, stop, rush] = s.s; fn(); s.s = [now, last, imp, stop, rush]; [TK, D, now, last, imp, stop, rush] = o; };
const eachPane = fn => { const P = panes(); R.setScissorTest(true); SEGS.forEach((s, i) => { const [x, y, w, h] = P[i]; LBL[i].style.cssText = `left:${x + 10}px;top:${y + 6}px`; R.setViewport(x, innerHeight - y - h, w, h); R.setScissor(x, innerHeight - y - h, w, h); AR = w / h; swap(s, () => { fn(i); draw(); }); AR = 0; }); R.setScissorTest(false); R.setViewport(0, 0, innerWidth, innerHeight); };
const stepAll = d => { const sd = snd; eachPane(i => { snd = i ? sd : null; step(d); snd = sd; }); now = SEGS[0].s[0]; }, seekAll = t => { now = t; for (const s of SEGS) s.s = [t, t, null, 0, 0]; eachPane(() => frz(Math.min(t, (D.n - 1) / 60))); };
const camera = T => { const a = cam.aspect = AR || innerWidth / innerHeight,""")
sub("land || cln ? cam.clearViewOffset()","cam.zoom = AR ? 1.55 : 1; land || cln || AR ? cam.clearViewOffset()")
sub("cam.rotateZ(sd * push * .022);","cam.rotateZ(sd * push * .022); if (AR) cam.rotateX(-.03);")
sub("let w = Math.round(innerWidth * d), h = Math.round(innerHeight * d); if (MD == 2)","const p0 = DUO ? panes()[0] : [0, 0, innerWidth, innerHeight]; let w = Math.round(p0[2] * d), h = Math.round(p0[3] * d); if (MD == 2)")
a=a.replace("b.dataset.t == mv)","b.dataset.t == (DUO ? 'all' : mv))); document.documentElement.classList.toggle('all', !!DUO",1)
sub("if (b.dataset.t || b.dataset.w) { const [mv, wh] = TK.split('_'); pick((b.dataset.t || mv) + '_' + (b.dataset.w || wh)); play = 1; }","if (b.dataset.t || b.dataset.w) { const [mv, wh] = TK.split('_'); if (b.dataset.t) DUO = +(b.dataset.t == 'all'); pick((DUO || !b.dataset.t ? mv : b.dataset.t) + '_' + (b.dataset.w || wh)); if (DUO) for (const s of SEGS) s.s = [0, -1, null, 0, 0]; sizeHD(); R.setClearColor(0x15171c, 1); R.setRenderTarget(null); R.clear(); play = 1; }")
sub("last = now; frz(Math.min(now, (D.n - 1) / 60)); ui(); });","last = now; if (DUO) seekAll(now); else frz(Math.min(now, (D.n - 1) / 60)); ui(); });")
sub("cl(o0 - (e.clientX - px) / innerWidth * 2.4, -1.4, 1.4); if (!play)","cl(o0 - (e.clientX - px) / innerWidth * 2.4, -1.4, 1.4); if (!play && !DUO)")
sub("if (play) step(d); draw(); });","if (DUO) { if (play) stepAll(d); else eachPane(() => camera(Math.min(now, (D.n - 1) / 60))); return; } if (play) step(d); draw(); });")
sub("ready = 1; frz(0); draw();","ready = 1; ui(); sizeHD(); if (DUO) seekAll(0); else { frz(0); draw(); }")
sub("window.__g = {","window.__g = { all(t, o = 0) { window.HOLD_ = 1; DUO = 1; orb = o; sizeHD(); seekAll(t); }, tick(d) { DUO ? stepAll(d) : (step(d), draw()); return now; },")
open(out+'/y2app.js','w').write(a)
h=open(src+'/index.html').read()
h=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',h); h=re.sub(r'<meta name="claude:search"[^>]*>','',h)
h=re.sub(r'<div class="st".*?</div>',f'<header><h1>{title}</h1><p>{sub_}</p></header>'+''.join(f'<span class="lb" data-k="{k}">{n}</span>' for k,n in N),h,count=1,flags=re.S)
h=re.sub(r'<div class="mv">.*?</div>','<div class="mv"><button data-t="all">並排</button>'+''.join(f'<button data-t="{k}">{n}</button>' for k,n in N)+'</div>',h,count=1,flags=re.S)
h=re.sub(r'<div id="pk".*?</div></div>\n','',h,count=1,flags=re.S); h=re.sub(r'<script>self\.PK0=.*?</script>\n','<script>self.PK0=""</script>\n',h,count=1,flags=re.S)
h=h.replace('</style>','#hud,#ko{display:none!important}.lb{position:fixed;display:none;padding:1px 8px;border-radius:4px;background:#15171ccc;font-size:14px;font-weight:700;pointer-events:none}.all .lb{display:block}@media(max-height:500px){.mv{grid-template-columns:repeat(3,1fr)!important}header{padding-top:8px}header p{display:none}h1{font-size:16px}}</style>',1)
open(out+'/index.html','w').write(h)
