// With animation frames held to one a second (standing in for Safari's embedded-page throttle), scroll events alone must keep the films moving.
const {chromium}=require('playwright');const serve=require('./serve.js');
let bad=0;const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);c||bad++};
(async()=>{const s=await serve(8813),b=await chromium.launch();
for(const [name,vp,touch] of [['phone',{width:390,height:664},true],['desk',{width:1280,height:800},false]]){
  const c=await b.newContext({viewport:vp,deviceScaleFactor:1,hasTouch:touch,isMobile:touch}),p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message.slice(0,200)));
  await p.addInitScript(()=>{const real=window.requestAnimationFrame.bind(window);window.__rafReal=real;let slow=false;window.__slow=v=>{slow=v};
    window.requestAnimationFrame=cb=>slow?setTimeout(()=>cb(performance.now()),1000):real(cb);const rc=window.cancelAnimationFrame.bind(window);window.cancelAnimationFrame=id=>{clearTimeout(id);rc(id)}});
  await p.goto('http://localhost:8813/');await p.waitForTimeout(1500);
  const hash=sel=>p.evaluate(sel=>{const cv=document.querySelector(sel);const t=document.createElement('canvas');t.width=32;t.height=18;const g=t.getContext('2d');g.drawImage(cv,0,0,32,18);const d=g.getImageData(0,0,32,18).data;let h=0;for(let i=0;i<d.length;i+=4)h=(h*31+d[i]+d[i+1]*3+d[i+2]*7)>>>0;return h},sel);
  const geo=sel=>p.evaluate(sel=>{const d=document.querySelector(sel),r=d.getBoundingClientRect();return{top:r.top+scrollY-64,len:r.height-(innerHeight-64)}},sel);
  const go=y=>p.evaluate(y=>window.scrollTo({top:y,behavior:'instant'}),y);
  // the yard film shows whole frames only (blending blurred it): a new one about every 11 px, and a step here is 6 px
  for(const [sel,cv,label] of [['.tf-yard','.tf-yard canvas','yard'],['#parked','#parked canvas','parked']]){
    const G=await geo(sel);await go(G.top+G.len*.3);await p.waitForTimeout(2500);
    await p.evaluate(()=>window.__slow(true));await p.waitForTimeout(1200);
    let changes=0,prev=await hash(cv);const steps=30;for(let i=1;i<=steps;i++){await go(G.top+G.len*.3+i*6);await p.waitForTimeout(50);const h=await hash(cv);if(h!==prev)changes++;prev=h}
    ok(changes>=steps*(label==='yard'?.4:.7),`${name} ${label}: with animation frames at 1 a second the picture still changed on ${changes} of ${steps} scroll steps`);
    await p.evaluate(()=>window.__slow(false));await p.waitForTimeout(300)}
  // the drive: the tank must move with the scroll under the same throttle
  const D=await p.evaluate(()=>{const e=document.querySelector('[data-pin]').parentElement.parentElement,r=e.getBoundingClientRect();return{top:r.top+scrollY-64,len:r.height,h:innerHeight-64}});
  await go(D.top+D.h*2.2);await p.waitForTimeout(1500);await p.evaluate(()=>window.__slow(true));await p.waitForTimeout(1200);
  let moved=0,prevT=await p.evaluate(()=>document.querySelector('[data-move]').style.transform);for(let i=1;i<=30;i++){await go(D.top+D.h*2.2+i*9);await p.waitForTimeout(50);const t=await p.evaluate(()=>document.querySelector('[data-move]').style.transform);if(t!==prevT)moved++;prevT=t}
  ok(moved>=21,`${name} drive: tank transform updated on ${moved} of 30 scroll steps under the throttle`);
  ok(!errs.length,`${name}: no page errors ${errs.join(' | ')}`);await c.close()}
await b.close();s.close();console.log(bad?`FAILED ${bad}`:'ALL PASSED')})()
