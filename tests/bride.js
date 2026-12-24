// The Tank Limo and its bride: right vehicle at each stop, bride at the wedding only, petals on a tap, gates never straddled at rest
const {chromium}=require('playwright');const serve=require('./serve2.js');const fs=require('fs');
const OUT='/home/user/tanksforthat-website/work/bride';fs.mkdirSync(OUT,{recursive:true});
const fails=[];const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);c||fails.push(m)};
const ALL=[['phone',390,664,1],['small',320,568,1],['tablet',820,1180,1],['desk',1280,800,0],['laptop',1366,620,0],['land',844,390,1],['wide',1920,1080,0],['zh',390,664,1,1],['still',1280,800,0,0,1]];
const pick=(process.env.SIZES||'').split(',').filter(Boolean);
(async()=>{const port=9600+Math.floor(Math.random()*300),s=await serve(port),b=await chromium.launch();
await Promise.all(ALL.filter(x=>!pick.length||pick.includes(x[0])).map(async([name,w,h,t,zh,red])=>{
  const c=await b.newContext({viewport:{width:w,height:h},hasTouch:!!t,isMobile:!!t,deviceScaleFactor:2,reducedMotion:red?'reduce':'no-preference'}),p=await c.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('response',r=>r.status()>=400&&errs.push(r.url()));
  await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1200);
  if(zh){await p.evaluate(()=>[...document.querySelectorAll('button')].find(q=>q.textContent.trim()==='中文')?.click());await p.waitForTimeout(400)}
  const g=await p.evaluate(()=>{const e=document.querySelector('[data-pin]').parentElement.parentElement,r=e.getBoundingClientRect();return{top:r.top+scrollY-64,len:r.height,h:innerHeight-64}}),J=(g.len-g.h)/(zh?7.5:11.5);
  const go=(U,n=26)=>p.evaluate(async([y,n])=>{const y0=scrollY;for(let k=1;k<=n;k++){scrollTo({top:y0+(y-y0)*k/n,behavior:'instant'});await new Promise(requestAnimationFrame)}},[g.top+U*J+2,n]);
  const st=()=>p.evaluate(()=>{const v=q=>document.querySelector(q),vis=q=>getComputedStyle(v(q)).visibility!=='hidden',L=v('[data-limo]').getBoundingClientRect(),d=v('.tf-dash').getBoundingClientRect();return{a:vis('[data-abbot]'),c:vis('[data-alt]'),l:vis('[data-limo]'),t:vis('[data-tac]'),o:vis('[data-orange]'),cut:v('[data-limo]').style.clipPath,bride:v('[data-bride]').dataset.on==='1',op:+getComputedStyle(v('[data-bride]')).opacity,top:Math.round(L.top),bot:Math.round(L.bottom),hud:Math.round(d.bottom),name:v('[data-hud-t]').textContent,spec:[...document.querySelectorAll('.tf-spec')].filter(x=>getComputedStyle(x).display!=='none').map(x=>x.innerText.replace(/\s+/g,' ')).join('|'),spill:[...document.querySelectorAll('.tf-spec')].some(x=>[...x.children].some(q=>q.getBoundingClientRect().right>innerWidth+.5)),over:document.documentElement.scrollWidth-innerWidth}});
  const shot=n=>p.screenshot({path:`${OUT}/${name}_${n}.png`});
  for(const[U,want]of zh?[[3,'a'],[4,'l'],[5,'c'],[6,'o'],[7,'a']]:[[3,'a'],[4,'l'],[5,'l'],[6,'t'],[8,'o']]){await go(U);await p.waitForTimeout(1300);const q=await st(),on=['a','c','l','t','o'].filter(k=>q[k]).join('');
    ok(on===want&&q.bride===(U===4),`${name} stop ${U+1}: vehicle ${on}, bride ${q.bride} (${q.name}; ${q.spec})`);
    if(U===4||U===5&&!zh){ok(q.over<=0&&!q.spill&&q.top>=q.hud-24&&q.bot<=h+6,`${name} stop ${U+1}: limo between strip and screen edge (${q.top} to ${q.bot}, strip ${q.hud}, screen ${h})`);ok(U===4?q.op>.98:q.op<.02,`${name} stop ${U+1}: bride opacity ${q.op}`);await shot('s'+U)}}
  if(!red){await go(4);await p.waitForTimeout(900);const m=await p.evaluate(()=>{const r=document.querySelector('.tk-handle').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height*.4]});const y=await p.evaluate(()=>scrollY);await p.mouse.click(...m);await p.waitForTimeout(260);await shot('petals');const f=await p.evaluate(()=>getComputedStyle(document.querySelector('[data-flash]')).display);ok(f==='none'&&Math.abs(await p.evaluate(()=>scrollY)-y)<3,`${name}: a tap throws petals, no muzzle flash`)
    await go(3);await p.waitForTimeout(300);let hit=0;for(let U=3.15;U<3.75;U+=.05){await go(U,3);await p.waitForTimeout(60);const q=await st();if(q.a&&q.l){hit++;if(hit===3)await shot('gate')}}ok(hit>0,`${name}: changes under the gate (${hit} steps show both halves)`)}
  ok(!errs.length,`${name}: no errors ${errs}`);await c.close()}));
console.log(fails.length?`\n${fails.length} FAILED`:'\nALL PASSED');await b.close();s.close();process.exit(fails.length?1:0)})();
