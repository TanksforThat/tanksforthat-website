// Fleet feature film (Chieftain drone orbit) + gallery additions. env OUT=dir
const {chromium,devices}=require('playwright');const serve=require('./serve2.js');const fs=require('fs');
const OUT=process.env.OUT||'/home/user/tanksforthat-website/work/orb1';fs.mkdirSync(OUT,{recursive:true});
const fails=[];const ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);c||fails.push(m)};
(async()=>{const port=9600+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();
const cases=[['desk',{viewport:{width:1280,height:800}}],['desk2x',{viewport:{width:1440,height:900},deviceScaleFactor:2}],['tablet',{viewport:{width:820,height:1180},deviceScaleFactor:2,hasTouch:true}],['phone',{...devices['iPhone 13'],defaultBrowserType:undefined}],['reduced',{viewport:{width:1280,height:800},reducedMotion:'reduce'}]];
for(const[name,opt]of cases){const c=await b.newContext(opt),p=await c.newPage();const errs=[],bad=[],got=new Set();p.on('pageerror',e=>errs.push(e.message));
 const yard=new Set();p.on('response',r=>{const u=r.url();if(r.status()>=400)bad.push(u);if(/\/orbit\//.test(u))got.add(u.replace(/.*\/orbit\//,''));if(/\/yard\//.test(u))yard.add(u.replace(/.*\/yard\//,''))});
 await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1200);
 ok(got.size===0,`${name}: no orbit frames requested at page load (${got.size})`);
 const sig=async()=>p.evaluate(()=>{const cv=document.querySelector('.tf-veh-film canvas');if(!cv)return null;const x=cv.getContext('2d'),w=cv.width,h=cv.height,d=x.getImageData(0,0,w,h).data;let s=0,n=0,mn=255,mx=0;for(let i=0;i<d.length;i+=4*97){const v=d[i]+d[i+1]+d[i+2];s=(s*31+v)>>>0;n++;mn=Math.min(mn,d[i+1]);mx=Math.max(mx,d[i+1])}
   const r=cv.getBoundingClientRect(),box=cv.parentElement.getBoundingClientRect();return{w,h,sig:s,range:mx-mn,css:[Math.round(r.width),Math.round(r.height)],box:[Math.round(box.width),Math.round(box.height)],top:Math.round(r.top)}});
 const setE=async e=>{await p.evaluate(e=>{const d=document.querySelector('.tf-pin'),r=d.getBoundingClientRect(),pt=parseFloat(getComputedStyle(d).getPropertyValue('--pt')),len=r.height-d.firstElementChild.offsetHeight;scrollTo({top:r.top+scrollY-pt+len*e,behavior:'instant'})},e);await p.waitForTimeout(900)};
 await p.evaluate(()=>document.querySelector('#about').scrollIntoView({behavior:'instant'}));await p.waitForTimeout(1600);{const set=[...yard][0]?[...yard][0].split('/')[0]:'';const want=(name==='phone'||name==='tablet')?'m':'d';const sharp=[...yard].filter(x=>x.startsWith(want+'/')).length,other=[...yard].filter(x=>/^[dm]\//.test(x)&&!x.startsWith(want+'/')).length;ok(sharp>=1&&other===0&&yard.has('lo.webp'),`${name}: yard film loads only its own sheets (${sharp} of set ${want}, ${other} of the other, proxy ${yard.has('lo.webp')})`)}
 await p.evaluate(()=>document.querySelector('#fleet').scrollIntoView({behavior:'instant'}));await p.waitForTimeout(1800);
 const sigs=[];for(const e of [.2,.35,.5,.65,.8]){await setE(e);const q=await sig();sigs.push(q);if(e===.5){await p.screenshot({path:`${OUT}/${name}_fleet.png`})}}
 const q=sigs[2];ok(!!q&&q.range>60,`${name}: film canvas is drawn (${q&&q.w}x${q&&q.h}, range ${q&&q.range})`);
 ok(q&&Math.abs(q.w/q.h-1.5)<.02,`${name}: canvas keeps 3:2 (${q&&(q.w/q.h).toFixed(3)})`);
 ok(q&&Math.abs(q.css[0]-q.box[0])<2&&Math.abs(q.css[1]-q.box[1])<2,`${name}: canvas fills its box (${q&&q.css} in ${q&&q.box})`);
 const distinct=new Set(sigs.map(x=>x.sig)).size;
 if(name==='reduced')ok(distinct===1,`${name}: one still frame with reduced motion (${distinct})`);else ok(distinct>=4,`${name}: frame follows the scroll (${distinct} of 5 differ)`);
 ok(got.size===17&&got.has('lo.webp'),`${name}: only the 16 close-up sheets and the stand-in loaded (${got.size})`);
 const cap=await p.evaluate(()=>{const n=document.querySelector('.tf-veh-cap');if(!n)return null;const r=n.getBoundingClientRect(),cs=getComputedStyle(n),sp=[...n.children].map(x=>{const q=x.getBoundingClientRect();return[Math.round(q.left),Math.round(q.right)]});return{disp:cs.display,w:Math.round(r.width),h:Math.round(r.height),font:cs.fontSize,sp,txt:n.innerText.replace(/\s+/g,' | '),sw:n.scrollWidth,cw:n.clientWidth}});
 ok(!cap,`${name}: no caption over the film (${JSON.stringify(cap)})`);
 const lay=await p.evaluate(()=>{const a=document.querySelector('.tf-veh'),r=a.getBoundingClientRect(),m=a.querySelector('.tf-veh-img').getBoundingClientRect(),bd=a.querySelector('.tf-veh-body').getBoundingClientRect();return{card:[Math.round(r.width),Math.round(r.height)],media:[Math.round(m.width),Math.round(m.height)],body:[Math.round(bd.width),Math.round(bd.height)],over:document.documentElement.scrollWidth-innerWidth,h3:a.querySelector('.tf-h3').innerText}});
 console.log('     ',name,JSON.stringify(lay));ok(lay.over<=0,`${name}: no sideways overflow`);
 // gallery
 await p.evaluate(()=>document.querySelector('#gallery').scrollIntoView({behavior:'instant'}));await p.waitForTimeout(1500);
 if(await p.locator('.tf-shots-more').isVisible()){const k=await p.evaluate(()=>[...document.querySelectorAll('.tf-shot')].filter(x=>x.offsetHeight).length);ok(k===(name!=='phone'?11:8),`${name}: the first photos before Show all (${k})`);await p.click('.tf-shots-more');await p.waitForTimeout(600)}
 const g=await p.evaluate(()=>{const t=[...document.querySelectorAll('.tf-shot')],r=t.map(x=>x.getBoundingClientRect()),grid=document.querySelector('.tf-shots').getBoundingClientRect();const rows={};r.forEach(q=>{const k=Math.round(q.top);rows[k]=(rows[k]||0)+q.width});
   // every row band must be covered edge to edge: sample points across the grid
   let holes=0;const cols=innerWidth<800?2:4,cw=grid.width/cols;const mh=Math.min(...r.map(q=>q.height)),ys=[...new Set(r.filter(q=>q.height<mh*1.5).map(q=>Math.round(q.top+q.height/2)))];for(const y of ys)for(let i=0;i<cols;i++){const x=grid.left+cw*(i+.5);if(!r.some(q=>x>q.left&&x<q.right&&y>q.top&&y<q.bottom))holes++}
   return{n:t.length,holes,head:document.querySelector('#gallery .tf-head').innerText.replace(/\s+/g,' '),caps:t.map(x=>x.innerText.trim()).filter(x=>/crushed|straight|gun|lined/i.test(x))}});
 ok(g.n===28&&g.holes===0,`${name}: gallery has 28 tiles and no holes (${g.n}, holes ${g.holes})`);console.log('     ',g.head,'|',g.caps.join(' | '));
 await p.evaluate(()=>window.scrollBy({top:innerHeight*.5,behavior:'instant'}));await p.waitForTimeout(900);await p.screenshot({path:`${OUT}/${name}_gal.png`});
 if(name==='desk'||name==='phone'){const i=await p.evaluate(()=>[...document.querySelectorAll('.tf-shot')].findIndex(x=>/crushed/i.test(x.innerText)));await p.locator('.tf-shot').nth(i).click();await p.waitForTimeout(900);await p.screenshot({path:`${OUT}/${name}_box.png`});
   const im=await p.evaluate(()=>{const n=[...document.querySelectorAll('[role=dialog] img')].find(x=>/car-pile/.test(x.currentSrc||x.src));return n?{src:(n.currentSrc||n.src).replace(/.*\//,''),nw:n.naturalWidth}:null});ok(im&&im.nw===1280,`${name}: lightbox shows the pile still (${JSON.stringify(im)})`);await p.keyboard.press('Escape')}
 ok(errs.length===0,`${name}: no page errors ${errs.slice(0,2).join(' / ')}`);ok(bad.length===0,`${name}: no failed requests ${bad.slice(0,3).join(' ')}`);
 await c.close()}
await b.close();s.close();console.log(fails.length?`\n${fails.length} FAILED`:'\nALL PASSED');process.exit(fails.length?1:0)})()
