import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cfg; CF=cfg.load()
# clean short crop: the hairline is a drawn curve, fade and thickness are smooth (no colours or lumps from photos)
import numpy as np
from skimage.color import lab2rgb
from PIL import Image
u=np.load('uv.npz'); BF=np.load('base_fit.npz'); HC,BC=CF['hair'],CF['beard']; v0=BF['v']; v=cfg.canon(v0,BF); ears=np.load('base_fit.npz')['ears']
M=dict(np.load('mask_raw.npz')); A=dict(np.load('v2/alb_raw.npz')); D=dict(np.load('v2/disp_raw.npz'))
tri,W,ys,xs=u['tri'],u['W'],u['ys'],u['xs']; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# azimuth (0 front, 180 back) -> height of the hair edge
TH,YL=HC['line_deg'],HC['line_y']
def scalp(p,soft):
    th=np.degrees(np.arctan2(np.abs(p[:,0]),p[:,2]-.030)); y=p[:,1]
    line=np.interp(th,TH,YL); line=line+HC['line_rough']*(.6*vn(170)+.4*vn(520)) if HC['line_rough'] and len(p)==len(p0) else line; sf=soft+.006*ss(110,140,th)+HC['side_soft']*ss(38,58,th)*(1-ss(110,140,th)); h=ss(line-sf,line+sf,y)
    lo,hi=[np.interp(th,TH,q) if isinstance(q,list) else q for q in HC['fade_y']]; fade=ss(lo,hi,y)                       # 1 = full length, 0 = bottom of the fade
    dens=HC['fade_min']+(1-HC['fade_min'])*fade; side=ss(35,60,th); dens=1-(1-dens)*side
    dens=np.maximum(dens,HC['sideburn']*ss(52,66,th)*(1-ss(90,100,th)))   # sideburn runs unbroken into the beard
    return th,h*HC['density'],dens,fade
p0=(v0[tri]*W[...,None]).sum(1); p=cfg.canon(p0,BF);
rg=np.random.default_rng(2); LAT=rg.random((64,64,64))
from scipy.ndimage import map_coordinates
vn=lambda f:map_coordinates(LAT,(p0*f).T%64,order=1,mode='grid-wrap')*2-1
th,h,dens,fade=scalp(p,HC['line_soft']); y=p[:,1]
ear=np.clip(M['ear'],0,1)
zone=((y>.292)|(th>94))&(ear<.5); burn=(th>68)&(th<=94)&(y<=.292)&(y>.255)&(ear<.5)
hair=M['hair'].astype(float).copy(); old=hair.copy()
hair[zone]=(h*np.where(dens>.85,1,dens))[zone]; hair[burn]=np.maximum(old,h)[burn]
C=A['C'].copy(); rm=A['rm']
skin=np.stack([rm[0]-3+2.2*vn(170)+1.2*vn(600),rm[1]-2+vn(120),rm[2]-3+vn(140)],1)
# skin colours taken from his own forehead and cheeks so repainted areas match
brow=M['brow']>.15; x=np.abs(p[:,0]); z=p[:,2]
def tone(sel): 
    c=np.median(C[sel],0); return c+np.stack([2.0*vn(170)+1.2*vn(600),.8*vn(120),1.1*vn(140)],1)
