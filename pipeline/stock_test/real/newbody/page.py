"""試看頁加選手選單：python page.py 試看頁資料夾 輸出資料夾
讀線上版的 y2app.js、index.html（build.py 的輸出），加上 PICK 裡的選手。每位的檔案放自己的子資料夾（檔名跟他頂替的位置相同），
只載入選到的兩位；沒選新選手時，載入的檔案和原本完全一樣。右架站 t 的位置、左架站 m 的位置，動作檔不用改。
每位的檔案來自 pair.py 做好的 site_<紅><藍>/。"""
import sys,os,re,json,shutil; IN,OUT=[p.rstrip('/')+'/' for p in sys.argv[1:3]]
PICK={'h':('t','site_hp'),'a':('t','site_ap'),'p':('m','site_hp')}; W=os.environ.get('WD','/tmp/w/'); C=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'body.json')))
if os.path.abspath(IN)!=os.path.abspath(OUT): shutil.rmtree(OUT,ignore_errors=True); shutil.copytree(IN,OUT)
js=open(OUT+'y2app.js').read(); ht=open(OUT+'index.html').read(); FT={}
def sub(t,a,b,n=1): assert t.count(a)==n,(t.count(a),a[:80]); return t.replace(a,b)
KEEP=os.environ.get('KEEP')   # 上一版試看頁資料夾：沿用裡面三位的檔案，只換上 UP 資料夾（out_real、site）裡升級過的皮膚和關節修正
for K,(s,d) in PICK.items():
    if KEEP:
        shutil.rmtree(OUT+K,ignore_errors=True); shutil.copytree(f'{KEEP}/{K}',OUT+K); FT[K]=json.loads(re.search(r'const FT = (\{.*\});',open(f'{KEEP}/y2app.js').read()).group(1))[K]
        for n in('Body','BodyN','BodyM'): shutil.copyfile(f'{W}out_real/n{K}r_{n}.webp',f'{OUT}{K}/n{s}r_{n}.webp')
        for x in('json','bin'): shutil.copyfile(f'{W}site/nc_{K}.{x}',f'{OUT}{K}/nc_{s}.{x}')
        if os.path.exists(f'{W}site/nb_{K}.bin'): shutil.copyfile(f'{W}site/nb_{K}.bin',f'{OUT}{K}/nb_{s}.bin')   # legs.py 改過小腿形狀的身體
        FT[K]['files']=sorted(os.listdir(OUT+K)); continue
    S=W+d+'/'; os.makedirs(OUT+K,exist_ok=True); fs=[f for f in sorted(os.listdir(S)) if not os.path.islink(S+f) and f not in('y2app.js','duo_takes.json') and re.match(rf'(n[bc]_{s}\.|hf_{s}\.|n?{s}(r|h)?[_.])',f)]
    for f in fs: shutil.copyfile(S+f,OUT+K+'/'+f)
    q=open(S+'y2app.js').read(); g=lambda n:json.loads(re.search(rf'\b{n} = (\{{"[^}}]*\}})',q).group(1))
    FT[K]=dict(s=s,name=C[K]['name'],sc=C[K]['sc'],nk=g('NK_')[s],cards=g('const CARDS')[s],files=fs); print(K,len(fs),'檔',round(sum(os.path.getsize(S+f) for f in fs)/1e6,1),'MB')
