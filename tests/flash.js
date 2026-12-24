// Camera flashes: how soon after a camera comes into play does it fire, is it on screen, and never 4 in a second
const {chromium}=require('playwright');const serve=require('./serve2.js');
let bad=0;const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);c||bad++};
(async()=>{const port=9900+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();
for(const[name,w,h,t]of[['phone',390,664,1],['desk',1280,800,0],['tablet',820,1180,1]])for(const secs of[1.2,4]){
  const c=await b.newContext({viewport:{width:w,height:h},hasTouch:!!t,isMobile:!!t}),p=await c.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));
  await p.addInitScript(()=>{window.LOG=[];const a=Element.prototype.animate;Element.prototype.animate=function(...x){if(this.className==='tk-snap-glow'){const r=this.getBoundingClientRect(),v=[...document.querySelectorAll('.tk-snap')].indexOf(this.parentElement);LOG.push({t:performance.now(),cam:v,y:Math.round(r.top+r.height/2),lag:Math.round(performance.now()-(window.GO?.[v]??0))})}return a.apply(this,x)}});
  await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1000);
  const r=await p.evaluate(async secs=>{window.GO={};document.querySelectorAll('.tk-snap').forEach((x,i)=>new MutationObserver(()=>{if(x.dataset.go==='1')GO[i]=performance.now()}).observe(x,{attributes:true}));
    const e=document.querySelector('[data-pin]').parentElement.parentElement,q=e.getBoundingClientRect(),top=q.top+scrollY-64,J=(q.height-(innerHeight-64))/11.5,to=(U)=>top+U*J;
    scrollTo({top:to(6),behavior:'instant'});await new Promise(r=>setTimeout(r,900));LOG.length=0;const t0=performance.now();
    await new Promise(done=>{const f=()=>{const k=(performance.now()-t0)/1e3/secs;scrollTo({top:to(6+Math.min(k,1)*1.0),behavior:'instant'});k<1?requestAnimationFrame(f):done()};f()});
    const arrive=performance.now();await new Promise(r=>setTimeout(r,7500));return{arrive,h:innerHeight,log:LOG,go:GO}},secs);
  const L=r.log,ts=L.map(x=>x.t),first={};for(const x of L)first[x.cam]??={lag:Math.max(0,Math.round(x.t-r.go[x.cam]))};const F=Object.values(first);
  let most=0;for(const t of ts)most=Math.max(most,ts.filter(u=>u>=t&&u<t+1000).length);
  ok(F.length>=2&&F.every(x=>x.lag<=1300)&&Math.min(...F.map(x=>x.lag))<60,`${name} ${secs}s scroll: first flash per camera after ${F.map(x=>x.lag+' ms').join(', ')}`);
  ok(ts[0]<r.arrive+100,`${name} ${secs}s: first flash ${Math.round(r.arrive-ts[0])} ms before the tank stops`);
  ok(L.every(x=>x.y>40&&x.y<r.h+10),`${name}: every flash on screen (${L.map(x=>x.y)})`);ok(most<=3,`${name}: at most ${most} flashes in any second`);
  ok(ts.some(t=>t>r.arrive+4500),`${name}: still flashing while parked at the stop`);ok(!errs.length,`${name}: no errors ${errs}`);await c.close()}
console.log(bad?`${bad} FAILED`:'ALL PASSED');await b.close();s.close();process.exit(bad?1:0)})();