fsk=tone((y>.327)&(y<.340)&(x<.028)&(z>.08)); csk=tone((y>.252)&(y<.272)&(x>.028)&(x<.045)&(z>.07))
top=ss(.318,.350,y)*(1-ss(92,108,th)); side=ss(30,48,th)*ss(.296,.316,y)*(1-ss(92,108,th))
dark=ss(C[:,0].mean()*0+rm[0]-6,rm[0]-18,C[:,0])*(y>.318)*(1-brow)*(th<95)
C+=(fsk-C)*(np.maximum.reduce([top,side,dark])*(1-brow)*(1-ss(.2,.6,ear)))[:,None]
if HC['back_soft']: skin=skin+(fsk-skin)*ss(.285,.345,y)[:,None]   # 頭皮底色往上接成額頭的顏色，短髮透出頭皮時頭頂才沒有交界線
back=ss(88,106,th)*(ss(.236-HC['back_soft'],.236+HC['back_soft'],y) if HC['back_soft'] else y>.236)*(zone|burn)*(1-ss(.2,.6,ear)); C+=(skin-C)*back[:,None]
hc=np.stack([HC['lab'][0]+10*vn(900)+6*vn(330)+3*vn(140),HC['lab'][1]+0*y,HC['lab'][2]+0*y],1)
a=np.where(zone|burn,h*dens,0)[:,None]*(1-ss(.2,.6,ear))[:,None]
C+=(hc-C)*a
LMK=cfg.canon(BF['lm'],BF); BT,BY,BB=BC['deg'],BC['top_y'],BC['bottom_y']
def beard(p,soft):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; th=np.degrees(np.arctan2(x,z-.030))
    top=np.interp(th,BT,BY); bot=np.interp(th,BT,BB); bot=bot+BC['edge_rough']*(.5*vn(200)+.5*vn(600)) if BC['edge_rough'] and len(p)==len(p0) else bot
    top=top+.0022*vn(260)[:len(y)] if len(y)==len(p) else top
    b=ss(top+soft,top-soft,y)*ss(bot-soft,bot+soft,y)*ss(94,86,th)*ss(.035,.060,z+.03*ss(30,60,th))
    hw_=np.interp(y,[.208,.216,.226],BC['soul_half_width']); soul=ss(hw_+.004,hw_-.002,x)*ss(.2265,.2230,y)*ss(BC['soul_bottom'],BC['soul_bottom']+.005,y)*(z>.09); b=np.maximum(b,soul*BC['soul_patch'])*BC['density']
    if BC['gradient']: b=b*np.clip(1+BC['gradient']*(1-2*np.clip((y-bot)/np.maximum(top-bot,.004),0,1))*ss(25,45,th),0,1.6)   # 正＝下緣濃、臉頰淡
    b=b*(1-BC['jaw_fade'][2]*ss(BC['jaw_fade'][0],BC['jaw_fade'][1],th))                                                  # 往耳朵方向變淡：[起, 迄角度, 減多少]
    must=ss(.2375,.2400,y)*ss(.2495,.2465,y)*ss(.031,.022,x)*ss(.095,.110,z)
    corner=ss(.0235,.028,x)*ss(.038,.033,x)*ss(.2440,.2390,y)*ss(.215,.222,y)*ss(.080,.095,z); 
    if BC['corner'][1]:                              # 嘴角鬍渣改成順著嘴角往外下斜、邊緣柔的一條，不是方塊
        t=np.clip((.243-y)/.022,0,1); corner=np.exp(-((x-(.0235+.0095*t))/BC['corner'][1])**2)*ss(.2465,.2415,y)*ss(.214,.224,y)*ss(.080,.095,z)
    must=np.maximum(must,BC['corner'][0]*corner)*min(1,BC['mustache'])
    if BC['stache']:                                 # 照片量的上唇鬍形狀（人字形或寬橫形），取代上面那條平的橫帶，見 cfg.mouth()
        u,q,_=cfg.mouth(p,LMK,CF); S_=np.array(BC['stache'],float); top_=np.interp(u,S_[:,0],S_[:,1])+(.16*vn(420)[:len(y)]+.10*vn(900)[:len(y)] if len(p)==len(p0) else 0); bot_=np.interp(u,S_[:,0],S_[:,2]); k_=np.interp(u,S_[:,0],S_[:,3])
        f_=soft/.0085*.14; must=ss(top_+f_,top_-f_,q)*ss(bot_-.6*f_,bot_+.6*f_,q)*k_*ss(S_[-1,0]+.10,S_[-1,0]-.20,u)*ss(.075,.090,z)*min(1,BC['mustache'])*(np.clip(.80+.45*vn(260)+.30*vn(700),.15,1.1) if len(p)==len(p0) else 1)      # 疏密不均、邊緣變淡，才不會像貼上去的
    return b,must
lip=M['lip'].astype(float)
bm,must=beard(p,.0036); bm=bm*(1-lip); must=must*(1-lip)
# clean skin wherever the photo had beard that the new shape does not
low=(y<.292)&(th<94)&(z>.0)&~(y<.150)
old_=np.maximum(ss(.05,.4,old),ss(rm[0]-10,rm[0]-24,C[:,0]))*low*(1-lip)*(1-ss(.2,.6,ear))
old_=old_*(1-((z>.11)&(y>.245)))*(1-np.where(th>60,h,0))          # keep nostrils and the nose shadow
C+=(csk-C)*old_[:,None]
# the beard is NOT painted into the colour: only its density is saved, e1 draws it hair by hair
bs,ms=beard(p,.0085); bs=np.clip(bs*(1+.25*vn(330)+.15*vn(900)),0,1)*(1-lip); ms=np.clip(ms,0,1)*(1-lip)
gap=np.exp(-((x-.017)/.007)**2-((y-.2155)/.006)**2)*(z>.09); bs=bs*(1-BC['lip_gap']*gap)
if BC['off_ear']: bs=bs*(1-ss(.1,.4,ear))
np.savez('beard.npz',scalp=np.where(zone|burn,h*dens,0).astype(np.float32)*(1-ss(.2,.6,ear)),bm=bs.astype(np.float32),must=ms.astype(np.float32))
hair=np.where(low&(th<70),0,hair)
for mx,my,mr,ms_,*e in CF['head']['marks']:      # 痣、疤：[左右 x, 高度 y, 半徑, 變深多少 L（負的＝變淺）]，線條再加終點 [x2, y2]；座標用 pick.py 讀
    a_=np.array([mx,my]); b_=np.array(e or a_); q_=p[:,:2]-a_; t_=np.clip(q_@(b_-a_)/max((b_-a_)@(b_-a_),1e-12),0,1); r_=np.linalg.norm(q_-t_[:,None]*(b_-a_),axis=1); C[:,0]-=ms_*ss(mr*1.25,mr*.7,r_)*(z>.03)
