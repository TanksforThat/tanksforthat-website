const {chromium}=require('playwright');const serve=require('./serve.js');
(async()=>{const s=await serve(8893),b=await chromium.launch();for(const click of[0,1]){const p=await(await b.newContext({viewport:{width:390,height:844}})).newPage();await p.goto('http://localhost:8893/#/enquire?service=driving');await p.waitForTimeout(1200);
if(click){await p.locator('.enq-chips button').first().click();await p.waitForTimeout(200)}
await p.evaluate(()=>[...document.querySelectorAll('footer a')].find(a=>/Vouchers/.test(a.textContent)).click());for(let i=0;i<6;i++){await p.waitForTimeout(200);console.log(click,await p.title(),await p.evaluate(()=>scrollY))}}
await b.close();s.close()})()
