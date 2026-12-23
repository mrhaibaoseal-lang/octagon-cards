cd /tmp/claude-0/s/780789901600/scratchpad/topuria; rm -f s_*.png
for k in bold y2k; do ../three/node_modules/.bin/gltf-transform quantize bw/out/${k}_raw.glb site3/$k.glb --quantize-position 14 --quantize-normal 8 --quantize-texcoord 12 >/dev/null 2>&1; done
pgrep -f "http.server 8124" >/dev/null || (cd site3 && nohup python3 -m http.server 8124 >/dev/null 2>&1 &) ; sleep 1
export NODE_PATH=$(npm root -g); sed 's/s_\${m}\${v}/s_${m}${v}${process.argv[5]||""}/' snap.cjs > snap3.cjs
(timeout 70 node snap3.cjs 0:0,1:0,2:0 844 390 & timeout 70 node snap3.cjs 0:3,1:3 844 390 & timeout 70 node snap3.cjs 0:1,0:2,1:1,0:0 430 760 p & wait)
python3 -I - <<'E'
from PIL import Image
s=Image.new('RGB',(1688,3*780//1*1)); s=Image.new('RGB',(1688,780+390+390+746))
g=lambda k,w,h:Image.open(f's_{k}.png').convert('RGB').resize((w,h))
s.paste(g('00',1688,780),(0,0)); s.paste(g('10',844,390),(0,780)); s.paste(g('20',844,390),(844,780)); s.paste(g('03',844,390),(0,1170)); s.paste(g('13',844,390),(844,1170))
for i,k in enumerate(('01p','02p','11p','00p')): s.paste(g(k,422,746),(422*i,1560))
s.save('final.jpg',quality=92)
E
