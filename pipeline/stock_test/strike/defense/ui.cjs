require('./dev.cjs')(async g=>{const base=g.url().split('#')[0];await g.setViewportSize({width:390,height:844});await g.goto('about:blank');await g.goto(base);await g.waitForFunction('window.READY');await g.evaluate('window.HOLD_=1');
for(const k of ['left','slip','check','wob']){await g.click(`[data-t=${k}]`);await g.evaluate(k=>{const G=__g;G.step(k,0);for(let i=0;i<({left:60,slip:45,check:31,wob:75})[k];i++)G.step(0,1/60);G.sync()},k);await g.screenshot({path:`/tmp/w/u_${k}.png`})}
await g.click('#snd');await g.waitForTimeout(400);await g.click('#slow');await g.click('#play');console.log(await g.evaluate(()=>[...document.querySelectorAll('button')].map(b=>b.textContent+':'+b.getAttribute('aria-pressed')+' '+Math.round(b.getBoundingClientRect().height)).join(' | ')));
await g.click('#slow');await g.fill('#bar','300');console.log('t',await g.evaluate('__g.now'));
await g.setViewportSize({width:844,height:390});await g.waitForTimeout(300);await g.evaluate(()=>{const G=__g;dispatchEvent(new Event('resize'));G.step('right',0);for(let i=0;i<45;i++)G.step(0,1/60);G.sync()});await g.screenshot({path:'/tmp/w/u_land.png'});
// 播放順序：停格與回彈之後時間要一直往前
console.log(await g.evaluate(()=>{const G=__g,o=[];for(const k in G.MO.takes){G.step(k,0);let p=0,b=0,n=0;while(n<400){G.step(0,1/60);n++;if(G.now<p){break}p=G.now}o.push(k+' 播完 '+(n/60).toFixed(1)+'秒')}return o.join(' ')}))});
