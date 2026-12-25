"""試看頁的動作：原本五招＋轉身後踢、雙腿抱摔、騎乘砸拳"""
import json
m=json.load(open('duo_orig.json'));s=json.load(open('/tmp/s3/site/takes.json'));g=json.load(open('/mnt/project-files/gameplay/地面試作/takes.json')); hi=m['takes']['high_m']
for src,k in((s,'back'),(g,'dbl'),(g,'gnp')):
    for w in 'mt':
        t={**src['takes'][k]}; t['who']=[w,'tm'['mt'.index(w)]]; t['src']=hi['src']; t.setdefault('floor',0); t.pop('g',None)
        if k=='gnp': t['hits']=[dict(st='gnp',t=a,w=0,l='RightHand' if i%2 else 'LeftHand',p='head',lv=1,bl=0) for i,(a,_) in enumerate(t['hits'])]
        if k=='dbl': t['hits']=[]
        if k!='back': t['snd']=src['takes'][k]['snd']
        m['takes'][k+'_'+w]=t
# 被擊倒：站立工作串的新版（倒地後背貼墊子，不浮空）。ko_m 直接用；ko_t 只差在出手的人不同，抄同樣的下降量
k=json.load(open('/mnt/project-files/gameplay/站立試作/site/takes.json'))['takes']['ko']; KO=m['takes']['ko_m']; print('ko',type(k['f']),type(KO['f']))
# 騎乘砸拳：腰扭轉修好的版本（2026-12-25），不要用上面從舊地面檔做的。試看頁現在上線的整份動作檔是 gameplay/站立新身體/duo_takes_寫實試看頁用.json
m['takes'].update(json.load(open('/mnt/project-files/gameplay/騎乘砸拳_腰修正/gnp_新動作.json'))['takes'])
json.dump(m,open('site/duo_takes.json','w'),separators=(',',':'))
