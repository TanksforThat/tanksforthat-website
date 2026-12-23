const {chromium}=require('playwright');const serve=require('./serve.js');
(async()=>{const s=await serve(8891),b=await chromium.launch();const bad=[];
const J=[['film-tv',1280,900,0],['proms',1280,900,0],['driving',390,844,0],['driving',320,640,1],['corporate',820,1100,1],['weddings',390,844,1]];
await Promise.all(J.map(async([k,w,h,z],n)=>{const c=await b.newContext({viewport:{width:w,height:h},hasTouch:w<900,isMobile:w<900});if(z)await c.addInitScript(()=>localStorage.setItem('tft.lang','zh'));const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8891/#/enquire?service='+k);await p.waitForTimeout(1200);
console.log(k,w,await p.evaluate(()=>[...document.querySelectorAll('.enq-chips')].filter(x=>x.clientWidth).map(x=>{const W=x.getBoundingClientRect(),r={};x.querySelectorAll('button').forEach(q=>{const a=q.getBoundingClientRect();(r[a.top|0]??=[]).push(a.right)});return Object.values(r).map(q=>q.length+(Math.abs(Math.max(...q)-W.right)>1.5?'!':'')).join('/')+([...x.querySelectorAll('button')].some(q=>q.scrollWidth>q.clientWidth+1)?' CUT':'')}).join('  ')),'over',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth));
await p.screenshot({path:`fs/ch${n}.png`,fullPage:true});
if(n==1||n==2){const q=await p.$$('.enq-chips button');const y0=await p.evaluate(()=>scrollY);await q[0].click();await p.waitForTimeout(1100);console.log('adv',y0,await p.evaluate(()=>scrollY));await p.screenshot({path:`fs/adv${n}.png`})}
await c.close()}));await b.close();s.close()})()
