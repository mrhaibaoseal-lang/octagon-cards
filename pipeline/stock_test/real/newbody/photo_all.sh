cd /tmp/bodies; for k in h p a; do /tmp/bv/bin/python posejson.py $k >/dev/null; done; cd /tmp/w; D=${D:-2}
SITE=/tmp/w/site_hp node photo.cjs /tmp/ph_h.png t /tmp/pose_h.json $D | grep -i err;  SITE=/tmp/w/site_hp node photo.cjs /tmp/ph_p.png m /tmp/pose_p.json $D| grep -i err; SITE=/tmp/w/site_ap node photo.cjs /tmp/ph_a.png t /tmp/pose_a.json $D| grep -i err
/tmp/bv/bin/python - <<'P'
from PIL import Image; import json
o=Image.new('RGB',(2000,1200),(58,61,66)); x=0
for k in 'hpa':
    a=Image.open(json.load(open(f'/tmp/bodies/marks_{k}.json'))['photo']).convert('RGBA'); b=Image.open(f'/tmp/ph_{k}.png').convert('RGBA')
    for im in(a,b): im=im.resize((int(im.width*1200/im.height),1200)); o.paste(im,(x,0),im); x+=330
o.save('/tmp/j.jpg',quality=92)
P
