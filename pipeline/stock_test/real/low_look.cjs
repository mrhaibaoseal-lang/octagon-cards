// 仰角看下巴：node low_look.cjs 輸出 段@秒@角度@人/大小/仰角 …
process.env.PG='y2';require('/tmp/strike_dev.cjs')(async g=>{const [,,out,...sh]=process.argv;await g.setViewportSize({width:640,height:640});await g.evaluate(M_=>__g.style(+(M_||3)),process.env.MODE);const u=[];for(const s of sh){const [k,t,o,z]=s.split('@'),[p,sz,el]=z.split('/');u.push(await g.evaluate(([k,t,o,p,sz,el])=>{const G=__g;G.set(k,t,o);const q=G.at(G.F[p],'Head'),d=sz/Math.tan(G.cam.fov*Math.PI/360)/2,c=Math.cos(el);G.cam.clearViewOffset();G.cam.position.set(q.x+Math.sin(o)*d*c,q.y+Math.sin(el)*d,q.z+Math.cos(o)*d*c);G.cam.lookAt(q);G.sync();return G.R.domElement.toDataURL('image/jpeg',.9)},[k,+t,+o,+p,+sz,+el]))}
require('fs').writeFileSync('/tmp/ll.json',JSON.stringify(u));require('child_process').execFileSync('python3',['-I','-c',`import json,base64,io,sys
from PIL import Image
L=[Image.open(io.BytesIO(base64.b64decode(x.split(',')[1]))) for x in json.load(open('/tmp/ll.json'))]
o=Image.new('RGB',(sum(i.width for i in L),L[0].height));x=0
for i in L:o.paste(i,(x,0));x+=i.width
o.save(sys.argv[1],quality=90)`,out])});
