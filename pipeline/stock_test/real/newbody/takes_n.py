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
json.dump(m,open('site/duo_takes.json','w'),separators=(',',':'))
