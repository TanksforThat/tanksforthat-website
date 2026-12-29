const {chromium}=require('playwright'),serve=require('./serve2.js');(async()=>{const s=await serve(9793),b=await chromium.launch(),U='http://localhost:9793/';let bad=0;const ok=(c,m)=>{c||bad++;console.log(c?'ok  ':'FAIL',m)};
const V=[['phone',390,664,1],['small',320,568,1],['tab',820,1180,1],['side',844,390,1],['desk',1440,900,0]];
await Promise.all(V.map(async([n,w,h,m])=>{const p=await(await b.newContext({viewport:{width:w,height:h},isMobile:!!m,hasTouch:!!m})).newPage(),W=t=>p.waitForTimeout(t),er=[];p.on('pageerror',e=>er.push(e.message));
await p.goto(U);await W(900);ok(!await p.evaluate(()=>!!document.querySelector('#kettenkrad')),n+': no turning Kettenkrad section on the home page');

for(const k of ['london','kettenkrad']){await p.goto(U+'#/enquire?service='+k);await W(600);const x=await p.evaluate(()=>({l:[...document.querySelectorAll('.enq-l,.enq-f label')].map(x=>x.innerText.replace(/\n/g,' ')),t:document.querySelector('.enq h1')?.textContent}));if(n==='phone')console.log(k,JSON.stringify(x));ok(x.t&&x.l.length>5,n+' form '+k)}
ok(!er.length,n+' errors '+er)}));
console.log(bad?bad+' FAILED':'ALL PASSED');process.exit(0)})()