M['hair']=hair; A['C']=C
np.savez('mask.npz',**M); np.savez('v2/alb.npz',**A)
thv,hv,dv,fv=scalp(v,.007)
thick=(HC['thick'][0]+HC['thick'][1]*fv)*dv; thick=np.where((thv<50)&(v[:,1]>.355),np.maximum(thick,HC['front_thick']),thick)
bv,mv=beard(v,.006); lm=cfg.canon(BF['lm'],BF)
chin=np.exp(-((v-lm[8]-[0,.002,-.004])**2).sum(1)/.024**2)
if HC['bump'][0]:                                 # 捲髮、碎髮：頭髮表面的起伏（公尺、頻率），越長的地方越明顯
    n3=lambda f:map_coordinates(LAT,(v0*f).T%64,order=1,mode='grid-wrap')*2-1
    thick=thick+HC['bump'][0]*(.65*n3(HC['bump'][1])+.35*n3(HC['bump'][1]*2.1))*fv*dv
D['d']=bv*(BC['thick']+BC['chin_thick']*chin)+.0003*mv+thick*hv*(1-ears); D['db']=0*D['db']
# 鬍子外形：side 往兩側撐寬下巴、drop 往下長、forward 往前；0＝只沿皮膚長厚
xv,yv,zv=v[:,0],v[:,1],v[:,2]; low_=ss(.222,.196,yv)*bv*ss(.02,.06,zv); sx=np.tanh(xv/.012)
off=np.stack([sx*BC['side']*low_*ss(.004,.022,np.abs(xv))*ss(.066,.045,np.abs(xv)),-BC['drop']*ss(.206,.180,yv)*bv*ss(.05,.09,zv)*ss(.060,.040,np.abs(xv)),BC['forward']*low_*ss(.050,.025,np.abs(xv))],1); 
if CF['head']['ear'][0]!=1 or CF['head']['ear'][1]:   # 耳朵：[放大倍率, 菜花耳腫塊高度（公尺）]，越靠外緣越明顯
    es,el,*ef=CF['head']['ear']; ef=ef[0] if ef else 0; n4=lambda f:map_coordinates(LAT,(v0*f).T%64,order=1,mode='grid-wrap')*2-1
    for sg in (-1,1):
        e=(ears>.5)&(np.sign(v0[:,0])==sg); ax=np.abs(v0[e,0]); t=ss(np.percentile(ax,8),np.percentile(ax,85),np.abs(v0[:,0]))*e; c0=v0[e].mean(0)
        off+=(t*(es-1))[:,None]*(v0-c0)+np.c_[sg*(.5+.5*n4(130))*el*t,.4*el*n4(170)*t,.6*el*n4(150)*t]
    if ef:                                            # 第三個數字：餃子耳把耳窩填平多少（0~1），再加上一顆顆的腫塊
        import scipy.sparse as sp
        T=u['T']; n_=len(v0); i_=np.r_[T[:,0],T[:,1],T[:,2],T[:,1],T[:,2],T[:,0]]; j_=np.r_[T[:,1],T[:,2],T[:,0],T[:,0],T[:,1],T[:,2]]; nb=sp.coo_matrix((np.ones(len(i_)),(i_,j_)),shape=(n_,)*2).tocsr(); nb=sp.diags(1/np.maximum(np.asarray(nb.sum(1)).ravel(),1))@nb
        q=v0.copy(); w_=np.clip(ears,0,1)[:,None]
        for _ in range(150): q=q+(nb@q-q)*.6*w_
        out_x=np.sign(v0[:,0])*(q-v0)[:,0]; fill=np.clip(out_x,0,.014)*ef            # 只往外填，不把耳廓削掉
        lump=np.clip(n4(210),0,1)*el*1.5*ears; off[:,0]+=np.sign(v0[:,0])*(fill+lump); off[:,2]+=.5*lump
if CF['head']['mouth_back']: off[:,2]-=CF['head']['mouth_back']*np.clip(BF['mouth_sock'],0,1)*ss(.0,.010,lm[60:68,2].mean()+.006-zv+.004)   # 口腔內壁往後推，免得從下唇穿出來變成一條黑線
D['off']=off
np.savez('v2/disp.npz',**D)
g=np.zeros((2048,2048,3)); g[ys,xs]=np.clip(lab2rgb(C[None])[0],0,1); Image.fromarray((g*255).astype(np.uint8)).resize((1200,1200)).save('alb.jpg')
