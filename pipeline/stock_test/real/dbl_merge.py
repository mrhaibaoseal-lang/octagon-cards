"""keyed/ 的一段（預設雙腿抱摔 dbl）用兩位選手自己的身體各烘一個方向，併進試看頁動作檔。
python3 dbl_merge.py 舊duo_takes.json 新duo_takes.json m.glb t.glb [段名]"""
import json,os,shutil,subprocess,sys,tempfile
old,new,m,t=[os.path.abspath(x) for x in sys.argv[1:5]]; S=sys.argv[5] if len(sys.argv)>5 else 'dbl'; KD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../keyed')
G={'m':m+'@.94:.97:.95','t':t}; W=tempfile.mkdtemp(); os.mkdir(W+'/src'); shutil.copy(old,W+'/src/takes.json')
P=[(o,subprocess.Popen(['python3','run.py',S,'b'],cwd=KD,env=dict(os.environ,SRC=W+'/src',OUT=f'{W}/{o}',WHO=o,BODY=','.join(G[x] for x in o)))) for o in('mt','tm')]
d=json.load(open(old))
for o,p in P:
    if p.wait(): sys.exit('烘動作失敗')
    k=json.load(open(f'{W}/{o}/takes.json'))['takes'][S]; k.update(who=list(o),floor=0,src=f'keyed/{S}.py'); d['takes'][S+'_'+o[0]]=k
json.dump(d,open(new,'w'),separators=(',',':'),ensure_ascii=False); shutil.rmtree(W)
