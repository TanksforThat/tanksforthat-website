// Chieftain checks: firing, reduced motion, Chinese labels, awkward viewport sizes, dragging through a gate. env OUT
const {chromium,devices}=require('playwright');const serve=require('./serve2.js');const fs=require('fs');
const OUT=process.env.OUT||'/home/user/tanksforthat-website/work/ch3';fs.mkdirSync(OUT,{recursive:true});
const go=(p,u)=>p.evaluate(u=>{const e=document.querySelector('[data-tilt]').parentElement,r=e.getBoundingClientRect(),h=innerHeight-64;scrollTo({top:r.top+scrollY-64+(r.height-h)*u/11.5,behavior:'instant'})},u);
const state=p=>p.evaluate(()=>{const q=s=>document.querySelector(s),v=e=>e?getComputedStyle(e).visibility:'-',r=e=>{const b=e.getBoundingClientRect();return[Math.round(b.left),Math.round(b.top),Math.round(b.right),Math.round(b.bottom)]};
  return{abb:v(q('[data-abbot]')),alt:v(q('[data-alt]')),lim:v(q('[data-limo]')),tac:v(q('[data-tac]')),org:v(q('[data-orange]')),clipA:q('[data-abbot]').style.clipPath,clipC:q('[data-alt]').style.clipPath,hud:q('[data-hud]').innerText.replace(/\s+/g,' '),altBox:r(q('[data-alt]')),abbBox:r(q('[data-abbot]')),vw:innerWidth,vh:innerHeight,sw:document.documentElement.scrollWidth-innerWidth}});