js=sub(js,"const CARDS = { m: 1, t: 1 }, REAL","""// 選手選單：網址 #t-代號-m-代號；沒寫就是 Topuria、Makhachev
for (const s in PK) { WHO[s].sc = PK[s].sc; CFG[s].name = PK[s].name; }
const NK_ = Object.fromEntries(Object.entries(PK).map(([s, f]) => [s, f.nk])), CARDS = { m: PK.m ? PK.m.cards : 1, t: PK.t ? PK.t.cards : 1 }, REAL""")
js=sub(js,"nk: RL ? '#cb9a80'","nk: NK_[k] ? NK_[k] : RL ? '#cb9a80'",2)
i=[m.end() for m in re.finditer(r"^import [^\n]*;[ \t]*$",js,re.M)][-1]
js=js[:i]+"\nconst FT = "+json.dumps(FT,ensure_ascii=False)+""";
const PK = {}; for (const [, s, k] of self.PK0.matchAll(/\\b([tm])-(\\w+)/g)) if (FT[k] && FT[k].s == s) PK[s] = FT[k], FT[k].k = k;
const own = u => { const f = u.split('?')[0].split('/').pop(); for (const s in PK) if (PK[s].files.includes(f)) return './' + PK[s].k + '/' + f; return u; };   // 選到的選手有自己的檔就換過去
const fetch = (u, ...a) => window.fetch(typeof u == 'string' ? own(u) : u, ...a); THREE.DefaultLoadingManager.setURLModifier(own);
"""+js[i:]
NM={'':('TOPURIA','MAKHACHEV')}; nm=lambda k:FT[k]['name'].title()
ht=sub(ht,'<button data-y="1">2000 年</button></div>','<button data-y="1">2000 年</button><button id="who" aria-expanded="false">選手</button></div>')
row=lambda s,o:''.join(f'<button data-s="{s}" data-k="{k}">{n}</button>' for k,n in o)
ht=sub(ht,'<div id="load">','<div id="pk" role="dialog" aria-label="選手" hidden><h2>紅方（左架）</h2><div>'+row('m',[('','Makhachev')]+[(k,nm(k)) for k in FT if FT[k]['s']=='m'])+'</div><h2>藍方（右架）</h2><div>'+row('t',[('','Topuria')]+[(k,nm(k)) for k in FT if FT[k]['s']=='t'])+'</div><div><button id="pkx">取消</button><button id="pkg">換上</button></div></div>\n<div id="load">')
ht=sub(ht,'</style></head>','''#pk{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);width:min(420px,calc(100vw - 24px));padding:16px;background:#1c1f27;border-radius:8px;box-shadow:0 8px 40px #000a;z-index:5}#pk[hidden]{display:none}#pk h2{margin:0 0 8px;font-size:14px;font-weight:600;color:var(--dim)}#pk div{display:flex;gap:6px;margin-bottom:14px}#pk div:last-child{margin:0}#pk button{max-width:none;border-radius:4px}#pkg{background:var(--on);color:#1b1408}
</style></head>''')
ht=sub(ht,'<script>if(location.hash=="#clean")','''<script>self.PK0=location.hash;if(!/\\b[tm]-\\w/.test(PK0))try{PK0=sessionStorage.getItem("pick")||""}catch{}
(()=>{const q=i=>document.getElementById(i),P={t:"",m:""},F='''+json.dumps({k:(v['s'],v['name'].title()) for k,v in FT.items()})+''';for(const [,s,k] of self.PK0.matchAll(/\\b([tm])-(\\w+)/g))if(F[k]&&F[k][0]==s)P[s]=k;
const N={...P},bs=[...document.querySelectorAll("#pk [data-s]")],show=()=>bs.forEach(b=>b.setAttribute("aria-pressed",N[b.dataset.s]==b.dataset.k)),open=v=>{q("pk").hidden=!v;q("who").setAttribute("aria-expanded",v);if(v){Object.assign(N,P);show()}};
q("who").onclick=()=>open(q("pk").hidden);q("pkx").onclick=()=>open(false);bs.forEach(b=>b.onclick=()=>{N[b.dataset.s]=b.dataset.k;show()});
q("pkg").onclick=()=>{if(N.t==P.t&&N.m==P.m)return open(false);const h=["t","m"].filter(s=>N[s]).map(s=>s+"-"+N[s]).join("-");try{sessionStorage.setItem("pick",h)}catch{}history.replaceState(null,"",location.pathname+location.search+(h?"#"+h:""));location.reload()};
for(const s of "tm")if(P[s])document.querySelector(`.wh [data-w=${s}]`).textContent=F[P[s]][1]+" 出手";
if(P.t||P.m)document.querySelectorAll('.st [data-b="0"],.st [data-y="1"]').forEach(b=>b.hidden=true)})()</script>
<script>if(location.hash=="#clean")''')   # 舊身體、2000 年只有原本兩位有
open(OUT+'y2app.js','w').write(js); open(OUT+'index.html','w').write(ht)
