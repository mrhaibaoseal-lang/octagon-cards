sed '/^FTCFG\|^one; fight/d' /tmp/ext.sh > /tmp/ext_f.sh; . /tmp/ext_f.sh
FTCFG='{"width":{"shoulder":-2,"waist":-2,"belly":-1,"rib":-1.5,"hip":-1.5},"size":{"arm":-0.6,"thigh":-0.8}}' one
cd /tmp/w; DR=-4 ANG=0,90,180 W=700 H=1400 timeout 80 node stand.cjs /tmp/Xmin.jpg m 34; fight min
one; cd /tmp/w; S(){ timeout 100 node stand.cjs "$@"; }
(DR=-4 ANG=0,90,180,270 W=900 H=1800 S /tmp/P1.jpg m 34)& (DR=-4 ANG=330 W=900 H=1800 S /tmp/P2.jpg m 34)& wait
(DR=-28 ANG=0,180 CR=1.4,1.1 W=800 H=800 S /tmp/P3.jpg m -95)& (SZ=800 COLS=3 timeout 110 node joints.cjs /tmp/P5.jpg high_m@.74@0@0/Spine1/1.8 back_m@.54@0@0/Spine2/1.3 gnp_m@.6@.5@0/Spine1/1.2)& wait
bash /tmp/poses2.sh
(DR=-4 ANG=180,0,330 CR=1.25,.65 W=1000 H=1000 S /tmp/P7.jpg m 34)& (DR=-4 ANG=0,330,60 CR=.1,.55 W=1000 H=700 S /tmp/P8.jpg m 34)& wait
fight std; python3 /tmp/sheet.py; touch /tmp/fin.done
