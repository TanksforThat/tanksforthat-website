// whole-page flick test: the page must never become wider than the screen, the view must never leave the page, the header must stay put
const {chromium,devices}=require('playwright');const serve=require('./serve2.js');
(async()=>{const port=9900+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();
const run=async(name,opt,fire)=>{const c=await b.newContext(opt),p=await c.newPage();p.on('pageerror',e=>console.log(name,'ERR',e.message.slice(0,200)));
await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1200);const cdp=await c.newCDPSession(p);
await p.evaluate(()=>{window.__w={over:0,vv:0,inner:innerWidth,innerMax:innerWidth,nav:0,n:0,where:null};const f=()=>{const d=document.documentElement,o=d.scrollWidth-d.clientWidth,v=Math.abs(visualViewport.offsetTop)+Math.abs(visualViewport.offsetLeft),nv=Math.abs(document.querySelector('nav').getBoundingClientRect().top);__w.n++;if(o>__w.over){__w.over=o;__w.where=Math.round(scrollY)}__w.vv=Math.max(__w.vv,v);__w.innerMax=Math.max(__w.innerMax,innerWidth);__w.nav=Math.max(__w.nav,nv);requestAnimationFrame(f)};requestAnimationFrame(f)});
const H=opt.viewport.height,W=opt.viewport.width;const T=(t,y)=>cdp.send('Input.dispatchTouchEvent',{type:t,touchPoints:y==null?[]:[{x:W*.6,y}]});
const flick=async dir=>{const y0=dir>0?H*.85:H*.2;await T('touchStart',y0);for(let k=1;k<=12;k++){await T('touchMove',y0-dir*(k*k*2.6+k*14));await p.waitForTimeout(10)}await T('touchEnd')};
let last=-1,stuck=0,taps=0;for(let k=0;k<140;k++){await flick(1);await p.waitForTimeout(230);
  if(fire&&k%6===3){const hb=await p.locator('[data-handle]').boundingBox().catch(()=>null);const vis=await p.evaluate(()=>getComputedStyle(document.querySelector('[data-handle]')).visibility);if(hb&&vis==='visible'&&hb.y>70&&hb.y+hb.height<H){await p.touchscreen.tap(hb.x+hb.width/2,hb.y+hb.height/2);taps++;await p.waitForTimeout(160)}}
  const y=await p.evaluate(()=>Math.round(scrollY));if(y===last){if(++stuck>3)break}else stuck=0;last=y}
for(let k=0;k<12;k++){await flick(-1);await p.waitForTimeout(200)}
const r=await p.evaluate(()=>__w);console.log(name,'reached',last,'of',await p.evaluate(()=>document.documentElement.scrollHeight-innerHeight),'taps',taps,'| widest overflow px',r.over,'at',r.where,'| view offset',r.vv,'| innerWidth',r.inner,'→',r.innerMax,'| header moved',r.nav,'| frames',r.n);await c.close()};
const ph=devices['iPhone 13'],se=devices['iPhone SE'],ipad=devices['iPad Mini'];
await Promise.all([run('iphone13',{...ph,defaultBrowserType:undefined},true),run('iphoneSE',{...se,defaultBrowserType:undefined},true),run('ipad',{...ipad,defaultBrowserType:undefined},true),run('landscape',{...ph,viewport:{width:664,height:390},defaultBrowserType:undefined},false)]);
await b.close();s.close()})()
