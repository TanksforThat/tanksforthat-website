const {chromium,devices}=require('playwright');const serve=require('./serve2.js');
(async()=>{const port=9950+Math.floor(Math.random()*40),s=await serve(port),b=await chromium.launch();
const run=async(name,opt)=>{const c=await b.newContext(opt),p=await c.newPage();p.on('pageerror',e=>console.log(name,'ERR',e.message.slice(0,200)));
await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1200);
const g=await p.evaluate(()=>{const f=document.querySelector('#parked').getBoundingClientRect();return{ftop:f.top+scrollY-64,flen:f.height-(innerHeight-64)}});
await p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),g.ftop-300);await p.waitForTimeout(1200);
await p.evaluate(async([a,b])=>{for(let k=0;k<=30;k++){scrollTo({top:a+(b-a)*k/30,behavior:'instant'});await new Promise(r=>setTimeout(r,40))}},[g.ftop,g.ftop+g.flen]);await p.waitForTimeout(900);
await p.screenshot({path:`getin_${name}_0.png`});
const a=p.locator('.tk-getin');console.log(name,'button',JSON.stringify(await a.boundingBox()),await a.innerText());
await a.click();await p.waitForTimeout(1500);await p.screenshot({path:`getin_${name}_1.png`});
console.log(name,'after click: calculator top',await p.evaluate(()=>Math.round(document.getElementById('estimate').getBoundingClientRect().top)),'order',await p.evaluate(()=>[...document.querySelectorAll('main section')].map(s=>s.id||'-').join(' > ')));
await c.close()};
await Promise.all([run('desk',{viewport:{width:1280,height:800}}),run('phone',{...devices['iPhone 13'],defaultBrowserType:undefined})]);await b.close();s.close()})()
