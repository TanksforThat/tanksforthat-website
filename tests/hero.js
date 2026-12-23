const {chromium}=require('playwright'),serve=require('./serve2.js');(async()=>{const s=await serve(9793),b=await chromium.launch(),U='http://localhost:9793/';let bad=0;const ok=(c,m)=>{c||bad++;console.log(c?'ok  ':'FAIL',m)};
const V=[['phone',390,664,1],['small',320,568,1],['tab',820,1180,1],['side',844,390,1],['desk',1440,900,0]];
await Promise.all(V.map(async([n,w,h,m])=>{const p=await(await b.newContext({viewport:{width:w,height:h},isMobile:!!m,hasTouch:!!m})).newPage(),W=t=>p.waitForTimeout(t),er=[];p.on('pageerror',e=>er.push(e.message));
await p.goto(U);await p.waitForSelector('#kettenkrad',{state:'attached'});await W(700);
const g=()=>p.evaluate(()=>{const d=document.querySelector('#kettenkrad'),r=d.getBoundingClientRect();return[r.top+scrollY-64,r.height-(innerHeight-64)]});
let[t,l]=await g();await p.evaluate(y=>scrollTo(0,y),t);await W(900);[t,l]=await g();
for(let i=0;i<4;i++){await p.evaluate(y=>scrollTo(0,y),t+l*(.94*(i+.5)/4));await W(1500);
 const q=await p.evaluate(()=>{const R=x=>x.getBoundingClientRect(),d=document.querySelector('#kettenkrad'),on=[...d.querySelectorAll('[data-beat][data-on]')],go=R(d.querySelector('.tf-turn-go')),dock=document.querySelector('.tf-dock'),dk=dock&&document.documentElement.hasAttribute('data-dock')&&getComputedStyle(dock).display!=='none'?R(dock).top:innerHeight,cv=R(d.querySelector('.tf-turn-film')),li=on[0],pt=d.querySelector('.tf-turn-top');
  return{n:on.map(x=>x.dataset.beat).join(),turn:+d.dataset.turn,nums:[...li.querySelectorAll('b')].map(x=>x.textContent).join(' '),go:[go.top,go.bottom],dk,cv:[cv.left,cv.top,cv.right,cv.bottom].map(Math.round),liTop:R(li.firstChild).top,headL:R(d.querySelector('.tf-turn-head')).left,headB:R(pt).bottom,over:document.documentElement.scrollWidth-innerWidth,wide:[...li.querySelectorAll('*')].filter(x=>R(x).right>innerWidth+1).length}});
 ok(q.n===String(i)&&Math.abs(q.turn-(i+.5)/4)<.02,`${n} beat ${i}: shown ${q.n} turn ${q.turn} nums ${q.nums}`);
 ok(q.go[1]<=q.dk+1&&q.go[1]<=h,`${n} button clear ${q.go.map(Math.round)} dock ${Math.round(q.dk)}`);
 ok(((n==='side'||n==='desk'&&q.cv[2]<=q.headL)||q.liTop>=q.cv[3]-16&&q.cv[1]>=q.headB-16)&&q.cv[2]-q.cv[0]>=(n==='side'?400:n==='desk'?600:Math.min(w,820)*.85),`${n} picture ${q.cv} head ${Math.round(q.headB)} text ${Math.round(q.liTop)}`);ok(!q.over&&!q.wide,n+' no overflow');
 if(i===0||i===3)await p.screenshot({path:`rev/h_${n}_${i}.png`})}
await p.evaluate(()=>document.querySelector('#london').scrollIntoView());await W(900);await p.screenshot({path:`rev/h_${n}_lon.png`});
for(const k of ['london','kettenkrad']){await p.goto(U+'#/enquire?service='+k);await W(600);const x=await p.evaluate(()=>({l:[...document.querySelectorAll('.enq-l,.enq-f label')].map(x=>x.innerText.replace(/\n/g,' ')),t:document.querySelector('.enq h1')?.textContent}));if(n==='phone')console.log(k,JSON.stringify(x));ok(x.t&&x.l.length>5,n+' form '+k)}
ok(!er.length,n+' errors '+er)}));
{const p=await(await b.newContext({viewport:{width:390,height:664},reducedMotion:'reduce'})).newPage();await p.goto(U);await p.waitForTimeout(900);const c=await p.evaluate(()=>[...document.querySelectorAll('#kettenkrad [data-beat]')].filter(x=>getComputedStyle(x).visibility==='visible').length);ok(c===4,'reduced motion lists all four')}
console.log(bad?bad+' FAILED':'ALL PASSED');process.exit(0)})()