(async()=>{const port=9400+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();let bad=0;const ok=(c,m)=>{console.log(c?'PASS':'FAIL',m);c||bad++};
const open=async(opt)=>{const c=await b.newContext(opt),p=await c.newPage();p.errs=[];p.on('pageerror',e=>p.errs.push(e.message.slice(0,200)));await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1400);return p};
// 1 fire as the Chieftain
{const p=await open({viewport:{width:1280,height:800}});await go(p,7.5);await p.waitForTimeout(1100);const hb=await p.locator('[data-handle]').boundingBox();const y0=await p.evaluate(()=>scrollY);
 await p.evaluate(()=>{window.__fl={disp:'none'};const f=document.querySelector('[data-cflash]'),t0=performance.now(),w=()=>{if(getComputedStyle(f).display==='block'&&window.__fl.disp==='none'){const r=f.getBoundingClientRect(),m=document.querySelector('[data-cbarrel]').getBoundingClientRect();window.__fl={disp:'block',cx:Math.round(r.left+r.width/2),cy:Math.round(r.top+r.height/2),gunBottom:Math.round(m.bottom),gunLeft:Math.round(m.left),gunRight:Math.round(m.right)}}performance.now()-t0<600&&requestAnimationFrame(w)};requestAnimationFrame(w)});
 await p.mouse.click(hb.x+hb.width/2,hb.y+hb.height/2);await p.waitForTimeout(40);await p.screenshot({path:OUT+'/fire_desk_1.png',clip:{x:340,y:64,width:600,height:736}});
 const fl=await p.evaluate(()=>({...window.__fl,barrel:document.querySelector('[data-cbarrel]').style.transform}));
 await p.waitForTimeout(260);await p.screenshot({path:OUT+'/fire_desk_2.png',clip:{x:340,y:64,width:600,height:736}});await p.waitForTimeout(700);await p.screenshot({path:OUT+'/fire_desk_3.png',clip:{x:340,y:64,width:600,height:736}});
 console.log('fire',JSON.stringify(fl));ok(fl.disp==='block','Chieftain muzzle flash shows on tap');ok(Math.abs(await p.evaluate(y=>scrollY-y,y0))<2,'tap does not scroll');ok(/rotate\(-?1[0-9]|rotate\(-?2[0-9]/.test(fl.barrel),'Chieftain traverse limited ('+fl.barrel+')');ok(!p.errs.length,'no errors (fire)');await p.context().close()}
// 2 phone fire
{const p=await open({...devices['iPhone 13'],defaultBrowserType:undefined});await go(p,1.15);await p.waitForTimeout(1100);const hb=await p.locator('[data-handle]').boundingBox();await p.touchscreen.tap(hb.x+hb.width/2,hb.y+hb.height/2);await p.waitForTimeout(40);
 await p.screenshot({path:OUT+'/fire_phone_1.png',clip:{x:0,y:64,width:390,height:600}});await p.waitForTimeout(300);await p.screenshot({path:OUT+'/fire_phone_2.png',clip:{x:0,y:64,width:390,height:600}});
 const st=await state(p);ok(st.alt==='visible'&&st.abb==='hidden','phone: Chieftain at the car');ok(st.sw===0,'phone: no sideways overflow');ok(!p.errs.length,'no errors (phone fire)');await p.context().close()}
// 3 reduced motion: never a half-and-half tank
{const p=await open({viewport:{width:1280,height:800},reducedMotion:'reduce'});let halves=0,seenC=0;for(const u of[.5,.6,.7,.8,.9,1.2,1.5,1.6,1.7,1.8,6.7,6.9,7.5,8.5,8.7,9.5]){await go(p,u);await p.waitForTimeout(250);const st=await state(p);if(st.clipA!=='none'||st.clipC!=='none'||[st.abb,st.alt,st.lim,st.tac,st.org].filter(x=>x==='visible').length!==1)halves++;if(st.alt==='visible')seenC++}
 ok(halves===0,'reduced motion: whole vehicle only');ok(seenC>=4,'reduced motion: Chieftain still appears ('+seenC+')');await p.screenshot({path:OUT+'/still.png'});ok(!p.errs.length,'no errors (reduced)');await p.context().close()}
// 4 Chinese labels
{const p=await open({viewport:{width:1280,height:800}});await p.evaluate(()=>{const bs=[...document.querySelectorAll('button')].filter(x=>/中文/.test(x.textContent));bs[0]?.click()});await p.waitForTimeout(900);await go(p,.75);await p.waitForTimeout(1100);
 const t=await p.evaluate(()=>[...document.querySelectorAll('.tk-gate span')].map(x=>x.textContent).join('|')+' // '+document.querySelector('[data-hud]').innerText.replace(/\s+/g,' '));console.log('zh',t);ok(/速度与激情/.test(t),'Chinese gate label');await p.screenshot({path:OUT+'/zh.png',clip:{x:340,y:64,width:600,height:736}});await p.context().close()}
// 5 awkward sizes: the whole Chieftain stays on screen, nothing overflows
for(const[name,opt]of[['laptop',{viewport:{width:1366,height:768}}],['short',{viewport:{width:1280,height:620}}],['tablet',{viewport:{width:820,height:1180}}],['land',{viewport:{width:844,height:390},hasTouch:true,isMobile:true}],['se',{...devices['iPhone SE'],defaultBrowserType:undefined}],['wide',{viewport:{width:1920,height:1080}}],['w1050',{viewport:{width:1050,height:800}}]]){
  const p=await open(opt);for(const u of[1.15,7.5]){await go(p,u);await p.waitForTimeout(1000);const st=await state(p);const top=st.altBox[1],bot=st.altBox[3];
    ok(st.alt==='visible'&&top>=64+30&&bot<=st.vh-0&&st.sw===0,`${name} U${u}: Chieftain on screen top ${top} bottom ${bot} of ${st.vh}, overflow ${st.sw}`);
    await p.screenshot({path:`${OUT}/${name}_${String(u).replace('.','_')}.png`})}
  const h=await p.evaluate(()=>{const e=document.querySelector('.tf-hud'),r=e.getBoundingClientRect(),k=[...e.children].filter(x=>getComputedStyle(x).display!=='none'),l=k[k.length-1].getBoundingClientRect(),m=k[k.length-2].getBoundingClientRect();return{w:Math.round(r.width),gap:Math.round(l.left-m.right),right:Math.round(r.right-l.right),txt:e.innerText.replace(/\s+/g,' ')}});
  /* phones have no readout strip */
  const narrow=await p.evaluate(()=>innerWidth<768);ok(narrow||(h.gap>=6&&h.right>=0),`${name}: instrument strip fits (gap ${h.gap}, "${h.txt}")`);ok(!p.errs.length,'no errors ('+name+')');await p.context().close()}
// 6 drag the tank down through the first gate and back
{const p=await open({viewport:{width:1280,height:800}});await go(p,.3);await p.waitForTimeout(900);const hb=await p.locator('[data-handle]').boundingBox(),x=hb.x+hb.width/2,y=hb.y+hb.height/2;const a=await state(p);
 await p.mouse.move(x,y);await p.mouse.down();for(let i=1;i<=20;i++){await p.mouse.move(x,y+i*4);await p.waitForTimeout(30)}await p.waitForTimeout(700);const mid=await state(p);await p.screenshot({path:OUT+'/drag_mid.png',clip:{x:340,y:64,width:600,height:736}});
 for(let i=1;i<=30;i++){await p.mouse.move(x,y+80+i*4);await p.waitForTimeout(30)}await p.waitForTimeout(900);const c=await state(p);await p.mouse.up();await p.waitForTimeout(600);
 console.log('drag',a.hud,'|',mid.hud,mid.clipA,'|',c.hud,c.clipA);ok(/Abbot/i.test(a.hud)&&/Chieftain/i.test(mid.hud)&&/Abbot/i.test(c.hud),'dragging through the gates changes the vehicle and back');ok(!p.errs.length,'no errors (drag)');await p.context().close()}
console.log(bad?`FAILED ${bad}`:'ALL PASSED');await b.close();s.close()})()
