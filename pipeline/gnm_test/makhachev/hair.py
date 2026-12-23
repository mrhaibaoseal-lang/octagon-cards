# clean short crop: the hairline is a drawn curve, fade and thickness are smooth (no colours or lumps from photos)
import numpy as np
from skimage.color import lab2rgb
from PIL import Image
u=np.load('uv.npz'); v=np.load('base_fit.npz')['v']; ears=np.load('base_fit.npz')['ears']
M=dict(np.load('mask_raw.npz')); A=dict(np.load('v2/alb_raw.npz')); D=dict(np.load('v2/disp_raw.npz'))
tri,W,ys,xs=u['tri'],u['W'],u['ys'],u['xs']; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# azimuth (0 front, 180 back) -> height of the hair edge
TH=[0,18,30,37,46,55,62,68,88,93,103,115,128,142,160,180]
YL=[.3525,.3535,.3560,.3550,.3460,.3300,.2940,.2660,.2680,.3120,.3170,.3050,.2830,.2620,.2520,.2490]
def scalp(p,soft):
    th=np.degrees(np.arctan2(np.abs(p[:,0]),p[:,2]-.030)); y=p[:,1]
    line=np.interp(th,TH,YL); sf=soft+.006*ss(110,140,th); h=ss(line-sf,line+sf,y)
    fade=ss(.295,.375,y)                       # 1 = full length, 0 = bottom of the fade
    dens=.48+.52*fade; side=ss(35,60,th); dens=1-(1-dens)*side
    dens=np.maximum(dens,.93*ss(52,66,th)*(1-ss(90,100,th)))   # sideburn runs unbroken into the beard
    return th,h,dens,fade
p=(v[tri]*W[...,None]).sum(1); th,h,dens,fade=scalp(p,.0022); y=p[:,1]
rg=np.random.default_rng(2); LAT=rg.random((64,64,64))
from scipy.ndimage import map_coordinates
vn=lambda f:map_coordinates(LAT,(p*f).T%64,order=1,mode='grid-wrap')*2-1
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
back=ss(88,106,th)*(y>.236)*(zone|burn)*(1-ss(.2,.6,ear)); C+=(skin-C)*back[:,None]
hc=np.stack([15+10*vn(900)+6*vn(330)+3*vn(140),4.5+0*y,6.5+0*y],1)
a=np.where(zone|burn,h*dens,0)[:,None]*(1-ss(.2,.6,ear))[:,None]
C+=(hc-C)*a
BT=[0,8,12,18,28,45,60,72,82,90]; BY=[.2175,.2190,.2225,.2320,.2320,.2420,.2620,.2840,.2900,.2900]
BB=[.1540,.1550,.1590,.1650,.1720,.1860,.2015,.2240,.2450,.2600]
def beard(p,soft):
    x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; th=np.degrees(np.arctan2(x,z-.030))
    top=np.interp(th,BT,BY); bot=np.interp(th,BT,BB)
    top=top+.0022*vn(260)[:len(y)] if len(y)==len(p) else top
    b=ss(top+soft,top-soft,y)*ss(bot-soft,bot+soft,y)*ss(94,86,th)*ss(.035,.060,z+.03*ss(30,60,th))
    hw_=np.interp(y,[.208,.216,.226],[.024,.015,.004]); soul=ss(hw_+.004,hw_-.002,x)*ss(.2265,.2230,y)*ss(.200,.205,y)*(z>.09); b=np.maximum(b,soul)
    must=ss(.2375,.2400,y)*ss(.2495,.2465,y)*ss(.031,.022,x)*ss(.095,.110,z)
    corner=ss(.0235,.028,x)*ss(.038,.033,x)*ss(.2440,.2390,y)*ss(.215,.222,y)*ss(.080,.095,z); must=np.maximum(must,1.6*corner)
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
gap=np.exp(-((x-.017)/.007)**2-((y-.2155)/.006)**2)*(z>.09); bs=bs*(1-.55*gap)
np.savez('beard.npz',scalp=np.where(zone|burn,h*dens,0).astype(np.float32)*(1-ss(.2,.6,ear)),bm=bs.astype(np.float32),must=ms.astype(np.float32))
hair=np.where(low&(th<70),0,hair)
M['hair']=hair; A['C']=C
np.savez('mask.npz',**M); np.savez('v2/alb.npz',**A)
thv,hv,dv,fv=scalp(v,.007)
thick=(.0016+.0040*fv)*dv; thick=np.where((thv<50)&(v[:,1]>.355),np.maximum(thick,.0075),thick)
bv,mv=beard(v,.006); lm=np.load('base_fit.npz')['lm']
chin=np.exp(-((v-lm[8]-[0,.002,-.004])**2).sum(1)/.024**2)
D['d']=bv*(.0036+.0115*chin)+.0003*mv+thick*hv*(1-ears); D['db']=0*D['db']; np.savez('v2/disp.npz',**D)
g=np.zeros((2048,2048,3)); g[ys,xs]=np.clip(lab2rgb(C[None])[0],0,1); Image.fromarray((g*255).astype(np.uint8)).resize((1200,1200)).save('alb.jpg')
