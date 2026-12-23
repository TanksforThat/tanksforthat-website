// Reproduce "two tanks": scroll into the parked scene, then pull back, at the user's in-frame iPhone viewport.
const {chromium}=require('playwright');const serve=require('./serve2.js');
const OUT=process.env.OUT||'/home/user/tanksforthat-website/work/dbl';require('fs').mkdirSync(OUT,{recursive:true});
(async()=>{const port=9500+Math.floor(Math.random()*90),s=await serve(port),b=await chromium.launch();
const sizes=process.env.SIZES?JSON.parse(process.env.SIZES):[["phone",390,535,3,true],["desk",1280,800,1,false],["tablet",820,1000,2,true]];
let bad=0;
for(const[name,w,h,dpr,touch]of sizes){const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:dpr,hasTouch:touch,isMobile:touch}),p=await c.newPage();
  p.on('pageerror',e=>{console.log(name,'ERR',e.message.slice(0,200));bad++});
  await p.goto(`http://localhost:${port}/`);await p.waitForTimeout(1200);
  const g=await p.evaluate(()=>{const f=document.querySelector('#parked').getBoundingClientRect();return{ftop:f.top+scrollY-64,flen:f.height-(innerHeight-64),h:innerHeight-64}});
  const to=async(y,ms=700)=>{await p.evaluate(async y=>{const y0=scrollY;for(let k=1;k<=24;k++){scrollTo({top:y0+(y-y0)*k/24,behavior:'instant'});await new Promise(requestAnimationFrame)}},y);await p.waitForTimeout(ms)};
  // what is painted where: every visible tank image in the pinned sprite, and the finale canvas
  const probe=()=>p.evaluate(()=>{const vis=e=>{const r=e.getBoundingClientRect(),cs=getComputedStyle(e);return cs.visibility==='visible'&&cs.display!=='none'&&+cs.opacity>.02&&r.bottom>64&&r.top<innerHeight&&r.width>2&&r.height>2};
    const sprites=[...document.querySelectorAll('[data-move] img')].filter(vis).map(e=>e.getAttribute('src').split('/').pop()+'@'+Math.round(e.getBoundingClientRect().top));
    const cv=document.querySelector('#parked canvas'),st=document.querySelector('#parked [data-stage]').getBoundingClientRect();
    return{y:Math.round(scrollY),sprites,canvas:+getComputedStyle(cv).opacity>.02&&st.bottom>64&&st.top<innerHeight,stageTop:Math.round(st.top)}});
  await to(g.ftop-g.h*2.2,1500);await to(g.ftop-g.h*.5,600);
  const marks=[['in',-g.h*.5],['handoff-2',-2],['handoff',0],['past40',40],['past157',157],['mid',g.flen*.45],['end',g.flen*.97],['back157',157],['back40',40],['back0',0],['back-2',-2],['back-half',-g.h*.5]];
  for(const[tag,d]of marks){await to(g.ftop+d,900);const r=await probe();const two=r.canvas&&r.sprites.length>0&&d>4;if(two)bad++;
    console.log(name,tag.padEnd(10),JSON.stringify(r),two?'<< TWO TANKS':'');await p.screenshot({path:`${OUT}/${name}_${tag}.png`})}
  await c.close()}
console.log(bad?`FAILED ${bad}`:'ALL PASSED');await b.close();s.close();process.exit(bad?1:0)})()
