const {chromium,devices}=require('playwright');const serve=require('./serve.js');
(async()=>{const s=await serve(8791),b=await chromium.launch();let bad=0;
const job=async(name,opt,lang)=>{const c=await b.newContext(opt);if(lang)await c.addInitScript(()=>{try{localStorage.setItem('tft.lang','zh')}catch(e){}});const p=await c.newPage();const miss=new Set;p.on('pageerror',e=>{bad++;console.log(name,'ERR',e.message.slice(0,160))});p.on('response',r=>{if(r.status()>=400)miss.add(r.url().split('/').slice(3).join('/').replace(/\d\d+\.webp/,'NN.webp'))});
await p.goto('http://localhost:8791/');await p.waitForTimeout(1200);
const w=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
for(const y of[0,.25,.5,.75,.95]){await p.evaluate(y=>scrollTo({top:y*(document.documentElement.scrollHeight-innerHeight),behavior:'instant'}),y);await p.waitForTimeout(250)}
const links=await p.evaluate(()=>[...new Set([...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')))].filter(h=>/^[#\/]/.test(h)));
const t=await p.evaluate(()=>document.body.innerText);console.log(name,'overflow px',w,'missing',[...miss],'links',links.length,'Tanks-Alot',(t.match(/Tanks-Alot/g)||[]).length,'biggest',/biggest|最大/.test(t));
if(name=='desktop'){for(const h of links.slice(0,14)){const a=p.locator(`a[href="${h}"]:visible`).first();if(!await a.count())continue;await a.click({timeout:2500}).catch(()=>{});await p.waitForTimeout(250);const q=await p.evaluate(()=>[document.title,document.body.innerText.length,/biggest|largest/.test(document.body.innerText)]);console.log('  ',h,JSON.stringify(q));if(q[1]<300)bad++}}
await c.close()};
await Promise.all([job('desktop',{viewport:{width:1280,height:800}}),job('phone',{...devices['iPhone 13'],defaultBrowserType:undefined}),job('phone-zh',{...devices['iPhone 13'],defaultBrowserType:undefined},1),job('reduced',{viewport:{width:1280,height:800},reducedMotion:'reduce'})]);
console.log('bad',bad);await b.close();s.close()})()
