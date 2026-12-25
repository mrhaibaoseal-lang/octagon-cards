cd /tmp/w; (cd /tmp/w; FT=t python3 ink_t.py /tmp/tph/TOPURIA_ILIA_L_06-28.png nt >/tmp/ink.log 2>&1; FT=t python3 body_real.py paint nt | tail -n 1)& (cp t_oldshorts.glb site/t.glb; cd /tmp/bodies; FT=t python3 shorts.py)& wait
DEV=1 python3 build.py; cp /tmp/duo_ship.json site/duo_takes.json; tail -n 2 /tmp/ink.log
(DR=-4 ANG=0,180,270 CR=1.2,.75 W=1000 H=1000 timeout 100 node stand.cjs /tmp/T7.jpg t 34 | grep ERR)& (SZ=1000 COLS=3 timeout 115 node joints.cjs /tmp/T8.jpg back_m@.7@0@1/Spine2/.9 back_m@.7@.9@1/LeftArm/.7 block_m@.05@3.6@1/LeftArm/.7 | grep ERR)& wait
python3 -I -c "
from PIL import Image
o=Image.new('RGB',(3000,2000));o.paste(Image.open('/tmp/T7.jpg'),(0,0));o.paste(Image.open('/tmp/T8.jpg'),(0,1000));o.save('/tmp/tv.jpg')"
