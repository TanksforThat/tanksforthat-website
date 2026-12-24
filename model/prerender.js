/* Reads the finished site page by page for host.py: node prerender.js FOLDER ORIGIN > pages.json
   Follows every link from the home page, so a page that nothing links to is left out. wedding-photos is linked in Chinese only, so it is named here. Each page gives its title, description, picture, set price and plain text. */
const http=require('http'),fs=require('fs'),path=require('path'),{chromium}=require('playwright');const [,,ROOT,ORIGIN]=process.argv;
const T={'.js':'text/javascript','.css':'text/css','.html':'text/html','.json':'application/json','.svg':'image/svg+xml','.webp':'image/webp','.jpeg':'image/jpeg'};
/* keeps headings, paragraphs, lists, tables, links and quotes; drops forms, buttons, drawings and decoration */
const plain=()=>{const KEEP=new Set(['h1','h2','h3','h4','p','ul','ol','li','dl','dt','dd','table','tbody','tr','th','td','strong','small','blockquote','figure','figcaption','section','article','header']),DROP=new Set(['form','canvas','script','style','svg','video','source','input','select','textarea','noscript']);
  const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'),q=s=>esc(s).replace(/"/g,'&quot;');
  const walk=n=>{if(n.nodeType===3)return esc(n.data.replace(/\s+/g,' '));if(n.nodeType!==1)return'';const t=n.localName;if(DROP.has(t)||n.getAttribute('aria-hidden')==='true')return'';
    if(t==='button'){if(!n.closest('.tf-qa'))return'';const x=n.textContent.trim();return x?`<h3>${esc(x)}</h3>`:''}
    if(t==='img'){const a=n.getAttribute('alt'),s=n.getAttribute('src');return a&&s?`<img src="${q(s.replace(/^\.\//,'/'))}" alt="${q(a)}" loading="lazy" width="480">`:''}
    let k='';for(const c of n.childNodes){const x=walk(c);k+=(k&&x&&(c.nodeType===1||c.previousSibling?.nodeType===1&&/^[\p{L}\d£]/u.test(x))?' ':'')+x}k=k.replace(/ {2,}/g,' ').trim();if(!k)return'';
    if(t==='a'){const h=n.getAttribute('href')||'';if(!h||h==='#form')return'';return`<a href="${q(h.startsWith('#')?location.pathname+h:h)}">${k}</a>`}
    return KEEP.has(t)?`<${t}>${k}</${t}>`:t==='div'?`<div>${k}</div>`:k};
  const m=document.querySelector('main'),g=s=>document.head.querySelector(s)?.content||'';
  return{title:document.title,desc:g('meta[name="description"]'),img:g('meta[property="og:image"]'),type:g('meta[property="og:type"]'),price:document.querySelector('.svc-price')?.textContent||'',h1:m.querySelector('h1')?.textContent||'',html:walk(m)+walk(document.querySelector('footer')),
    links:[...document.querySelectorAll('a[href^="/"]')].map(a=>a.getAttribute('href').split(/[?#]/)[0]||'/')}};
(async()=>{const s=http.createServer((q,r)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)||fs.statSync(f).isDirectory())f=path.join(ROOT,'index.html');r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)});await new Promise(k=>s.listen(0,k));const U='http://localhost:'+s.address().port;
  const b=await chromium.launch(),c=await b.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce',locale:'en-GB'}),seen=new Set(['/','/services/wedding-photos']),todo=[...seen],out={};
  await c.route('**/*',r=>/\.(webp|jpeg|mp4|woff2)$/.test(r.request().url())?r.abort():r.continue());
  const work=async()=>{const p=await c.newPage();for(let u;;){u=todo.shift();if(!u){if(busy)await new Promise(k=>setTimeout(k,60));else break;continue}busy++;
    await p.goto(U+u);await p.waitForSelector('main h1');await p.waitForTimeout(250);const d=await p.evaluate(plain);d.img=d.img.replace(U,ORIGIN);
    for(let l of d.links){l=l.startsWith('/enquire')?'/enquire':l;seen.has(l)||(seen.add(l),todo.push(l))}delete d.links;out[u]=d;busy--}};let busy=0;
  await Promise.all([work(),work(),work()]);await b.close();s.close();
  process.stdout.write(JSON.stringify(Object.fromEntries(Object.keys(out).sort().map(k=>[k,out[k]]))))})().catch(e=>{console.error(e);process.exit(1)});
