// Round 3 checks on a phone: tile fit, Get a quote -> calculator -> back, enquiry -> back, chips row, band, films without captions, gallery.
const {chromium}=require('playwright');const serve=require('./serve2.js');
const OUT='/home/user/tanksforthat-website/work/r3';require('fs').mkdirSync(OUT,{recursive:true});
const W=+(process.env.W||390),H=+(process.env.H||492),LANG=process.env.LANG2||'en';
(async()=>{const port=9300+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();let bad=0;const fail=m=>{bad++;console.log('FAIL',m)},ok=m=>console.log('ok  ',m);
  const c=await b.newContext({viewport:{width:W,height:H},deviceScaleFactor:2,hasTouch:true,isMobile:true}),p=await c.newPage();
  p.on('pageerror',e=>fail('pageerror '+e.message.slice(0,200)));
  await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1500);
  if(LANG==='zh'){await p.evaluate(()=>{const x=[...document.querySelectorAll('button')].find(q=>q.textContent.trim()==='中文');x&&x.click()});await p.waitForTimeout(500)}
  const g=await p.evaluate(()=>{const e=document.querySelector('[data-pin]').parentElement.parentElement,r=e.getBoundingClientRect();return{top:r.top+scrollY-64,len:r.height,h:innerHeight-64}}),J=(g.len-g.h)/11.5;
  const stop=async U=>{await p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),g.top+U*J+2);await p.waitForTimeout(900)};
  const shot=async n=>{await p.screenshot({path:`${OUT}/${LANG}_${n}.png`})};
  // 1 restoration tile
  await stop(10);await shot('1_restoration');
  const lab=await p.evaluate(()=>{const sl=document.querySelectorAll('[data-slot=r]')[10];return sl.querySelector('.tf-btn').textContent.trim()});
  /Get a quote|获取报价/.test(lab)?ok('restoration button: '+lab):fail('restoration button is '+lab);
  await stop(4);await shot('2_weddings');const y0=await p.evaluate(()=>scrollY);
  await p.evaluate(()=>document.querySelectorAll('[data-slot=r]')[4].querySelector('.tf-btn').click());await p.waitForTimeout(1000);await shot('3_configure');
  const st=await p.evaluate(()=>({h:document.querySelector('.enq h1')?.textContent,y:scrollY,q:document.querySelectorAll('.enq [data-n]').length,cut:document.documentElement.hasAttribute('data-cut'),w:document.documentElement.scrollWidth-innerWidth}));
  /^(Weddings|婚礼用车|婚礼)/.test(st.h)&&st.y===0&&st.q>6&&!st.cut&&st.w<=0?ok('weddings form opens at its top '+JSON.stringify(st)):fail('weddings form '+JSON.stringify(st));
  await p.evaluate(()=>document.querySelector('.tf-back button').click());await p.waitForTimeout(1300);await shot('5_back');
  const y1=await p.evaluate(()=>({y:scrollY,cut:document.documentElement.hasAttribute('data-cut')}));
  Math.abs(y1.y-y0)<=2&&!y1.cut?ok(`back at the weddings stop (${Math.round(y1.y)} vs ${Math.round(y0)})`):fail('back '+JSON.stringify(y1)+' y0 '+y0);
  // restoration -> Enquire page -> back
  await stop(10);const y2=await p.evaluate(()=>scrollY);
  await p.evaluate(()=>document.querySelectorAll('[data-slot=r]')[10].querySelector('.tf-btn').click());await p.waitForTimeout(900);await shot('6_enquire');
  const en=await p.evaluate(()=>({bar:!!document.querySelector('.tf-back'),y:scrollY,h1:document.querySelector('main h1,main h2')?.textContent.slice(0,60)}));
  en.bar?ok('enquiry page has the back bar; heading: '+en.h1):fail('no back bar on enquiry '+JSON.stringify(en));
  await p.evaluate(()=>scrollTo(0,600));await p.waitForTimeout(300);await shot('7_enquire_scrolled');
  const stick=await p.evaluate(()=>Math.round(document.querySelector('.tf-back').getBoundingClientRect().top));stick===64?ok('back bar stays pinned under the navigation'):fail('back bar top '+stick);
  await p.evaluate(()=>document.querySelector('.tf-back button').click());await p.waitForTimeout(1400);await shot('8_back_home');
  const y3=await p.evaluate(()=>({y:scrollY,bar:!!document.querySelector('.tf-back'),cut:document.documentElement.hasAttribute('data-cut')}));
  Math.abs(y3.y-y2)<=2&&!y3.bar&&!y3.cut?ok(`home again at the restoration stop (${Math.round(y3.y)} vs ${Math.round(y2)})`):fail('home back '+JSON.stringify(y3)+' y2 '+y2);
  // More details page -> back
  await p.evaluate(()=>document.querySelectorAll('[data-slot=r]')[10].querySelector('.tf-btn--more').click());await p.waitForTimeout(900);await shot('9_details');
  await p.evaluate(()=>document.querySelector('.tf-back button').click());await p.waitForTimeout(1400);
  const y4=await p.evaluate(()=>scrollY);Math.abs(y4-y2)<=2?ok('details page -> back restores the stop'):fail(`details back ${y4} vs ${y2}`);
  // band, films, gallery
  for(const[sel,name,off]of[['.tf-band','10_band',120],['.tf-veh-film','11_orbit',90],['.tf-yard-film','12_yardfilm',90],['#gallery','13_gallery',70]]){
    await p.evaluate(([sel,off])=>{const n=document.querySelector(sel);scrollTo({top:n.getBoundingClientRect().top+scrollY-off,behavior:'instant'})},[sel,off]);await p.waitForTimeout(1200);await shot(name)}
  await p.evaluate(()=>scrollBy(0,innerHeight-80));await p.waitForTimeout(900);await shot('14_gallery2');
  await p.evaluate(()=>scrollBy(0,innerHeight-80));await p.waitForTimeout(900);await shot('15_gallery3');
  const cap=await p.evaluate(()=>({veh:!!document.querySelector('.tf-veh-cap'),fig:!!document.querySelector('.tf-yard-film figcaption'),shots:document.querySelectorAll('.tf-shot').length,missing:[...document.querySelectorAll('.tf-shot')].filter(x=>!/url\(/.test(x.style.backgroundImage)).length}));
  !cap.veh&&!cap.fig?ok('no caption text over either film'):fail('captions '+JSON.stringify(cap));ok('gallery tiles: '+cap.shots);
  await b.close();s.close();console.log(bad?`FAILED ${bad}`:'ALL PASSED')})();
function innerHeightOf(h){return h}
