// Do the words of every stop fit inside their tile? Measures each stop at rest on several screen sizes. env: SIZES, ROOT, LANG2, SHOT=1
const {chromium}=require('playwright');const serve=require('./serve2.js');
const OUT='/home/user/tanksforthat-website/work/fit';require('fs').mkdirSync(OUT,{recursive:true});
(async()=>{const port=9500+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();let bad=0;
const sizes=process.env.SIZES?JSON.parse(process.env.SIZES):[["user",390,535,2,true],["se",375,548,2,true],["tiny",320,480,2,true],["mid",390,664,2,true],["tall",430,820,2,true],["land",740,360,2,true],["tab",820,1000,1,true],["shortdesk",1280,600,1,false],["desk",1280,800,1,false],["wide",1680,950,1,false]];
for(const lang of(process.env.LANG2?[process.env.LANG2]:['en','zh']))for(const[name,w,h,dpr,touch]of sizes){const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:dpr,hasTouch:touch,isMobile:touch}),p=await c.newPage();
  p.on('pageerror',e=>{bad++;console.log(name,'ERR',e.message.slice(0,200))});
  await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1000);
  if(lang==='zh'){await p.evaluate(()=>{const x=[...document.querySelectorAll('button')].find(q=>q.textContent.trim()==='中文');x&&x.click()});await p.waitForTimeout(400)}
  const g=await p.evaluate(()=>{const e=document.querySelector('[data-pin]').parentElement.parentElement,r=e.getBoundingClientRect();return{top:r.top+scrollY-64,len:r.height,h:innerHeight-64}});
  const N=await p.evaluate(()=>+document.querySelector("#services").dataset.stops),J=(g.len-g.h)/(N-.5),rows=[];
  for(let U=0;U<N;U++){await p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),g.top+U*J+2);await p.waitForTimeout(650);
    const m=await p.evaluate(U=>{const out=[];for(const side of['l','r']){const slot=document.querySelectorAll(`[data-slot=${side}]`)[U],w=slot&&slot.querySelector('.tf-words');if(!w)continue;const S=slot.getBoundingClientRect(),kids=[...w.firstChild.children].filter(k=>getComputedStyle(k).display!=='none'&&k.getBoundingClientRect().height>0),top=Math.min(...kids.map(k=>k.getBoundingClientRect().top)),bot=Math.max(...kids.map(k=>k.getBoundingClientRect().bottom)),pp=w.querySelector('.tf-words-p'),lh=parseFloat(getComputedStyle(pp).lineHeight),btn=w.querySelector('.tf-btn').getBoundingClientRect();
      out.push({slot:Math.round(S.height),over:Math.round(Math.max(S.top-top,bot-S.bottom)),lines:getComputedStyle(pp).display==='none'?0:Math.round(pp.getBoundingClientRect().height/lh),btnCut:Math.round(btn.bottom-Math.min(S.bottom,innerHeight)),gap:Math.round(Math.min(top-S.top,S.bottom-bot))})}return out[0]},U);
    rows.push(m);if(m&&(m.over>0||m.btnCut>0)){bad++;if(process.env.SHOT)await p.screenshot({path:`${OUT}/${lang}_${name}_${U}.png`})}}
  console.log(lang,name.padEnd(9),`${w}x${h}`,'slot',rows[0]?.slot,'over',rows.map(r=>r?r.over:'-').join(','),'lines',rows.map(r=>r?r.lines:'-').join(''),'gap',Math.min(...rows.filter(Boolean).map(r=>r.gap)));
  if(process.env.SHOT==='all')await p.screenshot({path:`${OUT}/${lang}_${name}_last.png`});
  await c.close()}
await b.close();s.close();console.log(bad?`FAILED ${bad}`:'ALL FIT')})()
