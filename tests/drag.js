const {chromium,devices}=require('playwright');const serve=require('./serve.js');
(async()=>{const port=9100+Math.floor(Math.random()*300);const s=await serve(port);const b=await chromium.launch();
const c=await b.newContext({...devices['iPhone 13'],defaultBrowserType:undefined});const p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,300)));
await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1200);
await p.evaluate(()=>{const e=document.querySelector('[data-pin]').parentElement.parentElement;window.scrollTo({top:e.getBoundingClientRect().top+scrollY+100,behavior:'instant'})});await p.waitForTimeout(900);
const cdp=await c.newCDPSession(p);const st=()=>p.evaluate(()=>({y:scrollY,t:document.querySelector('[data-handle]').getBoundingClientRect().top|0,now:document.querySelector('[data-handle]').getAttribute('aria-valuetext'),held:document.querySelector('[data-handle]').dataset.held}));
console.log('before',await st());const t=(await st()).t+70;const T=(type,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type=='touchEnd'?[]:[{x:36,y}]});
await T('touchStart',t);for(let i=1;i<=25;i++){await T('touchMove',t+i*8);await p.waitForTimeout(16)}await p.waitForTimeout(250);console.log('dragged +200',await st());await p.screenshot({path:'drag.png'});
for(let i=24;i>=10;i--){await T('touchMove',t+i*8);await p.waitForTimeout(16)}await p.waitForTimeout(250);console.log('back to +80',await st());
await T('touchEnd',0);await p.waitForTimeout(1200);console.log('released',await st());
// ordinary swipe on the text still scrolls
const y0=(await st()).y;await T('touchStart',500);await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
await p.focus('[data-handle]');await p.keyboard.press('ArrowDown');await p.waitForTimeout(1200);console.log('key',await st());
await b.close();s.close()})()
