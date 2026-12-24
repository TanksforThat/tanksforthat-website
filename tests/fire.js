const {chromium,devices}=require('playwright');const serve=require('./serve2.js');
(async()=>{const port=9200+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();
const run=async(name,opt,u,clip)=>{const c=await b.newContext(opt),p=await c.newPage();p.on('pageerror',e=>console.log(name,'ERR',e.message.slice(0,200)));
await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1200);
await p.evaluate(u=>{const e=document.querySelector('[data-pin]').parentElement.parentElement,r=e.getBoundingClientRect(),h=innerHeight-64;scrollTo({top:r.top+scrollY-64+(r.height-h)*u/11.5,behavior:'instant'})},u);await p.waitForTimeout(900);
const y0=await p.evaluate(()=>scrollY);const hb=await p.locator('[data-handle]').boundingBox();
await p.screenshot({path:`fire_${name}_0.png`,clip});
if(opt.hasTouch){await p.touchscreen.tap(hb.x+hb.width/2,hb.y+hb.height/2)}else{await p.mouse.click(hb.x+hb.width/2,hb.y+hb.height/2)}
await p.waitForTimeout(50);await p.screenshot({path:`fire_${name}_1.png`,clip});await p.waitForTimeout(250);await p.screenshot({path:`fire_${name}_2.png`,clip});await p.waitForTimeout(700);await p.screenshot({path:`fire_${name}_3.png`,clip});
console.log(name,'scroll moved by tap',await p.evaluate(y=>scrollY-y,y0),'barrel',await p.evaluate(()=>document.querySelector('[data-barrel]').style.transform));await c.close()};
await Promise.all([run('desk',{viewport:{width:1280,height:800},deviceScaleFactor:2},2.45,{x:440,y:64,width:400,height:736}),run('phone',{...devices['iPhone 13'],defaultBrowserType:undefined},1.72,{x:0,y:64,width:200,height:600})]);
await b.close();s.close()})()
