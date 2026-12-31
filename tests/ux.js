// Interaction checks for the interface layer: menus, language, jumps, reduced motion, accordions, lightbox.
const {chromium,devices}=require('playwright');const serve=require('./serve2.js');const fs=require('fs');
const OUT=process.env.OUT||'ux1';fs.mkdirSync(OUT,{recursive:true});
const res=[];const ok=(name,cond,extra='')=>{res.push([cond?'PASS':'FAIL',name,extra]);console.log(cond?'PASS':'FAIL',name,extra)};
(async()=>{const port=9800+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch(),url=`http://localhost:${port}/`;
const page=async opt=>{const c=await b.newContext(opt),p=await c.newPage();p.errs=[];p.on('pageerror',e=>{p.errs.push(e.message);console.log('ERR',e.message.slice(0,200))});await p.goto(url);await p.waitForTimeout(1500);return p};
const phoneOpt={...devices['iPhone 13'],defaultBrowserType:undefined,deviceScaleFactor:1};
const topOf=(p,sel)=>p.evaluate(sel=>Math.round(document.querySelector(sel).getBoundingClientRect().top),sel);
// ---------- phone
{const p=await page(phoneOpt);
 await p.tap('.tf-burger');await p.waitForTimeout(450);
 ok('phone: menu opens',await p.evaluate(()=>{const m=document.querySelector('#tf-menu');return !!m&&getComputedStyle(m).display!=='none'&&m.getBoundingClientRect().height>300}));
 await p.screenshot({path:`${OUT}/phone_menu.png`});
 ok('phone: menu links are big enough',await p.evaluate(()=>[...document.querySelectorAll('#tf-menu a')].every(a=>a.getBoundingClientRect().height>=30)),await p.evaluate(()=>JSON.stringify([...document.querySelectorAll('#tf-menu a')].map(a=>Math.round(a.getBoundingClientRect().height)))));
 ok('phone: page locked behind menu',await p.evaluate(()=>getComputedStyle(document.documentElement).overflowY==='hidden'||document.documentElement.hasAttribute('data-menu')));
 await p.evaluate(()=>[...document.querySelectorAll('#tf-menu .tf-menu-main a')].find(a=>/fleet/i.test(a.textContent)).click());await p.waitForTimeout(1200);
 ok('phone: menu link closes menu and lands on fleet',await p.evaluate(()=>!document.querySelector('#tf-menu'))&&Math.abs(await topOf(p,'#fleet')-64)<8,'fleet top '+await topOf(p,'#fleet'));
 ok('phone: nothing floats over the fleet',await p.evaluate(()=>!document.querySelector('.tf-dock')));
 const Q=p.locator('.tf-nav-tools .tf-btn');ok('phone: quote button always in the top bar',await Q.isVisible()&&(await Q.boundingBox()).height>=44&&/^(Quote|报价)$/.test((await Q.innerText()).trim()),await Q.innerText());
 await Q.click();await p.waitForTimeout(1300);
 ok('phone: quote button lands on the picker',Math.abs(await topOf(p,'#estimate')-64)<8,'estimate top '+await topOf(p,'#estimate'));
 // language
 await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}));await p.waitForTimeout(400);
 await p.evaluate(()=>[...document.querySelectorAll('.tf-lang button')].find(x=>x.textContent==='中文').click());await p.waitForTimeout(700);
 ok('phone zh: headline is Chinese',await p.evaluate(()=>/都有坦克/.test(document.querySelector('#home h1').textContent)));
 ok('phone zh: nothing wider than the screen',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)<=0);
 await p.screenshot({path:`${OUT}/phone_zh_hero.png`});
 await p.tap('.tf-burger');await p.waitForTimeout(450);await p.screenshot({path:`${OUT}/phone_zh_menu.png`});await p.tap('.tf-burger');
 for(const [id,tag] of [['#services','intro'],['#about','about'],['#fleet','fleet'],['#contact','contact']]){await p.evaluate(id=>{const e=document.querySelector(id);scrollTo({top:e.getBoundingClientRect().top+scrollY-64,behavior:'instant'})},id);await p.waitForTimeout(800);await p.screenshot({path:`${OUT}/phone_zh_${tag}.png`})}
 ok('phone: no page errors',p.errs.length===0,p.errs.join(' | ').slice(0,200));await p.context().close()}
