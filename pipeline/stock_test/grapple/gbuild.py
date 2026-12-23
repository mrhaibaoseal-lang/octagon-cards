s=open('site/app.js').read(); top=s[:s.index('/* 拆招試玩：每招')]
def r(a,b):
    global top; assert top.count(a)==1,(a,top.count(a)); top=top.replace(a,b)
r("const F = { s, w, B, o, pos, aim: [], hurt: [] }","const F = { s, w, B, o, pos, aim: [], hurt: [], ik, setq, setHip, upd, turn, rq }")
r("const SB = arena(true);","const SB = cage(true);")
g=open('grap.js').read(); fx=open('fix.js').read() if __import__('os').path.exists('fix.js') and '--rel' in __import__('sys').argv else open('fix_dev.js').read() if 1 else 'const poseAll = T => { poseRaw(T); F.forEach(f => f.fin()); }, prep = () => {};'
import sys,re
if '--rel' in sys.argv:
    g=g.replace("js('grap.json')","js('takes.json')"); i=g.index("  for (const [k, t] of Object.entries(mo.takes)) { const m"); j=g.index("\n",i)+1; g=g[:i]+g[j:]; g=g.replace("  const k0 = Object.keys(CB)[0]; F","  F"); a=g.index(" f.trk = {};"); b=g.index(" f.i = i;"); g=g[:a]+g[b:]; g=g.replace("CB[k0]['ab'[i]]","{ tracks: [], duration: 1 }")
open('site/'+('rapp.js' if '--rel' in sys.argv else 'gapp.js'),'w').write(top+g.replace('/*FIX*/',fx))
h=open('site/index.html').read(); i=h.index('<nav'); j=h.index('</nav>')+6
h=h[:i]+'<nav aria-label="播放"><input id="bar" type="range" min="0" max="1000" value="0" aria-label="時間"><div><button data-t="lift">抱起摔</button><button data-t="trip">絆摔</button><button data-t="rnc">裸絞</button><button data-t="tri">三角絞</button><button id="play">暫停</button><button id="slow">慢動作</button><button id="snd">聲音</button></div></nav>'+h[j:]
h=h.replace('</title>','</title>\n<meta name="claude:search" content="兩位手繪風格鬥選手在八角籠裡的雙人纏鬥動畫試看：抱起摔、絆摔、裸絞、三角絞。可以播放、慢動作、拖時間條、左右拖曳換角度、開聲音。">').replace('拆招試玩','纏鬥試看').replace('你是紅褲。打完一拳馬上按下一招，動作會接上去','左右拖曳畫面可以換角度').replace('./app.js','./gapp.js').replace('</style>','#bar{width:100%;height:28px;margin:0;accent-color:var(--on);background:none}@media(max-height:500px){nav{grid-template-columns:1fr!important}}</style>',1)
open('site/'+('r.html' if '--rel' in sys.argv else 'g.html'),'w').write(h.replace('gapp.js','rapp.js') if '--rel' in sys.argv else h)
