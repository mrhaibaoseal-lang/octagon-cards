# 八格近拍 → /tmp/j.jpg
cd /tmp/w; Z=${SZ:-560}; (SZ=$Z COLS=2 node joints.cjs /tmp/a1.jpg $1 $2 $3 $4 >/dev/null)& (SZ=$Z COLS=2 node joints.cjs /tmp/a2.jpg $5 $6 $7 $8 > /dev/null)& wait; python3 -c "
from PIL import Image
a,b=Image.open('/tmp/a1.jpg'),Image.open('/tmp/a2.jpg');o=Image.new('RGB',(a.width*2,a.height));o.paste(a,(0,0));o.paste(b,(a.width,0));o.save('/tmp/j.jpg')"
