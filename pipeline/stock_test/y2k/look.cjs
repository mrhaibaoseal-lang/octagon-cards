process.env.PG=process.env.PG||'y2';require('/tmp/strike_dev.cjs')(async g=>{const [,,out,W,H,...sh]=process.argv;await g.setViewportSize({width:+W,height:+H});const bufs=[];await g.evaluate(m=>{window.MODE=m},process.env.MODE||'3');await g.evaluate(c=>{if(c)document.documentElement.classList.remove('clean');if(window.MODE)__g.style(MODE)},process.env.UI);await g.waitForTimeout(700);for(const s of sh){const [k,t,o,z]=s.split('@');await g.evaluate(([k,t,o,z])=>{__g.set(k,+t,+o||0);if(z){const G=__g,[p,b,s]=z.split('/'),q=G.at(G.F[+p],b),d=(+s)/Math.tan(G.cam.fov*Math.PI/360)/2;G.cam.clearViewOffset();G.cam.position.set(q.x+Math.sin(+o)*d,q.y+d*.05,q.z+Math.cos(+o)*d);G.cam.lookAt(q);G.sync()}},[k,t,o,z]);await g.waitForTimeout(60);bufs.push(await g.screenshot({type:'png'}))}
const fs=require('fs');bufs.forEach((b,i)=>fs.writeFileSync('/tmp/sh'+process.pid+'_'+i+'.png',b));require('child_process').execFileSync('python3',['-I','-c',`from PIL import Image
import sys
L=[Image.open(f'/tmp/sh${process.pid}_{i}.png').convert('RGB') for i in range(${bufs.length})]
o=Image.new('RGB',(sum(i.width for i in L),L[0].height));x=0
for i in L:o.paste(i,(x,0));x+=i.width
o.thumbnail((2000,2000));o.save(sys.argv[1],quality=90)`,out])});
