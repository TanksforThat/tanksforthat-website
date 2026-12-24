// The Corporate wall of white cubes, the orange Abbot, the blue car at Team Building, the For Sale board, the restoration list
const {chromium}=require('playwright');const serve=require('./serve2.js');const fs=require('fs');
const OUT='/home/user/tanksforthat-website/work/cubes';fs.mkdirSync(OUT,{recursive:true});
const fails=[];const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);c||fails.push(m)};
(async()=>{const port=9700+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();
const PICK=(process.env.SIZES||'').split(',').filter(Boolean);await Promise.all([['phone',390,664,true],['desk',1280,800,false],['zh',390,664,true,true],['reduced',1280,800,false,false,true]].filter(x=>!PICK.length||PICK.includes(x[0])).map(async([name,w,h,touch,zh,red])=>{
  const c=await b.newContext({viewport:{width:w,height:h},hasTouch:touch,isMobile:touch,deviceScaleFactor:touch?2:1,reducedMotion:red?'reduce':'no-preference'}),p=await c.newPage();const errs=[],bad=[];
  p.on('pageerror',e=>errs.push(e.message));p.on('response',r=>r.status()>=400&&bad.push(r.url()));
  await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1500);
  if(zh){await p.evaluate(()=>[...document.querySelectorAll('button')].find(q=>q.textContent.trim()==='中文')?.click());await p.waitForTimeout(500)}
  const g=await p.evaluate(()=>{const e=document.querySelector('[data-pin]').parentElement.parentElement,r=e.getBoundingClientRect();return{top:r.top+scrollY-64,len:r.height,h:innerHeight-64}});const J=(g.len-g.h)/(zh?7.5:11.5);   /* the Chinese lane has 8 stops: from Film on, two sooner */
  const go=(U,ms=700)=>p.evaluate(async([y,ms])=>{const y0=scrollY,t0=performance.now();for(;;){const k=Math.min(1,(performance.now()-t0)/ms);scrollTo({top:y0+(y-y0)*k,behavior:'instant'});if(k>=1)break;await new Promise(requestAnimationFrame)}},[g.top+(zh&&U>6?U-2:U)*J,ms]);
  const shot=n=>p.screenshot({path:`${OUT}/${name}_${n}.png`});
  const vis=()=>p.evaluate(()=>['abbot','alt','limo','tac','orange'].filter(k=>getComputedStyle(document.querySelector(`[data-${k}]`)).visibility!=='hidden').join());
  /* how much of the canvases is near white: the cubes */
  const white=()=>p.evaluate(()=>{const r=[];for(const c of document.querySelectorAll('[data-pin]>canvas')){const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=16)d[i+3]>200&&d[i]>170&&d[i+1]>170&&d[i+2]>170&&n++;r.push(n)}return r});
  await go(3);await p.waitForTimeout(900);await shot('team');ok(await p.evaluate(()=>[...document.querySelectorAll('[data-car]')].filter(x=>x.style.visibility==='visible'&&/car-b/.test(x.innerHTML)).length===1),name+': the blue car is at Team Building');
  await go(7.76,1200);await p.waitForTimeout(500);await shot('0_before');const w0=await white();ok(red||w0[0]+w0[1]>150,name+': the wall stands before the tank '+w0);
  const run=go(8,1500);if(!red)for(let i=1;i<=6;i++){await p.waitForTimeout(170);await shot('1_hit'+i)}await run;await p.waitForTimeout(1600);await shot('2_after');
  ok(await vis()==='orange',name+': the orange Abbot at Corporate ('+await vis()+')');const w1=await white();ok(w1[0]+w1[1]>150,name+': the cubes lie round it '+w1);
  await p.waitForTimeout(1500);const a=await white();await p.waitForTimeout(600);const a2=await white();ok(Math.abs(a[0]+a[1]-a2[0]-a2[1])<60,name+': the cubes have come to rest '+a+' | '+a2);
  if(!red){await go(7.3,900);await p.waitForTimeout(1500);await shot('3_back');const w=await p.evaluate(()=>1);ok(await vis()==='alt',name+': back to the Chieftain in reverse')}
  await go(9);await p.waitForTimeout(1200);ok(await vis()==='abbot',name+': green again at the next stop ('+await vis()+')');await shot('4_next');
  if(!zh){await go(10,1000);await p.waitForTimeout(1200);await shot('5_resto');const r=await p.evaluate(()=>{const q=document.querySelector('.tk-work').getBoundingClientRect(),z=document.querySelector('.tk-work').parentElement.getBoundingClientRect();return[q.bottom-z.bottom,q.top-z.top]});ok(Math.abs(r[0])<2&&r[1]>40,name+': the restoration list sits at the bottom of its picture '+r);
  const on=()=>p.evaluate(()=>document.querySelector('[data-sale]').dataset.on==='1');ok(!await on(),name+': no board yet');await go(10.7,600);await p.waitForTimeout(900);await shot('6_early');ok(await on(),name+': the board is on as Vehicle Sales arrives');await go(11,1000);await p.waitForTimeout(1200);await shot('6_sale');ok(await on(),name+': For Sale board at Vehicle Sales');
  if(!red)for(const l of touch?[.05,.2]:[.2,.4,.55]){await p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),g.top+g.len-g.h+l*g.h);await p.waitForTimeout(700);await shot('7_on'+l);ok(await on(),name+': the board is still on '+l+' into parking')}
  
  await p.evaluate(async()=>{for(let i=0;i<20;i++){scrollBy({top:innerHeight*.04,behavior:'instant'});await new Promise(requestAnimationFrame)}});await p.waitForTimeout(900);await shot('7_leave');ok(red||!await on(),name+': the board is gone before the tank parks')}
  await p.evaluate(()=>document.querySelector('#estimate').scrollIntoView({behavior:'instant'}));await p.waitForTimeout(900);
  const t=await p.evaluate(()=>({n:document.querySelectorAll('#estimate .pick-t').length,h:[...new Set([...document.querySelectorAll('#estimate .pick-t')].map(x=>Math.round(x.getBoundingClientRect().height)))],bad:[...document.querySelectorAll('#estimate .pick-t strong,#estimate .pick-t small')].filter(x=>x.scrollWidth>x.clientWidth+1).length,g:[...document.querySelectorAll('#estimate .pick-h')].map(x=>x.textContent),ov:document.documentElement.scrollWidth>innerWidth}));ok(zh?!!await p.locator('#estimate [class*=vip]').count()&&!t.ov:t.n===21&&t.h.length===1&&!t.bad&&!t.ov,name+': picker '+JSON.stringify(t));
  await p.locator('#estimate').screenshot({path:`${OUT}/${name}_pick.png`});ok(await p.evaluate(()=>!document.querySelector('.tf-jump')),name+': no group buttons');
  ok(!errs.length&&!bad.length,name+': no errors '+errs+bad);await c.close()}));
await b.close();s.close();console.log(fails.length?'FAILED '+fails.length+'\n'+fails.join('\n'):'ALL PASSED');process.exit(0)})();
