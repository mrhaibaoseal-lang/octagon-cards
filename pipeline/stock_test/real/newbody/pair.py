"""兩位照片流程的選手放進試看頁：python pair.py 紅方代號 藍方代號 → site_<紅><藍>/。右架放 t 的位置、左架放 m 的位置，動作、檢查工具都不用改"""
import sys,os,re,json,shutil,numpy as np; sys.path[:0]=['/tmp/w']; from texlib import toRGB
A,B=sys.argv[1:3]; S='/tmp/w/site/'; O=f'/tmp/w/site_{A}{B}/'; C=json.load(open('/tmp/bodies/body.json')); shutil.rmtree(O,ignore_errors=True); os.makedirs(O)
for f in os.listdir(S):
    if re.match(r'(nb_|hf_|[hpa]_cards|[hpa]\.glb|[hpa]_(rest|Shorts)|[hpa]r_)',f) or f in('t0.glb','m0.glb'): continue
    os.symlink(S+f,O+f)
def cp(a,b): os.path.lexists(O+b) and os.remove(O+b); shutil.copy(a,O+b)
js=open(S+'y2app.js').read()
def sub(a,b,n=1):
    global js; assert js.count(a)>=1,a; js=js.replace(a,b)
nk={}; real=[]
for s,K in(('t',A),('m',B)):
    c=C[K]; nw='hem' in c
    for x in('json','bin'): cp(S+f'nb_{K}.{x}',f'nb_{s}.{x}')
    cp(S+f'hf_{K}.bin',f'hf_{s}.bin')
    if not nw: nk[s]=None; real+=[s] if s=='m' else []; continue
    assert c['base']==s,'右架放前面、左架放後面'; real.append(s); cp(S+K+'.glb',s+'.glb'); cp(S+K+'_rest.json',s+'_rest.json')
    for n in('Body','BodyN'): cp(f'/tmp/w/out_real/n{K}r_{n}.webp',f'n{s}r_{n}.webp'); cp(f'/tmp/w/out_real/{K}r_{n}.webp',f'{s}r_{n}.webp')
    for n in('Head','HeadN','Hair'): cp(f'/tmp/w/out_real/{K}r_{n}.webp',f'{s}r_{n}.webp')
    from PIL import Image   # 眼白提亮一點，遊戲燈光下才不會發黑
    os.path.lexists(O+f'{s}r_Eye.webp') and os.remove(O+f'{s}r_Eye.webp'); e=np.asarray(Image.open(S+'h_Eye.webp').convert('RGB')).astype(float); gz=c.get('gaze',0); sq=np.asarray(Image.fromarray(e.astype('u1')).resize((272,272),3)).astype(float)[8:264,8:264]; yy,xx=np.mgrid[:256,:256]; ma=np.clip((52-np.hypot(xx-128,yy-128))/8,0,1)[...,None]; lidb=e.copy(); ir=np.where(np.hypot(xx-128,yy-128)[...,None]<40,0,1); fill=np.median(e[118:138,175:185],(0,1)); lidb=np.where(np.hypot(xx-128,yy-128)[...,None]<37,fill,e); i2=np.roll(sq,-gz,0); m2=np.roll(np.clip((35.6-np.hypot(xx-128,yy-128))/2,0,1)[...,None],-gz,0); e=lidb*(1-m2)+i2*m2; k=np.clip((e.mean(-1)-90)/40,0,1)[...,None]; yy,xx=np.mgrid[:e.shape[0],:e.shape[1]]/e.shape[0]; e=e*(1-.28*np.clip((.47-yy-gz/256)/.09,0,1)[...,None])*np.array([1.02,.985,.965]); GL=np.exp(-(((xx-.53)**2+(yy-.480+c.get('gaze',0)/256)**2)/.024**2)**2)[...,None]; Image.fromarray((e*(1+.05*k)+GL*255).clip(0,255).astype('u1')).save(O+f'{s}r_Eye.webp',quality=95)
    for x in('LR' if s=='t' else 'R'): cp(f'/tmp/w/out_real/{K}_Shorts.webp',f'{s}h_Shorts{x}.webp')
    nk[s]='#'+''.join('%02x'%round(v*255) for v in toRGB(np.array(c['skin'][:3],float))); old={'t':'[.912, .929, .925]','m':'[.94, .97, .95]'}[s]; sub(f'{s}: {{ sc: {old}',f'{s}: {{ sc: {json.dumps(c["sc"])}'); sub({'t':'"TOPURIA"','m':'"MAKHACHEV"'}[s],f'"{c["name"]}"')
cd={s:1+('hair' in C[K]['cards']) for s,K in(('t',A),('m',B)) if os.path.exists(S+f'{K}_cards.json') and 'cards' in C[K]}
for s,K in(('t',A),('m',B)):
    if s in cd: cp(S+f'{K}_cards.json',f'{s}_cards.json'); cp(S+f'{K}r_Cards.webp',f'{s}r_Cards.webp')
[cd.setdefault(s_,1) for s_ in nk if nk[s_] is None]; sub('const CARDS = { m: 1, t: 1 }','const CARDS = '+json.dumps(cd)); print(nk); sub("REAL = ['m', 't']",'REAL = '+json.dumps(real)+', NK_ = '+json.dumps({k:v for k,v in nk.items() if v})); sub("nk: RL ? '#cb9a80'","nk: NK_[k] ? NK_[k] : RL ? '#cb9a80'")
open(O+'y2app.js.tmp','w').write(js); os.path.lexists(O+'y2app.js') and os.remove(O+'y2app.js'); os.rename(O+'y2app.js.tmp',O+'y2app.js')
