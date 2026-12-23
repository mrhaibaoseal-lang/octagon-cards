from PIL import Image
L=[('a0.png',261,24,242),('a1.png',719,4,500),('b0.png',437,4,500),('b2.jpg',893,41,588),('a6.jpg',997,56,517),('a5.jpg',1069,39,715)]
S=Image.new('RGB',(1152,960))
for k,(f,cx,y0,y1) in enumerate(L):
    im=Image.open('raw/'+f).convert('RGBA');bg=Image.new('RGBA',im.size,(128,128,128,255));bg.alpha_composite(im)
    h=(y1-y0)/.57;w=h*.8;t=y0-.22*h;l=cx-w/2
    c=Image.new('RGB',(round(w),round(h)),(128,128,128));c.paste(bg.convert('RGB'),(round(-l),round(-t)))
    c=c.resize((768,960),Image.LANCZOS);c.save(f'set/{k}.png');S.paste(c.resize((384,480)),((k%3)*384,(k//3)*480))
S.save('set.jpg',quality=88)
