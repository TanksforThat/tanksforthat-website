// Round 6 checks: zombies walk on and off once, flashes run only while the tank is in shot, spec lines per vehicle, prices, phone, no admin link
const {chromium}=require('playwright');const serve=require('./serve2.js');const fs=require('fs');
const OUT='/home/user/tanksforthat-website/work/r6';fs.mkdirSync(OUT,{recursive:true});
const fails=[];const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);c||fails.push(m)};
(async()=>{const port=9500+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();
const PICK=(process.env.SIZES||'').split(',').filter(Boolean);for(const[name,w,h,touch,zh,red]of[['phone',390,664,true],['small',320,568,true],['desk',1280,800,false],['tablet',820,1180,true],['phonezh',390,664,true,true],['reduced',1280,800,false,false,true]].filter(x=>!PICK.length||PICK.includes(x[0]))){
  const c=await b.newContext({viewport:{width:w,height:h},hasTouch:touch,isMobile:touch,deviceScaleFactor:name==='phone'?2:1,reducedMotion:red?'reduce':'no-preference'}),p=await c.newPage();const errs=[],bad=[];
  p.on('pageerror',e=>errs.push(e.message));p.on('response',r=>r.status()>=400&&bad.push(r.url()));
  await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1200);
  if(zh){await p.evaluate(()=>[...document.querySelectorAll('button')].find(q=>q.textContent.trim()==='中文')?.click());await p.waitForTimeout(500)}
  const g=await p.evaluate(()=>{const e=document.querySelector('[data-pin]').parentElement.parentElement,r=e.getBoundingClientRect();return{top:r.top+scrollY-64,len:r.height,h:innerHeight-64}});const J=(g.len-g.h)/(zh?7.5:11.5);
  const go=async U=>p.evaluate(async y=>{const y0=scrollY;for(let k=1;k<=30;k++){scrollTo({top:y0+(y-y0)*k/30,behavior:'instant'});await new Promise(requestAnimationFrame)}},g.top+U*J);
  const spec=()=>p.evaluate(()=>[...document.querySelectorAll('.tf-spec')].filter(x=>getComputedStyle(x).display!=='none').map(x=>{const r=x.getBoundingClientRect();return{t:x.innerText.replace(/\s+/g,' '),n:x.children.length,cut:[...x.querySelectorAll('dd')].some(q=>q.getBoundingClientRect().right>r.right+.5)||[...x.children].some((q,i,a)=>a[i+1]&&Math.abs(a[i+1].getBoundingClientRect().top-q.getBoundingClientRect().top)<3&&q.getBoundingClientRect().right>a[i+1].getBoundingClientRect().left+.5)}}));
  for(const[U,want]of zh?[[0,/105/],[1.1,/利兰/],[4,/FV432/],[5.4,/L60/],[7,/1965/]]:[[0,/105/],[1.1,/120|Leyland|利兰/],[4,/FV432/],[5,/7 a side|每侧/],[7.4,/L60/],[10,/105/]]){await go(U);await p.waitForTimeout(700);const q=await spec();ok(q.length===1&&want.test(q[0].t)&&!q[0].cut,`${name} U${U}: one spec list, right vehicle, nothing cut (${JSON.stringify(q)})`);if(U===10)await p.screenshot({path:`${OUT}/${name}_rest.png`})}
  await go(4);await p.waitForTimeout(400);await go(6);
  ok(await p.evaluate(zhOn=>!document.querySelector('.tk-zs')&&document.querySelectorAll('[data-zed]').length===(zhOn?0:8),!!zh),`${name}: no cartoon zombies in the photo, eight stick figures on the road`);
  await go(zh?5.3:7.3);await p.waitForTimeout(600);
  const f=await p.evaluate(()=>[...document.querySelectorAll('[data-snap]')].map(x=>[x.dataset.go,getComputedStyle(x.firstChild).animationName]));
  if(red)ok(!f.length,`${name}: no flashes`);else{ok(f.some(x=>x[0]==='1'),`${name}: flashes on for cameras near the tank (${JSON.stringify(f)})`);
    let best=0;for(let i=0;i<40;i++){const o=await p.evaluate(()=>Math.max(...[...document.querySelectorAll('.tk-snap-glow')].map(x=>+getComputedStyle(x).opacity)));if(o>best){best=o;await p.screenshot({path:`${OUT}/${name}_flash.png`})}await p.waitForTimeout(60)}ok(best>.5,`${name}: a flash is seen (${best})`)
    await go(4);await p.waitForTimeout(500);ok(await p.evaluate(()=>![...document.querySelectorAll('[data-snap]')].some(x=>x.dataset.go==='1')),`${name}: flashes off elsewhere`)}
  for(const id of['fleet','estimate']){await p.evaluate(i=>document.getElementById(i).scrollIntoView({behavior:'instant'}),id);await p.waitForTimeout(900);if(id==='estimate')await p.screenshot({path:`${OUT}/${name}_est.png`})}
  await p.evaluate(()=>[...document.querySelectorAll('.tf-veh')].forEach(x=>{x.scrollIntoView({behavior:'instant'})}));await p.waitForTimeout(900);
  const v=await p.evaluate(()=>({n:document.querySelectorAll('.tf-veh').length,tops:[...document.querySelectorAll('.tf-veh')].map(x=>Math.round(x.getBoundingClientRect().top+scrollY)),adm:[...document.querySelectorAll('a')].filter(x=>/admin/.test(x.getAttribute('href')||'')).length,tel:[...document.querySelectorAll('a[href^="tel:"]')].map(x=>x.getAttribute('href')+x.innerText)[0],wa:document.querySelector('a[href*="wa.me"]')?.href,rows:[...document.querySelectorAll('.est-rows>li>div:first-child')].map(x=>x.innerText.replace(/\s+/g,' ')),old:/7000 000000|£125|£495/.test(document.body.innerText),over:document.documentElement.scrollWidth-innerWidth}));
  ok(v.n===7&&!v.adm&&/441295768400/.test(v.tel)&&!v.old&&v.over<=0,`${name}: fleet 7, no admin link, new phone, no old prices (${JSON.stringify(v)})`);
  await p.screenshot({path:`${OUT}/${name}_fleet.png`});
  ok(!errs.length&&!bad.length,`${name}: no errors ${errs} ${bad}`);await c.close()}
console.log(fails.length?`\n${fails.length} FAILED`:'\nALL PASSED');await b.close();s.close();process.exit(fails.length?1:0)})();
