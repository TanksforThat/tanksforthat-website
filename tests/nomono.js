const {chromium}=require('playwright');const serve=require('./serve2.js');(async()=>{const P=9899;await serve(P);const b=await chromium.launch();let bad=0;
for(const [w,h] of [[1440,900],[390,844]])for(const u of ['','#/services/corporate','#/enquire?service=driving','#/services','#/guides','#/vouchers','#/privacy','?lang=zh']){const p=await(await b.newContext({viewport:{width:w,height:h}})).newPage();const req=[];p.on('request',r=>/plex|mono/i.test(r.url())&&req.push(r.url()));await p.goto('http://localhost:'+P+'/'+u);await p.waitForTimeout(1800);
for(let y=0;y<6;y++){await p.evaluate(()=>scrollBy(0,innerHeight*3));await p.waitForTimeout(250)}
const r=await p.evaluate(()=>{const s=new Set;for(const e of document.querySelectorAll('*')){const f=getComputedStyle(e).fontFamily;if(/mono|Menlo|Consolas|Courier|Plex/i.test(f))s.add(e.tagName+'.'+e.className+' '+f.slice(0,40))}return[...s].slice(0,5)});
if(r.length||req.length){bad++;console.log('BAD',w,u,r,req)}await p.close()}
console.log(bad?bad+' FAILED':'no monospace anywhere');await b.close();process.exit(0)})()
