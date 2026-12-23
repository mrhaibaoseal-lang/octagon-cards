"""建頁面：python3 cbuild.py（修正用 g.html）、--rel（試看頁 r.html）。底層直接取自「纏鬥試看」的 app.js"""
import sys; REL='--rel' in sys.argv
s=open('site/app.js').read(); top=s[:s.index('/* 雙人成對動畫試看')]; g=open('cgrap.js').read(); fx=open('fix.js' if REL else 'cfix_dev.js').read()
NM=[('press','壓上籠邊'),('knee','籠邊頂膝'),('throw','籠邊抱摔'),('turn','換位脫離'),('rise','靠籠起身')]
g=g.replace("let TK = 'lift'","let TK = 'press'")
if REL:
    g=g.replace("js('grap.json')","js('takes.json')"); i=g.index("  for (const [k, t] of Object.entries(mo.takes)) { const m"); j=g.index("\n",i)+1; g=g[:i]+g[j:]; g=g.replace("  const k0 = Object.keys(CB)[0]; F","  F"); a=g.index(" f.trk = {};"); b=g.index(" f.i = i;"); g=g[:a]+g[b:]; g=g.replace("CB[k0]['ab'[i]]","{ tracks: [], duration: 1 }")
open('site/'+('rapp.js' if REL else 'gapp.js'),'w').write(top+g.replace('/*FIX*/',fx))
h=open('site/index.html').read(); i=h.index('<div><button data-t'); j=h.index('</div></nav>')
h=h[:i]+'<div class="mv">'+''.join(f'<button data-t="{k}">{n}</button>' for k,n in NM)+'</div><div class="ct"><button id="play">暫停</button><button id="slow">慢動作</button><button id="snd">聲音</button>'+h[j:]
import re
h=re.sub(r'content="兩位.*?"','content="兩位手繪風格鬥選手在八角籠邊的雙人纏鬥動畫試看：壓上籠邊、籠邊頂膝、籠邊抱摔、換位脫離、靠籠起身。可以播放、慢動作、拖時間條、左右拖曳換角度、開聲音。"',h).replace('纏鬥試看','籠邊纏鬥試看').replace('./app.js','./rapp.js' if REL else './gapp.js').replace('</style>','.mv button{font-size:14px}.ct button{min-height:44px;background:#1c1f27d0;color:var(--dim)}@media(max-height:500px){nav{grid-template-columns:5fr 3fr!important}#bar{grid-column:1/-1}}@media(max-width:480px){.mv{flex-wrap:wrap}.mv button{flex:1 0 30%}}</style>',1)
open('site/'+('r.html' if REL else 'g.html'),'w').write(h)
