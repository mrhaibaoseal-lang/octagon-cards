"""從一個試看頁資料夾做出另一頁：換動作清單、按鈕和標題。python3 mkpage.py 來源 輸出 標題 段=名稱 …"""
import sys,os,re,json,shutil
src,out,title,*L=sys.argv[1:]; L=[x.split('=') for x in L]; shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
for f in os.listdir(src):
    if f not in('takes.json','index.html'): shutil.copy(os.path.realpath(f'{src}/{f}'),f'{out}/{f}')
d=json.load(open(f'{src}/takes.json')); d['takes']={k:d['takes'][k] for k,_ in L}; json.dump(d,open(f'{out}/takes.json','w'),separators=(',',':'),ensure_ascii=False)
h=open(f'{src}/index.html').read(); h=re.sub(r'<div class="mv">.*?</div>','<div class="mv">'+''.join(f'<button data-t="{k}">{n}</button>' for k,n in L)+'</div>',h,flags=re.S); h=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',h); h=re.sub(r'<h1>.*?</h1>',f'<h1>{title}</h1>',h); h=re.sub(r'(name="claude:search" content=").*?"',lambda m:m[1]+f'兩位格鬥選手在八角籠裡的動畫{title}：'+'、'.join(n for _,n in L)+'。可以播放、慢動作、拖時間條、左右拖曳換角度、開聲音。"',h); open(f'{out}/index.html','w').write(h)
