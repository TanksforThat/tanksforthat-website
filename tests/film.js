// Yard flyover (pinned) and parked scene: playback checks. env: NOWORKER=1 disables the decode worker; SHOT=1 saves screenshots.
const {chromium}=require('playwright');const serve=require('./serve.js');
const SIZES={phone:{width:390,height:664,dsf:3,touch:true},small:{width:320,height:480,dsf:2,touch:true},tablet:{width:820,height:1180,dsf:2,touch:true},land:{width:740,height:360,dsf:2,touch:true},desk:{width:1280,height:800,dsf:1},wide:{width:1680,height:950,dsf:1}};
const want=(process.env.SIZES||'phone,desk').split(',');
let bad=0;const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);c||bad++};
(async()=>{const s=await serve(8811),b=await chromium.launch();
for(const name of want){const z=SIZES[name],c=await b.newContext({viewport:{width:z.width,height:z.height},deviceScaleFactor:z.dsf,hasTouch:!!z.touch,isMobile:!!z.touch}),p=await c.newPage();
  const errs=[];p.on('pageerror',e=>errs.push(e.message.slice(0,200)));p.on('console',m=>{m.type()==='error'&&!/404|Failed to load resource/.test(m.text())&&errs.push('console: '+m.text().slice(0,200))});
  if(process.env.NOWORKER)await p.addInitScript(()=>{window.__tkNoWorker=true});
  await p.goto('http://localhost:8811/');await p.waitForTimeout(1500);
  const sig=sel=>p.evaluate(sel=>{const cv=document.querySelector(sel);if(!cv||!cv.width)return null;const t=document.createElement('canvas');t.width=32;t.height=18;const g=t.getContext('2d');g.drawImage(cv,0,0,32,18);const d=g.getImageData(0,0,32,18).data;let m=0,v=0,h=0;for(let i=0;i<d.length;i+=4){m+=d[i]+d[i+1]+d[i+2]}m/=d.length*.75;for(let i=0;i<d.length;i+=4){const q=(d[i]+d[i+1]+d[i+2])/3-m;v+=q*q;h=(h*31+d[i]+d[i+1]*3+d[i+2]*7)>>>0}return{mean:+m.toFixed(1),sd:+Math.sqrt(v/(d.length/4)).toFixed(1),hash:h,w:cv.width,h:cv.height}},sel);
  const sharp=sel=>p.evaluate(sel=>{const cv=document.querySelector(sel);const g=document.createElement('canvas');g.width=cv.width;g.height=cv.height;const x=g.getContext('2d');x.drawImage(cv,0,0);const w=Math.min(cv.width,400),h=Math.min(cv.height,220),d=x.getImageData((cv.width-w)>>1,(cv.height-h)>>1,w,h).data;let e=0;for(let y=0;y<h;y++)for(let i=1;i<w;i++){const k=(y*w+i)*4;e+=Math.abs(d[k+1]-d[k-3])}return +(e/(w*h)).toFixed(2)},sel);
  // ---------- yard ----------
  const geo=async sel=>p.evaluate(sel=>{const d=document.querySelector(sel),r=d.getBoundingClientRect();return{top:r.top+scrollY-64,len:r.height-(innerHeight-64),h:r.height}},sel);
  const go=async y=>{await p.evaluate(y=>window.scrollTo({top:y,behavior:'instant'}),y)};
  const Y=await geo('.tf-yard');ok(Y.len>z.height*1.9,`${name} yard: scrub distance ${Math.round(Y.len)}px = ${(Y.len/z.height).toFixed(2)} screens`);
  await go(Y.top+Y.len*.02);await p.waitForTimeout(2500);
  const first=await sig('.tf-yard canvas');ok(first&&first.sd>8,`${name} yard: a picture is on the canvas ${JSON.stringify(first)}`);
  const pin=await p.evaluate(()=>{const c=document.querySelector('.tf-yard canvas').getBoundingClientRect(),s=document.querySelector('.tf-yard-steps li[data-on]')?.getBoundingClientRect(),dock=document.querySelector('.tf-dock'),dr=dock&&getComputedStyle(dock).display!=='none'&&getComputedStyle(dock).visibility!=='hidden'?dock.getBoundingClientRect():null;return{film:[Math.round(c.left),Math.round(c.top),Math.round(c.width),Math.round(c.height)],step:s?[Math.round(s.top),Math.round(s.bottom)]:null,dockTop:dr?Math.round(dr.top):null,vh:innerHeight,vw:innerWidth,over:document.documentElement.scrollWidth-innerWidth}});
  ok(pin.film[1]>=64&&pin.film[1]+pin.film[3]<=pin.vh&&pin.over<=0,`${name} yard: film inside the screen ${JSON.stringify(pin)}`);
  ok(pin.step&&pin.step[0]>=pin.film[1]&&pin.step[1]<=pin.film[1]+pin.film[3],`${name} yard: active step visible on the film (step ${pin.step})`);
  // every small scroll step should change the picture (cross-fade between frames)
  let changes=0,prev=null;const steps=40,stepPx=4;for(let i=0;i<steps;i++){await go(Y.top+Y.len*.3+i*stepPx);await p.waitForTimeout(140);const g=await sig('.tf-yard canvas');if(prev!==null&&g.hash!==prev)changes++;prev=g.hash}
  ok(changes>=steps*.3,`${name} yard: picture changed on ${changes} of ${steps-1} scroll steps of ${stepPx}px`);   // whole frames on purpose: blending two smears the picture
  // at rest the picture is one whole frame: stop, wait, compare two readings
  await p.waitForTimeout(700);const r1=await sig('.tf-yard canvas');await p.waitForTimeout(400);const r2=await sig('.tf-yard canvas');ok(r1.hash===r2.hash,`${name} yard: still at rest`);
  const acts=[];for(const f of[.1,.5,.9]){await go(Y.top+Y.len*f);await p.waitForTimeout(700);acts.push(await p.evaluate(()=>[...document.querySelectorAll('.tf-yard-steps li')].findIndex(n=>n.hasAttribute('data-on'))))}
  ok(acts.join()==='0,1,2',`${name} yard: steps take their turn ${acts}`);
  const bar=await p.evaluate(()=>document.querySelector('.tf-yard [data-bar]').style.transform);ok(Math.abs(parseFloat(bar.slice(7))-.9)<.02,`${name} yard: progress rail ${bar}`);
  await go(Y.top+Y.len*.5);await p.waitForTimeout(1500);const sh=await sharp('.tf-yard canvas');ok(sh>3,`${name} yard: sharp sheet in use (edge energy ${sh})`);
  if(process.env.SHOT)await p.screenshot({path:`film/${name}_yard.png`});
  // ---------- parked scene ----------
  const F=await geo('#parked');await go(F.top+F.len*.3);await p.waitForTimeout(2500);
  const fin=await sig('#parked canvas');const st=await p.evaluate(()=>({ready:document.getElementById('parked').dataset.ready,op:document.querySelector('#parked canvas').style.opacity}));
  ok(fin&&fin.sd>5&&st.ready==='1'&&st.op==='1',`${name} parked: film showing ${JSON.stringify(fin)} ${JSON.stringify(st)}`);
  changes=0;prev=null;for(let i=0;i<steps;i++){await go(F.top+F.len*.2+i*stepPx);await p.waitForTimeout(140);const g=await sig('#parked canvas');if(prev!==null&&g.hash!==prev)changes++;prev=g.hash}
  ok(changes>=steps*.7,`${name} parked: picture changed on ${changes} of ${steps-1} scroll steps of ${stepPx}px`);
  await go(F.top+F.len);await p.waitForTimeout(1200);const cta=await p.evaluate(()=>{const q=document.querySelector('#parked .tk-getin').parentElement;return{op:+q.style.opacity,inert:q.inert}});ok(cta.op>.95&&!cta.inert,`${name} parked: Get In shown at the end ${JSON.stringify(cta)}`);
  const fsh=await sharp('#parked canvas');ok(fsh>.6,`${name} parked: sharp sheet in use (edge energy ${fsh})`);
  if(process.env.SHOT)await p.screenshot({path:`film/${name}_parked.png`});
  // back to the top: the hero still plays after resting
  await go(0);await p.waitForTimeout(1500);const hero=await sig('#home canvas');ok(hero&&hero.sd>5,`${name} hero: picture after returning ${JSON.stringify(hero)}`);
  ok(!errs.length,`${name}: no page errors ${errs.join(' | ')}`);await c.close()}
await b.close();s.close();console.log(bad?`FAILED ${bad}`:'ALL PASSED')})()
