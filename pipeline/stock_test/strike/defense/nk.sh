cd /tmp/w/strike; (PG=r node neck.cjs ${K:-left} | cut -c1-200)& CU=0,Neck,.8 node shot.cjs /tmp/w/n1.jpg ${K:-left} 0,1.5,.3 0,.9 330 330 6 & CU=1,Neck,.8 node shot.cjs /tmp/w/n2.jpg ${K:-left} 0,1.5,.3 -.9,0 330 330 6 & wait
python3 -c "
from PIL import Image
a=[Image.open('/tmp/w/n%d.jpg'%k) for k in (1,2)];o=Image.new('RGB',(a[0].width,sum(i.height for i in a)));y=0
for i in a:o.paste(i,(0,y));y+=i.height
o.save('/tmp/w/f.jpg')"
