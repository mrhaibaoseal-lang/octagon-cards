"""試看頁：拿「寫實精細版」頁面的播放程式和新身體（UP），換上全部站立動作。python3 build.py
UP 有新版（體型改了）就換掉 UP 資料夾裡的檔案，重跑 run.sh。替換對不上會直接報錯。"""
import json,re,os,shutil,sys
H=os.path.dirname(os.path.abspath(__file__)); UP=os.environ.get('UP','/tmp/n/site'); OUT=H+'/site'
os.makedirs(OUT,exist_ok=True)
for f in os.listdir(UP):
    if f not in('duo_takes.json','index.html','y2app.js'): shutil.copy(f'{UP}/{f}',OUT)
shutil.copy(H+'/snd.json',OUT)
def sub(t,*rs):
    for a,b in rs: assert t.count(a)==1,(t.count(a),a[:90]); t=t.replace(a,b)
    return t
d=json.load(open(UP+'/duo_takes.json')); f=json.load(open(H+'/fit.json'))
base='low mid high block ko'.split()                       # 本來就有兩人版（左架對右架）的五招沿用
d['takes']={k:v for k,v in d['takes'].items() if k[:-2] in base}; d['takes'].update(f['takes'])
json.dump(d,open(OUT+'/duo_takes.json','w'),separators=(',',':'))
j=open(UP+'/y2app.js').read()
j=sub(j,
  # 單人招（進場、慶祝）：對手、他的影子和血條不出現
  ("ALL[k].w.visible = F.includes(ALL[k]); };","ALL[k].w.visible = F.includes(ALL[k]) && !(D.solo && F[1] == ALL[k]); SB.userData.sh[1].visible = !D.solo; if (window.FSH) FSH[2].visible = FSH[3].visible = !D.solo; document.documentElement.classList.toggle('solo', !!D.solo); };"),
  ("const show = T => { poseAll(T);","window.FSH = fs; const show = T => { poseAll(T);"),
  # 鏡頭：拉開距離的招（前踢、後踢）要拍得到兩個人；單人招靠近一點
  ("(land ? 2.7 : 2.25 + (D.fall","(land ? 2.7 : D.solo ? 1.5 : 2.25 + .9 * Math.max(0, Math.max(...F.flatMap(f => [at(f, 'Hips').x, at(f, 'Head').x])) - Math.min(...F.flatMap(f => [at(f, 'Hips').x, at(f, 'Head').x])) - .95) + (D.fall"),
  ("innerHeight * .125, innerWidth","innerHeight * .155, innerWidth"),
  ("return h.l.endsWith('Foot') ?","return h.l.endsWith('Knee') ? at(f, h.l.replace('Knee', 'Leg')) : h.l.endsWith('Elbow') ? at(f, h.l.replace('Elbow', 'ForeArm')) : h.l.endsWith('Foot') ?"),
  ("const ft = h.l.endsWith('Foot');","const ft = /Foot|Knee/.test(h.l);"))
open(OUT+'/y2app.js','w').write(j)
NM=[('踢','low 低踢,mid 中踢,high 高踢,teep 前踢,back 轉身後踢,heel 後旋踢'),('打','hook 勾拳,upper 上勾拳,elbow 肘擊,spinelb 轉身肘,knee 膝撞,fly 飛膝'),('防','block 格擋,check 提膝擋,slip 後仰閃躲,feint 假動作,wob 站不穩,ko 被擊倒'),('走','left 左繞步,right 右繞步,enter 進場,win 勝利慶祝')]
h=open(UP+'/index.html').read()
i=h.index('<div class="mv"'); e=h.index('</div>',i)+6; print('原本按鈕區',h[i:e][:200])
mv='<div class="cat">'+''.join(f'<button data-c="{q}">{n}</button>' for q,n in enumerate(('踢','拳肘膝','防守','移動')))+'</div>'+''.join(f'<div class="mv g{q}">'+''.join('<button data-t="%s">%s</button>'%tuple(x.split()) for x in L.split(','))+'</div>' for q,(_,L) in enumerate(NM))
mv+='<p class="cr">進場走路動捕：100STYLE（Ian Mason，CC BY 4.0）</p>'
h=h[:i]+mv+h[e:]
h=re.sub(r'<title>.*?</title>','<title>站立動作全套（新身體）</title>',h); h=re.sub(r'(name="claude:search" content=)".*?"',r'\1"Makhachev 對 Topuria 的站立動作全套，套在新身體上：踢、拳肘膝、防守、移動共 22 招，可換人出手、慢動作、拖時間條、換角度。"',h)
h=h.replace('</style>','.cr{display:none;margin:0;text-align:center;font-size:12px;color:var(--dim)}html[data-g="3"] .cr{display:block}@media(max-height:500px){html[data-g="3"] .cr{display:none}}nav .mv{display:none!important;grid-template-columns:repeat(3,1fr)!important}nav .mv button{max-width:none}@media(max-height:500px){nav .mv{grid-template-columns:repeat(6,1fr)!important}nav .mv button{min-width:0;font-size:13px;padding:0 2px}nav .cat{grid-column:1/-1}nav .cat button{min-width:0;min-height:36px}}'+''.join(f'html[data-g="{q}"] nav .g{q}{{display:grid!important}}' for q in range(4))+'.st{display:none!important}#hud{top:calc(10px + env(safe-area-inset-top))!important}.solo #hud{display:none!important}</style>',1)
h=h.replace('</body>','''<script>{const E=document.documentElement,B=[...document.querySelectorAll('[data-c]')],go=q=>{E.dataset.g=q;B.forEach(b=>b.setAttribute('aria-pressed',b.dataset.c==q))};go(0);B.forEach(b=>b.addEventListener('click',()=>{go(b.dataset.c);document.querySelector('.g'+b.dataset.c+' button').click()}))}</script></body>''')
open(OUT+'/index.html','w').write(h)