// ---------- desktop
{const p=await page({viewport:{width:1440,height:900}});
 await p.hover('.tf-drop');await p.waitForTimeout(400);
 ok('desk: services menu opens on hover',await p.evaluate(()=>{const m=document.querySelector('.tf-mega');const c=getComputedStyle(m);return c.visibility==='visible'&&+c.opacity>.9}));
 await p.screenshot({path:`${OUT}/desk_mega.png`});
 ok('desk: services menu inside the screen',await p.evaluate(()=>{const r=document.querySelector('.tf-mega').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth}));
 await p.mouse.move(700,600);await p.waitForTimeout(300);
 await p.click('.tf-nav-links a[href="#contact"]');await p.waitForTimeout(1100);
 ok('desk: far jump to contact lands',Math.abs(await topOf(p,'#contact')-64)<8,'contact top '+await topOf(p,'#contact'));
 ok('desk: page visible again after the cut',await p.evaluate(()=>!document.documentElement.hasAttribute('data-cut')&&+getComputedStyle(document.querySelector('main')).opacity>.95));
 // accordion
 await p.evaluate(()=>{const h=document.querySelector('.tf-fhold'),r=h.getBoundingClientRect();scrollTo({top:r.top+scrollY-64+(r.height-h.firstElementChild.offsetHeight)*.36,behavior:'instant'})});await p.waitForTimeout(700);
 {await p.waitForTimeout(900);const q=await p.evaluate(()=>{const R=s=>{const g=document.createRange();g.selectNodeContents(document.querySelector(s));return g.getBoundingClientRect()};const a=R('.tf-fire-q'),b=R('.tf-fire-say');return{shot:document.querySelector('.tf-fire-row').dataset.shot,w:Math.max(a.right,b.right),o:+getComputedStyle(document.querySelector('.tf-fire-say')).opacity}});ok('the gun fires at the questions, and the words fit',q.shot==='1'&&q.o===1&&q.w<=await p.evaluate(()=>innerWidth),JSON.stringify(q))}
 const h0=await p.evaluate(()=>document.querySelector('.tf-qa .tf-qa-a').getBoundingClientRect().height);await p.click('.tf-qa button');await p.waitForTimeout(500);
 const h1=await p.evaluate(()=>document.querySelector('.tf-qa .tf-qa-a').getBoundingClientRect().height);ok('desk: answer opens',h0<2&&h1>30,`${h0} -> ${h1}`);await p.screenshot({path:`${OUT}/desk_faq.png`});
 // lightbox
 await p.evaluate(()=>{const e=document.querySelector('#gallery');scrollTo({top:e.getBoundingClientRect().top+scrollY-64,behavior:'instant'})});await p.waitForTimeout(700);
 await p.click('.tf-shot');await p.waitForTimeout(500);ok('desk: photo opens large',await p.evaluate(()=>!!document.querySelector('[role=dialog] img, .fixed.inset-0 img')));await p.screenshot({path:`${OUT}/desk_lightbox.png`});await p.keyboard.press('Escape');await p.waitForTimeout(300);
 // keyboard focus ring
 await p.evaluate(()=>scrollTo({top:0,behavior:'instant'}));await p.waitForTimeout(300);await p.keyboard.press('Tab');await p.keyboard.press('Tab');
 ok('desk: keyboard focus is visible',await p.evaluate(()=>{const a=document.activeElement;const c=getComputedStyle(a);return a!==document.body&&c.outlineStyle!=='none'&&parseFloat(c.outlineWidth)>=2}),await p.evaluate(()=>document.activeElement.outerHTML.slice(0,80)));
 // sub-page and back to a home section
 await p.evaluate(()=>document.querySelector('.tf-mega a[href="/services/car-crushing"]').click());await p.waitForTimeout(900);
 ok('desk: service page opens from the menu',await p.evaluate(()=>/crush/i.test(document.querySelector('h1').textContent)),await p.evaluate(()=>document.querySelector('h1').innerText.replace(/\n/g,' ')));
 await p.screenshot({path:`${OUT}/desk_service.png`});
 await p.click('.tf-nav-links a[href="/#fleet"]');await p.waitForTimeout(1500);
 ok('desk: from a service page, Fleet goes home to the fleet',Math.abs(await topOf(p,'#fleet')-64)<60,'fleet top '+await topOf(p,'#fleet'));
 ok('desk: no page errors',p.errs.length===0,p.errs.join(' | ').slice(0,200));await p.context().close()}
// ---------- reduced motion
{const p=await page({viewport:{width:1280,height:800},reducedMotion:'reduce'});
 ok('still: hero is one screen',await p.evaluate(()=>document.querySelector('#home').getBoundingClientRect().height<=innerHeight));
 ok('still: nothing hidden waiting for a reveal',await p.evaluate(()=>!document.documentElement.classList.contains('tf-js')&&[...document.querySelectorAll('[data-rv]')].every(e=>+getComputedStyle(e).opacity===1)));
 await p.screenshot({path:`${OUT}/still_hero.png`});
 ok('still: no page errors',p.errs.length===0);await p.context().close()}
// ---------- tablet upright and small laptop
for(const [name,vp] of [['ipad',{width:768,height:1024}],['laptop',{width:1280,height:640}],['wide',{width:1920,height:1080}],['se',{width:320,height:568}]]){const p=await page({viewport:vp,hasTouch:name!=='laptop'&&name!=='wide',isMobile:name==='se'||name==='ipad'});
 await p.screenshot({path:`${OUT}/${name}_hero.png`});
 const fit=await p.evaluate(()=>{const c=document.querySelector('.tf-hero-copy').getBoundingClientRect(),pin=document.querySelector('.tf-hero-pin').getBoundingClientRect();return{top:Math.round(c.top-pin.top),bottom:Math.round(pin.bottom-c.bottom),over:document.documentElement.scrollWidth-innerWidth}});
 ok(name+': hero copy fits inside the first screen',fit.top>=0&&fit.bottom>=0&&fit.over<=0,JSON.stringify(fit));
 await p.evaluate(()=>scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}));await p.waitForTimeout(700);await p.screenshot({path:`${OUT}/${name}_foot.png`});
 ok(name+': footer mark fits',await p.evaluate(()=>{const m=document.querySelector('.tf-foot-mark');const r=document.createRange();r.selectNodeContents(m);const q=r.getBoundingClientRect();return q.left>=0&&q.right<=innerWidth}));
 await p.context().close()}
await b.close();s.close();const bad=res.filter(r=>r[0]==='FAIL');console.log(`\n${res.length-bad.length}/${res.length} passed`);process.exit(bad.length?1:0)})()
