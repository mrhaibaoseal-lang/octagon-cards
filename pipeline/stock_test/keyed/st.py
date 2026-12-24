import sys; from PIL import Image
L=[Image.open(f'/tmp/kf/{k}.jpg') for k in sys.argv[1:]]
w=max(i.width for i in L);h=sum(i.height for i in L);o=Image.new('RGB',(w,h));y=0
for i in L:o.paste(i,(0,y));y+=i.height
o.save('/tmp/kf/all.jpg',quality=88);print(o.size)
