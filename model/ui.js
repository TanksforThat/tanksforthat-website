/* ===== Tanks For That interface layer: navigation, hero film, sections, footer. Readable source; build.py splices it into assets/app.js =====
   Uses bundle symbols: b (React), u (jsx runtime), Tt, aa, br, h0, $o, Fe, $r, lx, wo, Uh, Dh, Mh, Sc, Hc, Ec, zh, u4, o4, l4, mi, a4, r4, EstCalc
   and the stage helpers tkSequence, tkClamp, tkEase, tkStill, tkPad. */
const HERO_N=280,HERO_PER=10,TF_STACK=window.matchMedia("(max-width:767px),(orientation:portrait)");
const TF_ICO={arrow:"M4 10h11M10.5 5.5 15 10l-4.5 4.5",back:"M16 10H5M9.5 5.5 5 10l4.5 4.5",down:"M10 4v11M5.5 10.5 10 15l4.5-4.5",plus:"M10 4.5v11M4.5 10h11",tick:"M4.5 10.5 8.5 14.5 15.5 6"};
const TF_WHATSAPP=!1;   /* true once the number (Hc in the bundle) is registered on WhatsApp: every WhatsApp button comes back */
const TF_WECHAT=!1;   /* true once images/wechat-qr.png or a WeChat ID exists: the four WeChat buttons then come back */
const tfNb=t=>typeof t==="string"&&t.includes("Tanks-Alot")?t.split("Tanks-Alot").flatMap((x,i)=>i?[u.jsx("span",{style:{whiteSpace:"nowrap"},children:"Tanks-Alot"},i),x]:[x]):t;
function TfIco({d,s=18}){return u.jsx("svg",{viewBox:"0 0 20 20",width:s,height:s,fill:"none",stroke:"currentColor",strokeWidth:"1.8",strokeLinecap:"round",strokeLinejoin:"round","aria-hidden":"true",children:u.jsx("path",{d:TF_ICO[d]})})}

/* ---------- the way back ----------
   tkHomeY: where the home page was left for another page. */
let tkHomeY=null;
const tkHome=p=>p.split(/[?#]/)[0]==="/";
/* Pages live in the address as #/services/weddings, so Back, Forward, reload and shared links all work on any host.
   Each history entry has a number; tkPos remembers where its page was scrolled to. */
const tkPos={};let tkAt=0;
const TF_PATHS=!1;   /* host.py turns this on for the site's own domain: real addresses (/services/weddings) that search engines can list */
const tkHist=(how,to)=>{try{window.history[how]({tk:tkAt},"",TF_PATHS?to:to==="/"?window.location.pathname+window.location.search:"#"+to)}catch{}};
/* the canonical address follows the page */
function tfCanon(){if(!TF_PATHS)return;const c=document.querySelector('link[rel="canonical"]'),o=document.querySelector('meta[property="og:url"]');if(!c)return;const h=new URL(c.href).origin+H2();c.href=h;o&&o.setAttribute("content",h)}
function tkRoute(from,to){tkHome(from)&&!tkHome(to)&&(tkHomeY=window.scrollY);if(from===to)return;tkPos[tkAt]=window.scrollY;tkAt++;tkHist("pushState",to)}
/* called once by the router: where to start, and what to do when the browser goes back or forward */
function tkHistory(get,set){const L=window.location,hash=()=>/^#\//.test(L.hash)?L.hash.slice(1):"/",read=()=>TF_PATHS?(L.pathname.replace(/\.html$/,"").replace(/\/+$/,"").replace(/^\/index$/,"")||"/")+L.search:hash();
  if(TF_PATHS&&/^#\//.test(L.hash))try{window.history.replaceState(window.history.state,"",hash())}catch{}   /* links shared from the preview still open the right page */
  tkAt=window.history.state?.tk??0;const first=read();
  window.addEventListener("popstate",ev=>{const to=read(),from=get(),y0=window.scrollY,was=tkAt;if(to===from)return;tkPos[was]=y0;tkHome(from)&&!tkHome(to)&&(tkHomeY=y0);tkAt=ev.state?.tk??0;const y=tkPos[tkAt]??0;tfCut(y,()=>set(to))});
  const m=/^#([\w-]+)$/.exec(window.location.hash);m&&setTimeout(()=>{const t=document.getElementById(m[1]);t&&tfCut(()=>t.getBoundingClientRect().top+window.scrollY-64)},400);
  return first}
/* moves the keyboard (and a screen reader) along with the page */
const tfFocus=t=>{if(!t)return;t.hasAttribute("tabindex")||t.setAttribute("tabindex","-1");t.focus({preventScroll:!0})};
/* a long jump happens behind a short fade, so nobody is flown through the whole drive */
function tfCut(target,before,after){const R=document.documentElement,y=()=>Math.max(0,Math.min(typeof target==="function"?target():target,R.scrollHeight-window.innerHeight));
  const land=()=>{before?.();let n=0;const put=()=>{const t=y();window.scrollTo({top:t,behavior:"instant"});if(++n<12&&Math.abs(window.scrollY-t)>2)return setTimeout(put,50);after?.();requestAnimationFrame(()=>R.removeAttribute("data-cut"))};
    requestAnimationFrame(()=>requestAnimationFrame(put))};
  if(tkStill())return land();R.setAttribute("data-cut","1");setTimeout(land,170)}
function tkBack(){const y=tkHomeY??0;tkHomeY=null;tfCut(y,()=>e0("/"))}

/* ---------- page-wide behaviour: reveal on scroll, jumps between sections, progress line ---------- */
function tfBoot(){
  const R=document.documentElement,still=tkStill();
  let io=null,show=null,watched=0,fired=false;
  if("IntersectionObserver"in window&&!still){
    R.classList.add("tf-js");
    /* once in, the marks come off, so the element's own hover styles work again */
    show=x=>{io.unobserve(x);if(x.hasAttribute("data-in"))return;x.setAttribute("data-in","");setTimeout(()=>{x.removeAttribute("data-rv");x.removeAttribute("data-in")},1500)};
    io=new IntersectionObserver(es=>{fired=true;for(const x of es)x.isIntersecting&&show(x.target)},{rootMargin:"0px 0px -11% 0px",threshold:.01});
    setTimeout(()=>{watched&&!fired&&R.classList.remove("tf-js")},3500)}
  /* everything that should drift in as it is reached. Only what is still below the screen is marked, so nothing already in view blinks */
  const DRIFT=".pick h3,.pick-t,.tf-rev-n,.tf-rev-d,.tf-rev li,.tf-yard-film,.tf-fire-q,.tf-qa,.svc-steps>li,.svc-fx>li,.tf-cast>*,.tf-filmget>*,.tf-filmqa>*,.svc-nav>*,.enq-part,.tf-foot-grid>*",met=new WeakSet;
  const mark=()=>{const H=window.innerHeight,to=[];for(const x of document.querySelectorAll(DRIFT)){if(met.has(x))continue;met.add(x);const r=x.getBoundingClientRect();if(!r.height||r.top<H)continue;
    let n=0;for(let y=x.previousElementSibling;y&&n<5&&Math.abs(y.getBoundingClientRect().top-r.top)<4;y=y.previousElementSibling)n++;to.push([x,n])}
    for(const[x,n]of to){x.style.setProperty("--i",n);x.setAttribute("data-rv","")}};
  let max=1;
  let due=0;const scan=()=>{due=0;if(io){mark();for(const x of document.querySelectorAll("[data-rv]:not([data-in])")){watched++;io.observe(x)}}};
  new MutationObserver(()=>{due||(due=requestAnimationFrame(scan))}).observe(document.body,{childList:true,subtree:true});scan();
  new ResizeObserver(()=>{max=Math.max(1,R.scrollHeight-window.innerHeight)}).observe(document.body);
  let raf=0;const tick=()=>{raf=0;const n=document.querySelector("[data-tf-progress]");n&&(n.style.transform=`scaleX(${Math.min(1,window.scrollY/max).toFixed(4)})`);
    if(io&&window.scrollY>=max-4)for(const x of document.querySelectorAll("[data-rv]:not([data-in])"))x.getBoundingClientRect().top<window.innerHeight&&show(x)};   /* the last lines of a page never climb past the trigger line */
  window.addEventListener("scroll",()=>{raf||(raf=requestAnimationFrame(tick))},{passive:true});
  /* turning the phone changes every length on the page: remember the part being read and how far through it, and go back there */
  const pins=()=>{const q=[];const add=(n,pt,vh)=>{if(!n)return;const r=n.getBoundingClientRect();q.push({n,top:r.top+window.scrollY-pt,len:r.height-vh,h:r.height})};const vh=window.innerHeight-64;
    add(document.querySelector("#home"),64,vh);add(document.querySelector("[data-pin]")?.parentElement?.parentElement,64,vh);add(document.querySelector("#parked"),64,vh);add(document.querySelector(".tf-yard"),64,vh);for(const n of document.querySelectorAll(".tf-turn"))add(n,64,vh);
    const o=document.querySelector(".tf-pin");o&&add(o,parseFloat(getComputedStyle(o).getPropertyValue("--pt"))||72,o.firstElementChild.offsetHeight);return q.filter(x=>x.len>40)};
  let place=null,wide=window.innerWidth,hold=0,noteT=0;
  const note=()=>{noteT=0;if(hold||window.innerWidth!==wide||!document.querySelector("#home")){hold||(place=null);return}const y=window.scrollY;let k=pins().findIndex(p=>y>=p.top-2&&y<=p.top+p.len+2);
    if(k>=0){const p=pins()[k];place={k:p.n===document.querySelector(".tf-pin")?".tf-pin":p.n.id?"#"+p.n.id:p.n.classList.contains("tf-yard")?".tf-yard":"[data-pin]",p:(y-p.top)/p.len};return}
    const mid=y+window.innerHeight/2;for(const n of document.querySelectorAll(".tf-pin,.tf-card,main section>.tf-wrap,main section,main header")){const r=n.getBoundingClientRect(),t=r.top+y;if(mid>=t&&mid<=t+r.height){place={n,f:(mid-t)/r.height};return}}place=null};
  const restore=()=>{if(!place)return;let y=null;if(place.k){const n=document.querySelector(place.k),q=pins().find(x=>place.k==="[data-pin]"?x.n.querySelector("[data-pin]")&&x.n.id!=="parked":x.n===n);if(q)y=q.top+place.p*q.len}
    else if(place.n.isConnected){const r=place.n.getBoundingClientRect();y=r.top+window.scrollY+place.f*r.height-window.innerHeight/2}y!=null&&window.scrollTo({top:y,behavior:"instant"})};
  window.addEventListener("scroll",()=>{hold||noteT||(noteT=setTimeout(note,120))},{passive:true});
  window.addEventListener("resize",()=>{if(window.innerWidth===wide)return;wide=window.innerWidth;clearTimeout(noteT);noteT=0;clearTimeout(hold);hold=setTimeout(()=>{restore();hold=0;note()},420);requestAnimationFrame(()=>requestAnimationFrame(restore))});
  /* links to a section on this page: glide when it is close, cut when it is far (no flying through the whole drive) */
  const go=t=>{const bk=document.querySelector(".tf-back"),y=Math.max(0,t.getBoundingClientRect().top+window.scrollY-64-(bk?bk.offsetHeight+20:0)),d=Math.abs(y-window.scrollY);
    if(still||d<2){window.scrollTo({top:y,behavior:"instant"});return tfFocus(t)}
    if(d<window.innerHeight*1.6){window.scrollTo({top:y,behavior:"smooth"});return tfFocus(t)}
    R.setAttribute("data-cut","1");setTimeout(()=>{window.scrollTo({top:y,behavior:"instant"});tfFocus(t);requestAnimationFrame(()=>requestAnimationFrame(()=>R.removeAttribute("data-cut")))},170)};
  document.addEventListener("click",ev=>{if(ev.defaultPrevented||ev.button||ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.altKey)return;const a=ev.target.closest?.("a[href]");if(!a)return;
    const m=/^\/?#([\w-]+)$/.exec(a.getAttribute("href"));if(!m)return;const t=document.getElementById(m[1]);if(!t)return;ev.preventDefault();go(t)},true);
}
em=tkHistory(()=>em,p=>{em=p;fh.forEach(f=>f())});   /* em, fh: the bundle's router */
tfBoot();

/* ---------- navigation ---------- */
function TfLang(){const{i18n:n}=br(),on=n.language?.toLowerCase().startsWith("zh")??!1;
  /* the page keeps its place: the lane is shorter in Chinese, so what was on screen moves. Same stop in the lane, or the nearest before it; same spot in any other section */
  const pick=l=>{const secs=()=>[...document.querySelectorAll("main section,footer")],Y=90,i=secs().findLastIndex(x=>{const r=x.getBoundingClientRect();return r.top<=Y&&r.bottom>Y}),x=secs()[i],id=x?.id,top=x?.getBoundingClientRect().top,all=secs().length,lane=id==="services"&&x.querySelector("[data-panes]"),slot=lane&&top<-window.innerHeight*.5&&[...x.querySelectorAll('[data-slot="r"]')].findIndex(q=>!q.inert),EN=Fr.map(q=>q.slug),ZH=TK_ZH.map(q=>q.slug),same=k=>k==="weddings"?"wedding-photos":k==="wedding-photos"?"weddings":k;
    const keep=()=>{const s2=secs(),x2=id?document.getElementById(id):s2[i+(s2.length-all)];if(!x2)return;const r=x2.getBoundingClientRect();
      if(lane&&slot>=0){const A=on?ZH:EN,B=on?EN:ZH;let t=-1;for(let q=slot;q>=0&&t<0;q--)t=Math.max(B.indexOf(A[q]),B.indexOf(same(A[q])));const road=x2.querySelector("[data-panes]").parentElement.parentElement.getBoundingClientRect();window.scrollTo({top:window.scrollY+road.top-64+Math.max(t,0)*(window.innerHeight-64)*TK_LONG+2,behavior:"instant"})}
      else window.scrollTo({top:window.scrollY+r.top-Math.max(top,-r.height+Y+1),behavior:"instant"})};
    i>=0&&window.scrollY>10&&requestAnimationFrame(()=>requestAnimationFrame(keep));
    n.changeLanguage(l);try{localStorage.setItem("tft.lang",l)}catch{}};   /* saved only when someone chooses */
  return u.jsxs("div",{className:"tf-lang",role:"group","aria-label":on?"语言":"Language",children:[u.jsx("button",{type:"button","aria-pressed":!on,onClick:()=>{on&&pick("en")},children:"EN"}),u.jsx("button",{type:"button","aria-pressed":on,onClick:()=>{on||pick("zh")},children:"中文"})]})}
function TfNav(){
  const e=Tt(),{t:d}=br(),[path]=h0(),[open,setOpen]=b.useState(!1),home=path==="/",at=h=>home?h.replace("/",""):h,shut=()=>setOpen(!1);
  b.useEffect(()=>{setOpen(!1)},[path]);
  b.useEffect(()=>{const r=document.documentElement;if(!open){r.removeAttribute("data-menu");return}r.setAttribute("data-menu","1");const rest=[...document.querySelectorAll("main,footer,.tf-back")];for(const n of rest)n.inert=!0;window.dispatchEvent(new Event("scroll"));const k=ev=>{if(ev.key==="Escape"){setOpen(!1);document.querySelector(".tf-burger")?.focus()}};window.addEventListener("keydown",k);return()=>{window.removeEventListener("keydown",k);r.removeAttribute("data-menu");for(const n of rest)n.inert=!1;window.dispatchEvent(new Event("scroll"))}},[open]);
  const items=lx.filter(w=>w.key!=="home");
  const link=(w,cls)=>w.kind==="anchor"?u.jsx("a",{href:at(w.href),className:cls,onClick:shut,children:d(`nav.${w.key}`)},w.key):u.jsx("a",{href:w.href,className:cls,onClick:shut,children:e(w.label,w.zh)},w.href);
  const zg=aa(),groups=cls=>tfGroups(zg).map(([t,l])=>u.jsxs("div",{children:[u.jsx("h4",{children:e(...t)}),l.map(k=>u.jsx("a",{href:svcHref(k),onClick:shut,className:cls,children:svcName(k,e)},k))]},t[0]));
  const gsv=path.startsWith("/guides/")&&GUIDES[path.slice(8)]?.svc,own=TF_SLUGS.some(k=>svcHref(k)===path);   /* a service page has its own form: the button goes there, not back to the list */
  const quote=x=>u.jsxs("a",{href:own?"#form":gsv?"/enquire?service="+gsv:at("/#estimate"),onClick:shut,className:"tf-btn "+x,"aria-label":e("Get a quote","获取报价"),children:[u.jsx("span",{className:"tf-long",children:e("Get a quote","获取报价")}),x&&u.jsx("span",{className:"tf-short",children:e("Quote","报价")}),u.jsx(TfIco,{d:"arrow",s:16})]});
  const wa=x=>TF_WHATSAPP&&u.jsx("a",{href:Hc,target:"_blank",rel:"noopener noreferrer","aria-label":e("Chat on WhatsApp","通过 WhatsApp 联系"),className:"tf-ico",children:u.jsx(Mh,{className:x})});
  /* the phone menu: every service by name, first and easy to hit */
  return u.jsxs("nav",{className:"tf-nav sticky top-0 z-50","aria-label":e("Main","主导航"),children:[
    u.jsxs("div",{className:"tf-nav-in",children:[
      u.jsxs("a",{href:"/",className:"tf-logo","aria-label":e("Tanks For That, home","Tanks For That 首页"),onClick:shut,children:["TANKS ",u.jsx("b",{children:"FOR THAT"})]}),
      u.jsx("div",{className:"tf-nav-links",children:items.map(w=>w.kind==="services"?u.jsxs("div",{className:"tf-drop",children:[u.jsxs("a",{href:"/services",className:"tf-nav-a","aria-haspopup":"true",children:[d("nav.services"),u.jsx(TfIco,{d:"down",s:13})]}),u.jsxs("div",{className:"tf-mega",children:[groups(""),u.jsxs("a",{href:"/services",className:"tf-mega-all",children:[e("All services","全部服务"),u.jsx(TfIco,{d:"arrow",s:15})]})]})]},"services"):link(w,"tf-nav-a"))}),
      u.jsxs("div",{className:"tf-nav-tools",children:[
        u.jsx("a",{href:Ec,className:"tf-tel",children:zh()}),
        u.jsx(Uh,{className:"tf-ico",children:u.jsx(Dh,{className:"h-4 w-4"})}),wa("h-4 w-4"),u.jsx(TfLang,{}),!path.startsWith("/enquire")&&quote("tf-btn--sm"),
        u.jsx("button",{type:"button",className:"tf-burger","aria-expanded":open,"aria-controls":"tf-menu","aria-label":d(open?"nav.closeMenu":"nav.openMenu"),onClick:()=>setOpen(!open),children:u.jsxs("span",{children:[u.jsx("i",{}),u.jsx("i",{}),u.jsx("i",{})]})})]})]}),
    u.jsx("i",{className:"tf-progress","data-tf-progress":!0,"aria-hidden":"true"}),
    open&&u.jsxs("div",{id:"tf-menu",className:"tf-menu",children:[
      u.jsxs("div",{className:"tf-menu-svc",children:[groups(""),u.jsxs("a",{href:"/services",onClick:shut,className:"tf-menu-all",children:[e("All services","全部服务"),u.jsx(TfIco,{d:"arrow",s:16})]})]}),
      u.jsx("div",{className:"tf-menu-main",children:items.filter(w=>w.kind!=="services").map(w=>link(w,"")).concat(u.jsx("a",{href:at("/#find"),onClick:shut,children:e("Find us","怎么来")},"find"),u.jsx("a",{href:at("/#gallery"),onClick:shut,children:d("nav.gallery")},"gallery"))}),
      u.jsxs("div",{className:"tf-menu-foot",children:[quote(""),wa("h-5 w-5"),u.jsx(Uh,{className:"tf-ico",children:u.jsx(Dh,{className:"h-5 w-5"})}),u.jsx("a",{href:Ec,"aria-label":e("Call us","致电"),className:"tf-ico",children:u.jsx(Sc,{className:"h-5 w-5"})})]})]})]})}
/* every page but the home page carries the way back, pinned under the navigation */
function TfBack(){const e=Tt(),[path]=h0();if(path==="/")return null;
  return u.jsx("div",{className:"tf-back",children:u.jsxs("button",{type:"button",onClick:tkBack,children:[u.jsx(TfIco,{d:"back",s:16}),u.jsx("span",{children:e("Back to the tanks","回去看坦克")})]})})}

/* ---------- shared parts ---------- */
function TfHead({k,t,meta,children,H="h2"}){return u.jsxs("div",{className:"tf-head","data-rv":!0,children:[u.jsxs("div",{className:"tf-head-top",children:[u.jsx("span",{className:"tf-label",children:k}),meta&&u.jsx("span",{className:"tf-label",children:meta})]}),u.jsx(H,{className:"tf-h2",children:tfNb(t)}),children&&u.jsx("p",{className:"tf-lede",children:tfNb(children)})]})}
function TfPlate({rows}){return u.jsx("dl",{className:"tf-plate",children:rows.map(([k,v])=>u.jsxs("div",{children:[u.jsx("dt",{children:k}),u.jsx("dd",{children:v})]},k))})}
/* A short film that plays as it crosses the screen. Frames download coarse-to-fine, so it moves from the first few files. */
/* The Chieftain circled by the drone. The card is pinned: the page holds still until the tank has turned all the way round,
   then rests a moment on the last frame before moving on. Without motion it is one still frame in a normal card. */
const ORBIT={n:144,near:92,per:6,cols:3,lo:12};   /* orbit.py must match. near: the close-up frames, all the fleet card shows; the drone flies away after them */
function TfOrbit({label,children}){
  const sec=b.useRef(null),cv=b.useRef(null),[still]=b.useState(tkStill);
  b.useEffect(()=>{const d=sec.current,h=cv.current;if(!d||!h)return;const card=d.firstElementChild,bar=d.querySelector("[data-bar]"),ctx=h.getContext("2d",{alpha:!1}),settle=tkSettle();let y=-1,last=0,top=0,len=1,on=!1,dirty=!0;
    const seq=tkSheets({whole:1,n:ORBIT.near,per:ORBIT.per,cols:ORBIT.cols,url:s=>`./orbit/${tkPad(s,2)}.webp`,lo:{url:"./orbit/lo.webp",cols:ORBIT.lo,rows:Math.ceil(ORBIT.n/ORBIT.lo)}},()=>kick());
    const measure=()=>{const vh=window.innerHeight,ch=card.offsetHeight,pt=Math.max(72,Math.round(64+(vh-64-ch)/2));d.style.setProperty("--pt",pt+"px");const r=d.getBoundingClientRect();top=r.top+window.scrollY-pt;len=Math.max(1,r.height-ch);
      const s=Math.min(window.devicePixelRatio||1,2),w=Math.max(2,Math.min(1200,Math.round(Math.max(h.clientWidth,h.clientHeight*1.5)*s))),hh=Math.round(w/1.5);if(h.width!==w||h.height!==hh){h.width=w;h.height=hh;ctx.imageSmoothingQuality="high";dirty=!0}kick()};
    const tick=t=>{const dt=Math.min(.05,(t-last)/1e3||.016);last=t;const E=still?.5:tkClamp(((window.scrollY-top)/len-.02)/.9);
      y=y<0||still?E:y+(E-y)*(1-Math.exp(-dt*12));Math.abs(E-y)<4e-4&&(y=E);
      const p=settle(y*(ORBIT.near-1),y!==E,dt,still);seq.paint(ctx,p,0,0,h.width,h.height,dirty)&&(dirty=!1);d.dataset.turn=y.toFixed(3);bar&&(bar.style.transform=`scaleX(${y.toFixed(4)})`);(y!==E||p!==Math.round(p))&&kick()};
    const pace=tkTicker(tick,()=>on),kick=pace.kick;
    const io=new IntersectionObserver(es=>{const v=es[es.length-1].isIntersecting;if(v===on)return;on=v;v?(seq.start(),kick()):seq.rest()},{rootMargin:"200% 0px"});io.observe(d);
    const ro=new ResizeObserver(measure);ro.observe(h);ro.observe(card);ro.observe(document.body);measure();window.addEventListener("scroll",pace.scroll,{passive:!0});
    return()=>{io.disconnect();ro.disconnect();pace.stop();seq.stop();window.removeEventListener("scroll",pace.scroll)}},[still]);
  return u.jsx("div",{ref:sec,className:"tf-pin","data-still":still?"":void 0,children:u.jsxs("article",{className:"tf-card tf-veh","data-rv":!0,style:{"--i":0},children:[u.jsxs("div",{className:"tf-veh-img tf-veh-film",children:[u.jsx("canvas",{ref:cv,role:"img","aria-label":label,className:"tf-film"}),!still&&u.jsx("div",{className:"tf-veh-rail","aria-hidden":"true",children:u.jsx("i",{"data-bar":!0})})]}),children]})})}
/* The yard flyover, pinned: the page holds still for a little over two screens while the drone crosses the yard, and the
   three steps of working with us take their turn on the picture. Without motion it is one still frame and the plain list. */
const YARD={n:135,lo:15,d:{per:6,cols:3,w:1664},m:{per:9,cols:3,w:960}};   /* media.py must match */
function TfYard({steps,label}){const e=Tt();
  const sec=b.useRef(null),cv=b.useRef(null),[still]=b.useState(tkStill),[phone,setPhone]=b.useState(()=>TF_STACK.matches);
  b.useEffect(()=>{const f=()=>setPhone(TF_STACK.matches);TF_STACK.addEventListener("change",f);return()=>TF_STACK.removeEventListener("change",f)},[]);
  b.useEffect(()=>{const d=sec.current,h=cv.current;if(!d||!h)return;const T=phone?YARD.m:YARD.d,ctx=h.getContext("2d",{alpha:!1}),lis=[...d.querySelectorAll("[data-step]")],bar=d.querySelector("[data-bar]"),settle=tkSettle(P=>{const R=Math.round(P);return R>86&&R<95?R<91?86:95:R});
    let raf=0,y=-1,last=0,top=0,len=1,on=!1,act=-1,dirty=!0;
    const seq=tkSheets({whole:1,n:YARD.n,per:T.per,cols:T.cols,url:s=>`./yard/${phone?"m":"d"}/${tkPad(s,2)}.webp`,lo:{url:"./yard/lo.webp",cols:YARD.lo}},()=>kick());
    const measure=()=>{const r=d.getBoundingClientRect();top=r.top+window.scrollY-64;len=Math.max(1,r.height-(window.innerHeight-64));
      const s=Math.min(window.devicePixelRatio||1,3),w=Math.max(2,Math.min(T.w,Math.round(Math.max(h.clientWidth,h.clientHeight*16/9)*s))),hh=Math.round(w*9/16);if(h.width!==w||h.height!==hh){h.width=w;h.height=hh;ctx.imageSmoothingQuality="high";dirty=!0}kick()};
    const tick=t=>{raf=0;const dt=Math.min(.05,(t-last)/1e3||.016);last=t;const E=still?.5:tkClamp((window.scrollY-top)/len);
      y=y<0||still?E:y+(E-y)*(1-Math.exp(-dt*11));Math.abs(E-y)<3e-4&&(y=E);
      const p=settle(y*(YARD.n-1),y!==E,dt,still);seq.paint(ctx,p,0,0,h.width,h.height,dirty)&&(dirty=!1);
      if(!still){const a=Math.min(steps.length-1,Math.floor(y*steps.length));if(a!==act){act=a;lis.forEach((n,i)=>n.toggleAttribute("data-on",i===a))}bar.style.transform=`scaleX(${y.toFixed(4)})`}
      (y!==E||p!==Math.round(p))&&kick()};
    const pace=tkTicker(tick,()=>on),kick=pace.kick;
    const io=new IntersectionObserver(es=>{const v=es[es.length-1].isIntersecting;if(v===on)return;on=v;v?(seq.start(),kick()):seq.rest()},{rootMargin:"120% 0px"});io.observe(d);
    const ro=new ResizeObserver(measure);ro.observe(h);ro.observe(document.body);measure();window.addEventListener("scroll",pace.scroll,{passive:!0});
    return()=>{io.disconnect();ro.disconnect();pace.stop();seq.stop();window.removeEventListener("scroll",pace.scroll)}},[still,phone,steps.length]);
  return u.jsx("div",{ref:sec,className:"tf-yard","data-still":still?"1":void 0,children:u.jsx("div",{className:"tf-yard-pin",children:u.jsxs("div",{className:"tf-wrap tf-yard-in",children:[
    u.jsxs("div",{className:"tf-yard-film",children:[u.jsx("canvas",{ref:cv,role:"img","aria-label":label,className:"tf-film"}),
    u.jsxs("div",{className:"tf-yard-side",children:[
      u.jsx("ol",{className:"tf-steps tf-yard-steps",children:steps.map(([a,c],i)=>u.jsxs("li",{"data-step":i,"data-on":still||i===0?"":void 0,children:[u.jsx("small",{children:e(`Step ${i+1} of 3`,`第 ${i+1} 步，共 3 步`)}),u.jsx("strong",{children:tfNb(a)}),u.jsx("span",{children:tfNb(c)})]},a))}),
      u.jsx("div",{className:"tf-yard-rail","aria-hidden":"true",children:u.jsx("i",{"data-bar":!0})})]})]})]})})})}
/* A band of the fleet's designations that rolls sideways with the page, like a track passing. */
function TfBand({words}){const r=b.useRef(null);
  b.useEffect(()=>{const n=r.current;if(!n||tkStill())return;const row=n.firstChild;let raf=0,on=!1;
    const tick=()=>{raf=0;const q=n.getBoundingClientRect(),vh=window.innerHeight,p=(vh-q.top)/(vh+q.height);row.style.transform=`translate3d(${(-4-p*30).toFixed(2)}%,0,0)`};
    const pace=tkTicker(tick,()=>on),kick=pace.kick;const io=new IntersectionObserver(es=>{on=es[es.length-1].isIntersecting;kick()},{rootMargin:"25% 0px"});io.observe(n);
    window.addEventListener("scroll",pace.scroll,{passive:!0});return()=>{io.disconnect();pace.stop();window.removeEventListener("scroll",pace.scroll)}},[]);
  return u.jsx("div",{ref:r,className:"tf-band","aria-hidden":"true",children:u.jsx("div",{className:"tf-band-row",children:[...words,...words,...words].map((w,i)=>u.jsx("span",{children:w},i))})})}

/* ---------- hero: the car-crush film, scrubbed by the page ----------
   The way out: over the last stretch (twice the section's negative bottom margin) the pinned scene starts to rise by itself, from standing
   still up to the speed of the page, so it never jerks loose. The next section is pulled up by the same amount and meets it exactly.
   The film runs on for another half screen while the scene leaves. */
function TfHero(){
  const e=Tt(),zhOn=aa(),sec=b.useRef(null),cv=b.useRef(null),[still]=b.useState(tkStill),[phone,setPhone]=b.useState(()=>TF_STACK.matches);
  b.useEffect(()=>{const f=()=>setPhone(TF_STACK.matches);TF_STACK.addEventListener("change",f);return()=>TF_STACK.removeEventListener("change",f)},[]);
  b.useEffect(()=>{const d=sec.current,h=cv.current;if(!d||!h)return;const q=s=>d.querySelector(s),b1=q("[data-beat='1']"),b2=q("[data-beat='2']"),b3=q("[data-beat='3']"),veil=q("[data-veil]"),bar=q("[data-bar]"),foot=q(".tf-hero-foot"),pin=d.firstElementChild;
    const ctx=h.getContext("2d",{alpha:!1});let raf=0,y=window.scrollY>40&&!still?0:-1,last=0,top=0,len=1,drawn=null,dirty=!0,live=-1,zoom=0,on=!1,soft=0,past=0;h.style.opacity=0;   /* taking over from the ready-made screen part-way down: the film runs up to the visitor, it does not cut to them */
    
    const seq=tkSequence(i=>`./hero/${phone?"m":"d"}/${tkPad(i,2)}.webp`,HERO_N,HERO_PER,()=>{dirty=!0;kick()},phone?7:9);
    const measure=()=>{const r=d.getBoundingClientRect();top=r.top+window.scrollY-64;len=Math.max(1,r.height-pin.offsetHeight);soft=-2*parseFloat(getComputedStyle(d).marginBottom)||0;past=pin.offsetHeight*.5/len;
      const s=Math.min(window.devicePixelRatio||1,phone?3:2),w=Math.max(2,Math.min(phone?1200:1920,Math.round(h.clientWidth*s))),hh=Math.max(2,Math.round(w*h.clientHeight/Math.max(1,h.clientWidth)));
      if(h.width!==w||h.height!==hh){h.width=w;h.height=hh;ctx.imageSmoothingQuality="high";drawn=null}dirty=!0;kick()};
    const set=(n,o,ty)=>{n.style.opacity=o.toFixed(3);n.style.transform=`translate3d(0,${ty.toFixed(1)}px,0)`;n.style.visibility=o<.01?"hidden":"visible"};
    const tick=t=>{raf=0;const dt=Math.min(.05,(t-last)/1e3||.016);last=t;
      const at=window.scrollY-top,E=still?.36:Math.max(0,Math.min(1+past,at/len));if(!still&&soft){const k=tkClamp((at-len+soft)/soft);pin.style.transform=k?`translate3d(0,${(-k*k*soft/2).toFixed(1)}px,0)`:"none"}
      y=y<0||still?E:y+(E-y)*(1-Math.exp(-dt*13));Math.abs(E-y)<4e-4&&(y=E);
      const im=seq.get(Math.round((still?y:tkClamp((y-.02)/(.98+past)))*(HERO_N-1)));
      const z=phone||still?1:1+.2*(1-tkEase(tkClamp(y/.22)));
      if(im&&(im!==drawn||dirty||z!==zoom)){const iw=im.width,ih=im.height,m=Math.max(h.width/iw,h.height/ih),x0=(h.width-iw*m)/2,y0=(h.height-ih*m)/2;ctx.drawImage(im,x0*z,h.height-z*(h.height-y0),iw*m*z,ih*m*z);drawn||(h.style.opacity=1);drawn=im;dirty=!1;zoom=z}
      if(!still){const i2=tkClamp((y-.31)/.09),o2=tkClamp((y-.6)/.09),a=1-tkEase(tkClamp((y-.03)/.14)),m=tkEase(i2)*(1-tkEase(o2)),z=tkEase(tkClamp((y-.8)/.1));
        set(b1,a,-(1-a)*36);set(b2,m,(1-i2)*26-o2*26);set(b3,z,(1-z)*26);veil.style.opacity=a.toFixed(3);bar.style.transform=`scaleX(${tkClamp(y).toFixed(4)})`;foot.toggleAttribute("data-end",y>.86);
        const L=a>.5?1:z>.5?3:0;if(L!==live){live=L;b1.inert=L!==1;b3.inert=L!==3}}
      y!==E&&kick()};
    const pace=tkTicker(tick,()=>on),kick=pace.kick;
    const io=new IntersectionObserver(es=>{const v=es[es.length-1].isIntersecting;if(v===on)return;on=v;wait();v?(wait=tkLoaded(()=>{seq.start();kick()})):seq.rest()},{rootMargin:"150% 0px"});let wait=()=>{};io.observe(d);
    const ro=new ResizeObserver(measure);ro.observe(h);ro.observe(document.body);measure();
    window.addEventListener("scroll",pace.scroll,{passive:!0});
    return()=>{wait();io.disconnect();ro.disconnect();pace.stop();seq.stop();window.removeEventListener("scroll",pace.scroll)}},[still,phone]);
  const off={opacity:0,visibility:"hidden"};
  return u.jsx("header",{ref:sec,id:"home",className:"tf-hero","data-still":still?"1":void 0,"data-zh":zhOn?"1":void 0,children:u.jsxs("div",{className:"tf-hero-pin",children:[
    u.jsx("div",{className:"tf-hero-poster","aria-hidden":"true",style:{backgroundImage:`url(./hero/${phone?"m":"d"}/001.webp)`}}),u.jsx("canvas",{ref:cv,role:"img","aria-label":e("A Chieftain tank drives over a hatchback","一辆酋长坦克碾过一辆两厢车"),className:"tf-hero-film"}),
    u.jsx("div",{"data-veil":!0,className:"tf-hero-veil","aria-hidden":"true"}),u.jsx("div",{className:"tf-hero-floor","aria-hidden":"true"}),
    u.jsxs("div",{"data-beat":"1",className:"tf-hero-copy",children:[
      u.jsx("p",{className:"tf-label",children:e("Tank and military vehicle hire, UK-wide","坦克与军用车辆租赁 · 覆盖全英")}),
      zhOn?u.jsxs("h1",{className:"tf-hero-h",children:["什么场合，",u.jsx("b",{children:"都有坦克。"})]}):u.jsxs("h1",{className:"tf-hero-h",children:[u.jsx("span",{children:"There’s a "}),u.jsx("span",{children:"tank "}),u.jsx("b",{children:"for that."})]}),
      u.jsxs("p",{className:"tf-lede",children:[e("Weddings, proms, film shoots and cars that had it coming. Real armour for all of it.","开坦克、碾汽车、拍婚纱照、拍电影，用的都是真坦克、真装甲车。"),u.jsx("span",{className:"tf-more",children:tfNb(e(" Over 200 vehicles through our partner Tanks-Alot, home of the Fast & Furious 6 Chieftain."," 通过合作伙伴 Tanks-Alot，我们可调用 200 多辆车，其中就有《速度与激情6》里的那辆酋长坦克。"))})]}),
      u.jsxs("div",{className:"tf-hero-actions",children:[u.jsxs("a",{href:"#estimate",className:"tf-btn",children:[e("Plan your tank day","安排你的坦克体验"),u.jsx(TfIco,{d:"arrow"})]}),u.jsx("a",{href:"#estimate",className:"tf-link",children:e("See prices","查看价格")})]})]}),
    u.jsxs("div",{"data-beat":"2",className:"tf-hero-beat",style:off,children:[u.jsxs("p",{className:"tf-hero-h tf-hero-h--b",children:[e("55 tonnes.","55 吨，"),u.jsx("b",{children:e("One hatchback.","对一辆小车。")})]}),u.jsx("p",{className:"tf-label",children:e("The Chieftain from Fast & Furious 6","《速度与激情6》里的那辆酋长坦克")})]}),
    u.jsxs("div",{"data-beat":"3",className:"tf-hero-beat",inert:!0,style:off,children:[u.jsx("p",{className:"tf-hero-h tf-hero-h--b",children:u.jsx("b",{children:e("Your turn.","该你了。")})}),
      u.jsxs("div",{className:"tf-hero-actions",children:[u.jsxs("a",{href:"/enquire?service=car-crushing",className:"tf-btn",children:[e("Plan your car crush","安排你的碾车体验"),u.jsx(TfIco,{d:"arrow"})]}),u.jsx("a",{href:"#services",className:"tf-btn tf-btn--ghost",children:e("All services","全部服务")})]})]}),
    u.jsxs("div",{className:"tf-hero-foot","aria-hidden":"true",children:[u.jsxs("span",{className:"tf-hero-hint",children:[u.jsx(TfIco,{d:"down",s:14}),u.jsxs("span",{children:[u.jsx("i",{children:e("Scroll to run it over","下滑，碾过这辆车")}),u.jsx("i",{children:e("Keep scrolling","继续下滑")})]})]}),u.jsx("span",{className:"tf-hero-track",children:u.jsx("i",{"data-bar":!0})})]})]})})}

/* ---------- about, questions ---------- */
function TfAbout(){const e=Tt(),zf=aa();
  const steps=[[e("Tell us your plan","说说你的计划"),e("Pick a service and answer a few quick questions. “Not sure yet” is a fine answer.","选择项目，回答几个简单问题。选“还不确定”也可以。")],
    [e("Get your price","收到报价"),e("Tanks-Alot emails you a quote, usually within a working day.","Tanks-Alot 会通过邮件发送报价，通常在一个工作日内。")],
    [e("Meet your tank","见到你的坦克"),e("At Spring Farm in Helmdon or at your venue, with the crew included.","在 Helmdon 的 Spring Farm，或在你的场地，车组随车服务。")]];
  /* each fact answers a worry and leads to the page that says more */
  const facts=[["corporate","branded-vehicles",e("You’re covered","保障齐全"),e("Every event and experience has public liability cover. For company events, the risk assessment and insurance documents come as standard.","所有活动和体验均投保公众责任险。企业活动还会提供风险评估和保险文件。"),e("Company events","企业活动")],
    ["driving","fv432-mud",e("You’re not on your own","全程有人陪同"),e("An instructor is with you on every drive. The crew are DBS checked, with military and film-set experience.","每次驾驶都有教练陪同。车组均通过英国 DBS 无犯罪记录审查，具备军队和影视拍摄经验。"),e("Tank driving","坦克驾驶")],
    ["tank-tours","tanks-field",e("100 acres to explore","100 英亩场地"),e("Rough ground, water crossings and steep climbs, plus the yard and armoury. Come and see it before you book anything.","越野地形、涉水路段和陡坡，还有车场和军械库。预订之前可以先来看看。"),e("Tank tours","坦克参观")],
    ["restoration","apc-workshop",e("They fix their own","自己的车自己修"),e("The workshop on site restores, maintains and makes parts for the vehicles. It takes on other people’s projects too.","场内车间负责车辆的修复、保养和零件制作，参观时可以去看看。"),e("Restoration","预约参观")]];
  return u.jsxs("section",{id:"about",className:"tf-sec",children:[
    u.jsx("div",{className:"tf-wrap tf-about",children:u.jsx(TfHead,{k:e("About","关于我们"),t:e("How booking works","预订流程"),children:e("Send your enquiry here. Our partner Tanks-Alot replies with a price, and supplies the vehicles, the crew and a 100 acre site.","在这里提交咨询。合作伙伴 Tanks-Alot 会回复报价，并提供车辆、车组和 100 英亩场地。")})}),
    u.jsx(TfYard,{steps,label:e("Drone footage flying over rows of armoured vehicles in the yard","无人机飞越场地内成排的装甲车辆")}),
    u.jsx("div",{className:"tf-wrap",children:u.jsx("dl",{className:"tf-facts",children:facts.map(([k,ph,a,c,l],i)=>u.jsxs("div",{"data-rv":!0,style:{"--i":i},children:[u.jsx("img",{...tfPic("./images/"+ph+".jpeg","(min-width:1000px) 300px, (min-width:600px) 46vw, 92vw"),alt:"",loading:"lazy",decoding:"async"}),u.jsx("dt",{children:a}),u.jsx("dd",{children:tfNb(c)}),u.jsx("dd",{children:u.jsxs("a",{href:"/services/"+(zf&&k==="restoration"?"tank-tours":k),className:"tf-link",children:[l,u.jsx(TfIco,{d:"arrow",s:15})]})})]},k))})})]})}
function TfQa({q,a}){const[o,s]=b.useState(!1),id=b.useId();return u.jsxs("div",{className:"tf-qa","data-open":o?"1":void 0,children:[u.jsxs("button",{type:"button","aria-expanded":o,"aria-controls":id,onClick:()=>s(!o),children:[u.jsx("span",{children:q}),u.jsx(TfIco,{d:"plus",s:20})]}),u.jsx("div",{id,className:"tf-qa-a",inert:!o,children:u.jsx("p",{children:a})})]})}
/* The questions heading: the Chieftain, seen from above, fires as you scroll to it. The shell uncovers "Fire away" as the scroll goes on; back up the page it reloads, and a tap fires it again.
   Without motion it is the same picture, already fired. */
function TfFire(){const e=Tt(),box=b.useRef(null),say=b.useRef(null),again=b.useRef(()=>{}),[still]=b.useState(tkStill),[shot,setShot]=b.useState(0),im=n=>u.jsx("img",{src:`./tank/${n}.webp`,alt:"",width:600,height:1695,loading:"lazy",decoding:"async",draggable:!1});
  b.useEffect(()=>{if(still)return;const d=box.current,w=say.current;let y=0,last=0,armed=!0,on=!1;
    const hold=d.closest(".tf-fhold"),pin=hold&&hold.firstElementChild;
    /* the hold: the section stays put while the bar fills. First third fires the gun, the rest drives the tank over the words and off the side */
    const tick=t=>{const dt=Math.min(.05,(t-last)/1e3||.016);last=t;const r=d.getBoundingClientRect();let E,p=0;
      if(pin){const top=Math.min(76,window.innerHeight-pin.offsetHeight-12),H=hold.getBoundingClientRect(),run=Math.max(1,H.height-pin.offsetHeight);pin.style.top=top+"px";p=tkClamp((top-H.top)/run);E=tkClamp(p/.3);
        const D=tkEase(tkClamp((p-.42)/.5)),dx=parseFloat(d.style.getPropertyValue("--dx"))||0;hold.style.setProperty("--p",p.toFixed(4));d.style.setProperty("--dx",(D*(window.innerWidth-(r.left)+24)).toFixed(1)+"px");d.dataset.drive=D>0?"1":""}
      else E=tkClamp((.84-(r.top+r.height/2)/window.innerHeight)/.24);
      if(E>0&&armed){armed=!1;setShot(n=>n+1)}else if(E===0&&y<.02)armed=!0;
      y+=(E-y)*(1-Math.exp(-dt*9));Math.abs(E-y)<.003&&(y=E);w.style.setProperty("--y",y.toFixed(4));w.dataset.fly=y>.01&&y<.99?"1":"";y!==E&&kick()};
    const pace=tkTicker(tick,()=>on),kick=pace.kick;again.current=()=>{y=0;setShot(n=>n+1);kick()};
    const io=new IntersectionObserver(x=>{on=x[x.length-1].isIntersecting;on?kick():(y=0,armed=!0,w.style.setProperty("--y","0"))},{rootMargin:"10% 0px"});io.observe(d);window.addEventListener("scroll",pace.scroll,{passive:!0});
    return()=>{io.disconnect();pace.stop();window.removeEventListener("scroll",pace.scroll)}},[still]);
  return u.jsxs("div",{className:"tf-fire",children:[u.jsx("h2",{className:"tf-fire-q",children:e("Questions?","有问题？")}),
    u.jsxs("div",{ref:box,className:"tf-fire-row","data-shot":still?"still":shot?"1":void 0,children:[
      u.jsxs("button",{type:"button",className:"tf-fire-tank","aria-label":e("Fire the gun again","再开一炮"),onClick:()=>!still&&again.current(),children:[u.jsx("span",{className:"tf-fire-kick",children:u.jsxs("span",{className:"tf-fire-turn",children:[im("chief-shadow"),im("chief-hull"),im("chief-turret-shadow"),im("chief-turret")]})}),
        u.jsxs("span",{className:"tf-fire-blast","aria-hidden":"true",children:[u.jsx("i",{}),u.jsx("i",{}),u.jsx("i",{}),u.jsx("b",{})]})]},"t"+shot),
      u.jsxs("p",{ref:say,className:"tf-fire-say",children:[u.jsx("span",{children:e("Fire away","尽管开火")}),u.jsx("i",{"aria-hidden":"true"})]})]})]})}
function TfFaq(){const e=Tt();
  const qa=[[e("Where are you based?","你们在哪里？"),e("Experiences run in the Midlands, on our partner's 100 acres of courses and facilities. Vehicles can also be transported nationwide for events, film work and deliveries.","体验活动在英格兰中部进行，场地是合作伙伴的 100 英亩赛道和设施。车辆也可运往英国各地，用于活动、拍摄或交付。")],
    [e("Are the vehicles real military hardware?","这些车辆是真正的军用装备吗？"),e("Yes, nearly all of them. The Tiger is a replica, and a few others are one-off builds. Some types, such as the FV430 family and the Stormer, are still used by the British Army. Weapons on the vehicles you drive are deactivated.","是的，绝大多数都是。虎式坦克是复制品，另有几辆是独一无二的改装车。FV430 车族和风暴者等部分车型至今仍在英国陆军服役。你驾驶的车辆，武器均已失效处理。")],
    [e("How far ahead should I book?","需要提前多久预订？"),e("Four to six weeks at least. Prom season (May to July) and corporate dates book out months ahead. Full-day experiences run on set dates, usually the last Saturday of the month from April to October, except August.","至少提前 4 至 6 周。5 至 7 月和企业档期往往数月前就订满。全日体验在固定日期举行，通常为 4 至 10 月每月最后一个周六，8 月除外。")],
    [e("Is food provided?","提供餐食吗？"),e("Full-day experiences include a freshly prepared hot lunch, with tea, coffee and biscuits all day. BBQ and catering packages are available for group bookings.","全日体验含现做热午餐，全天供应茶、咖啡和饼干。团体预订可选烧烤和餐饮套餐。")]];
  return u.jsx("section",{id:"faq",className:"tf-sec",children:u.jsx("div",{className:"tf-fhold","data-still":tkStill()?"1":void 0,children:u.jsxs("div",{className:"tf-wrap tf-faq",children:[u.jsx(TfFire,{}),u.jsx("div",{className:"tf-fbar","aria-hidden":"true",children:u.jsx("i",{})}),u.jsxs("div",{className:"tf-faq-list",children:[qa.map(([q,a])=>u.jsx(TfQa,{q,a},q))]})]})})})}

/* page not found: in the site's own colours, with a way out */
function TfLost(){const e=Tt(),{t}=br();return u.jsx("section",{className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx(TfHead,{k:"404",t:t("notFound.title"),children:t("notFound.description")}),u.jsxs("a",{href:"/",className:"tf-btn",children:[e("Go to the home page","返回首页"),u.jsx(TfIco,{d:"arrow",s:16})]})]})})}

/* ---------- fleet ---------- */
document.addEventListener("touchstart",()=>{},{passive:!0});   /* lets iPhones show :active */
const TF_NARROW=window.matchMedia("(max-width:719.98px)");
const TF_VZH={4:[["wedding-photos"],["london"]],5:[["film-tv"]]};   /* the cards that lead elsewhere in Chinese */
const TF_VEH=[[["car-crushing",["Crush a car in it, from £999","开它碾车，£999 起"]],["film-tv"]],[["abbot",["Drive it, £275","驾驶一次 £275"]]],[["fv432",["Drive it, £260","驾驶一次 £260"]]],[["fury-sherman",["Drive the Fury one, £350","驾驶《狂怒》那辆 £350"]]],[["weddings"],["proms"]],[["stag-hen"]]];   /* what each fleet card leads to, in the same order */
function TfFleet(){const e=Tt(),zv=aa(),[phone,setPhone]=b.useState(()=>TF_NARROW.matches);
  b.useEffect(()=>{const f=()=>setPhone(TF_NARROW.matches);TF_NARROW.addEventListener("change",f);return()=>TF_NARROW.removeEventListener("change",f)},[]);
  const v=[
    {film:e("Drone footage circling the Chieftain in its film bodywork, from the rear round to the gun","无人机环绕一辆保留着电影外壳的酋长坦克，从车尾绕到炮口"),tag:e("Main battle tank","主战坦克"),name:e("FV4201 Chieftain","FV4201 酋长"),body:e("The tank from Fast & Furious 6, still in its film bodywork. Drive it, crush a car with it or book it for a shoot.","《速度与激情6》里的那辆坦克，至今保留着拍摄时的外壳。可以驾驶、碾车，也可以租去拍摄。"),plate:[[e("Standard weight","标准重量"),e("55 t","55 吨")],[e("Main gun","主炮"),e("120 mm L11","120 毫米 L11")],[e("Engine","发动机"),e("Leyland L60, 750 bhp","利兰 L60，750 马力")],[e("Crew","乘员"),"4"],[e("In service","开始服役"),e("from 1967","1967 年")]]},
    {img:"./images/abbot-yard.jpeg",alt:e("An FV433 Abbot self-propelled gun parked in the yard","停在场地里的 FV433 阿伯特自行火炮"),tag:e("Self-propelled gun","自行火炮"),name:e("FV433 Abbot","FV433 阿伯特"),body:e("The one you drove down this page. A 105 mm gun on the FV430 chassis, in Royal Artillery service from 1965 to 1995.","就是你刚才一路开下来的那辆。FV430 底盘上的 105 毫米火炮，1965 至 1995 年在英国皇家炮兵服役。"),plate:[[e("Weight, laden","满载重量"),e("17.5 t","17.5 吨")],[e("Gun","火炮"),e("105 mm L13A1","105 毫米 L13A1")],[e("Engine","发动机"),e("Rolls-Royce K60, 240 bhp","罗尔斯·罗伊斯 K60，240 马力")],[e("Crew","乘员"),"4"],[e("Road speed","公路时速"),e("30 mph","30 英里")]]},
    {img:Fe.blackFv432,alt:e("A black FV432 seen head-on in the shed","车棚里的一辆黑色 FV432，正面"),tag:e("Armoured personnel carrier","装甲运兵车"),name:"FV432",body:e("The British Army's battle taxi since the 1960s. Ten seats in the back, so it does proms, weddings and driving days.","自 1960 年代起就是英军的“战场出租车”。后舱可坐 10 人，所以婚礼、活动和驾驶体验都用它。"),plate:[[e("Weight","重量"),e("15.3 t","15.3 吨")],[e("Seats","座位"),e("2 crew + 10","车组 2 人 + 10 人")],[e("Engine","发动机"),e("Rolls-Royce K60, 240 bhp","罗尔斯·罗伊斯 K60，240 马力")],[e("Road speed","公路时速"),e("32 mph","32 英里")],[e("Length","车长"),e("5.25 m","5.25 米")]]},
    {img:Fe.shermanTanks,alt:e("Two Sherman tanks on wet grass","湿草地上的两辆谢尔曼坦克"),tag:e("Second World War medium tank","二战中型坦克"),name:e("M4 Sherman","M4 谢尔曼"),body:e("More than one in the yard, including the stunt Sherman from the 2014 film Fury, which weighs about 12 tonnes. These figures are for a wartime Sherman.","场地里不止一辆，其中一辆是 2014 年电影《狂怒》的特技谢尔曼，重约 12 吨。以下是战时谢尔曼的数据。"),plate:[[e("Built","生产年份"),"1942–45"],[e("Total built","总产量"),e("about 50,000","约 5 万辆")],[e("Wartime weight","战时重量"),e("30 t and up","30 吨起")],[e("Crew","乘员"),"5"]]},
    {img:Fe.tankLimoExterior,alt:e("The white Tank Limo in UN markings outside a stone hall","涂着联合国标志的白色坦克礼车停在石砌大宅前"),tag:e("Stretched FV432","加长版 FV432"),name:e("Tank Limo","坦克礼车"),body:e("Two ex-British Army FV432 hulls cut and welded into one, with a two-man turret on top. Seven road wheels a side where a standard FV432 has five. Up to ten guests ride in the back, which makes it the wedding and prom regular.","由两辆英军退役 FV432 的车体切割后焊接成一辆，顶部装有双人炮塔。每侧 7 个负重轮，而标准 FV432 只有 5 个。后舱最多可坐 10 位宾客，是婚礼上的常客。"),plate:[[e("Built from","车体来源"),e("2 × FV432","2 辆 FV432")],[e("Length","车长"),e("about 22 ft (6.7 m)","约 6.7 米")],[e("Road wheels","负重轮"),e("7 a side","每侧 7 个")],[e("Guests","宾客"),e("up to 10","最多 10 位")]]},
    {img:Fe.zombieVehicle,alt:e("The black Zombie Response Vehicle with a mesh visor over the windscreen, launcher tubes and a shielded gun mount on the roof","黑色僵尸应急车，挡风玻璃上方有金属网罩，车身装有发射筒，车顶有带护盾的机枪座"),tag:e("Armoured patrol vehicle","装甲巡逻车"),name:e("Zombie Response Vehicle","僵尸应急车"),body:e("A Tactica built by Glover Webb in Hampshire, since given a light bar, mesh visor, launcher tubes and a paint job for the end of the world. A favourite for photos.","英国汉普郡 Glover Webb 制造的 Tactica 装甲车，后来加装了灯条、金属网罩和发射筒，换上末日涂装，是合影的热门之选。"),plate:[[e("Type","类型"),e("Glover Webb Tactica","Glover Webb Tactica")],[e("Engine","发动机"),e("Perkins Phaser diesel","珀金斯 Phaser 柴油机")],[e("Gearbox","变速箱"),e("5-speed automatic","5 速自动")],[e("Type introduced","车型推出"),"1988"]]}];
  /* on a phone the Chieftain keeps its film and the other five sit in a row to swipe */
  const card=(x,i)=>{const body=u.jsxs("div",{className:"tf-veh-body",children:[u.jsx("p",{className:"tf-label",children:x.tag}),u.jsx("h3",{className:"tf-h3",children:x.name}),u.jsx("p",{className:"tf-p",children:x.body}),u.jsx(TfPlate,{rows:x.plate}),u.jsx("p",{className:"tf-veh-go",children:(zv&&TF_VZH[i]||TF_VEH[i]).map(([k,t])=>u.jsxs("a",{href:svcHref(k),className:"tf-link",children:[t?e(...t):svcName(k,e),u.jsx(TfIco,{d:"arrow",s:15})]},k))})]});return x.film?u.jsx(TfOrbit,{label:x.film,children:body},x.name):u.jsxs("article",{className:"tf-card tf-veh","data-rv":!0,style:{"--i":(i-1)%3},children:[u.jsx("div",{className:"tf-veh-img",children:u.jsx("img",{...tfPic(x.img,"(min-width:1100px) 430px, (min-width:720px) 50vw, 92vw"),alt:x.alt,loading:"lazy",decoding:"async"})}),body]},x.name)};
  return u.jsxs("section",{id:"fleet",className:"tf-sec",children:[u.jsx(TfBand,{words:["FV4201 Chieftain","FV433 Abbot","FV432","M4 Sherman","Bv 206","Tank Limo"]}),
    u.jsxs("div",{className:"tf-wrap",children:[u.jsx(TfHead,{k:e("The fleet","车队"),t:e("Over 200 vehicles. Here are seven.","200 多辆车，先看七辆"),meta:e("7 of 200+","200+ 辆中的 7 辆"),children:e("Genuine military vehicles and a few one-off builds, all held by Tanks-Alot. Weapons on the vehicles you drive are deactivated.","真正的军用车辆，外加几辆独一无二的改装车，全部由 Tanks-Alot 持有。你驾驶的车辆，武器均已失效处理。")}),
      phone?u.jsxs(b.Fragment,{children:[u.jsx("div",{className:"tf-fleet",children:card(v[0],0)}),u.jsx("p",{className:"tf-label tf-swipe-l",id:"fleet-more",children:e("Swipe for five more","左右滑动，再看五辆")}),u.jsx("div",{className:"tf-swipe",role:"region",tabIndex:0,"aria-labelledby":"fleet-more",children:v.slice(1).map((x,i)=>card(x,i+1))})]}):u.jsx("div",{className:"tf-fleet",children:v.map(card)})]})]})}

/* ---------- gallery ---------- */
function TfLightbox({images,names,index:n,onClose,onChange}){const e=Tt(),box=b.useRef(null),open=n!==null,N=images.length,live=b.useRef({});live.current={n,onClose,onChange};
  b.useEffect(()=>{if(!open)return;const from=document.activeElement;document.body.style.overflow="hidden";box.current?.querySelector("button")?.focus();
    const k=ev=>{const{n,onClose,onChange}=live.current;if(ev.key==="Escape")onClose();else if(ev.key==="ArrowRight")onChange((n+1)%N);else if(ev.key==="ArrowLeft")onChange((n-1+N)%N);
      else if(ev.key==="Tab"){const q=[...box.current.querySelectorAll("button")],i=q.indexOf(document.activeElement);ev.preventDefault();q[(i+(ev.shiftKey?-1:1)+q.length)%q.length].focus()}};
    window.addEventListener("keydown",k);return()=>{window.removeEventListener("keydown",k);document.body.style.overflow="";from?.focus?.({preventScroll:!0})}},[open,N]);
  if(!open||!images[n])return null;const go=d=>ev=>{ev.stopPropagation();onChange((n+d+N)%N)};
  return u.jsxs("div",{ref:box,role:"dialog","aria-modal":"true","aria-label":e("Photo viewer","图片查看器"),onClick:onClose,className:"tf-box",children:[
    u.jsx("button",{type:"button",className:"tf-box-x","aria-label":e("Close","关闭"),onClick:onClose,children:u.jsx(TfIco,{d:"plus",s:28})}),
    u.jsx("button",{type:"button",className:"tf-box-l","aria-label":e("Previous photo","上一张"),onClick:go(-1),children:u.jsx(TfIco,{d:"back",s:28})}),
    u.jsx("img",{src:images[n],alt:names[n],onClick:ev=>ev.stopPropagation()}),
    u.jsx("button",{type:"button",className:"tf-box-r","aria-label":e("Next photo","下一张"),onClick:go(1),children:u.jsx(TfIco,{d:"arrow",s:28})}),
    u.jsxs("p",{"aria-live":"polite",children:[names[n],u.jsx("span",{children:`${n+1} / ${N}`})]})]})}
function TfGallery(){const e=Tt(),box=l4(),[all,setAll]=b.useState(!1),grid=b.useRef(null);
  const more=()=>{setAll(!0);requestAnimationFrame(()=>grid.current?.children[matchMedia("(min-width:800px)").matches?11:8]?.focus({preventScroll:!0}))};   /* phones start with eight photos */
  const shots=[[Fe.tankCrushingCar,"b",e("The Chieftain on top of a hatchback","酋长坦克压在一辆两厢车上")],[Fe.weddingDodge,"w",e("Dodge WC command car, dressed for a wedding","为婚礼装点的道奇 WC 指挥车")],[Fe.carPile,"",e("Where the crushed cars end up","被碾过的车，最后都停在这里")],[Fe.zombieVehicle,"",e("Zombie Response Vehicle","僵尸应急车")],[Fe.abbotField,"b",e("FV433 Abbot, side on","FV433 阿伯特自行火炮侧面")],[Fe.gvozdika,"w",e("2S1 Gvozdika, Soviet 122 mm self-propelled howitzer","2S1“康乃馨”，苏联 122 毫米自行榴弹炮")],[Fe.tankLimoSide,"b",e("The Tank Limo, side on","坦克礼车侧面")],[Fe.brandedVehicles,"w",e("A black armoured carrier in sponsor paint, in the yard line-up","场地里的一排车辆，中间是一辆黑色赞助商涂装的装甲运兵车")],[Fe.grenadeTank,"",e("An Abbot in promotional paint","品牌涂装的阿伯特自行火炮")],[Fe.sasJeep,"",e("Desert jeep with twin machine guns","装有双联机枪的沙漠吉普")],[Fe.bentley,"w",e("The off-road Bentley, in wedding bows","系着婚礼花结的越野宾利")],[Fe.tigerReplica,"w",e("Tiger I replica","虎式坦克复制品")],[Fe.furySherman,"",e("The stunt Sherman from Fury","电影《狂怒》中的谢尔曼特技坦克")],[Fe.stormer,"",e("Alvis Stormer","阿尔维斯“风暴者”")],[Fe.shermanRear,"",e("The Sherman from Fury, from the back","电影《狂怒》中的谢尔曼，车尾视角")],[Fe.bv206,"",e("Hägglunds Bv 206","赫格隆 Bv 206")],[Fe.yard360,"w",e("The yard, straight down from a drone","无人机垂直俯拍的场地")],[Fe.fv432Mud,"w",e("FV432 armoured carrier, straight off the course","刚从场地开回来的 FV432 装甲运兵车")],[Fe.gvozdikaMelisa,"w",e("Another Gvozdika. Her turret says Melisa","另一辆“康乃馨”，炮塔上写着 Melisa")],[Fe.tanksField,"b",e("Two Chieftains after rain. The pale one is the film tank","雨后的两辆酋长坦克，浅色那辆是拍摄用车")],[Fe.chieftainYard,"",e("A Chieftain under the lean-to","棚下的酋长坦克")],[Fe.trackedCarriers,"",e("Tracked carriers in camouflage","迷彩涂装的履带运输车")],[Fe.centurionShed,"w",e("A Centurion in the shed, under a good layer of dust","停在棚里的百夫长坦克，落满灰尘")],[Fe.gvozdikaProject,"w",e("A Gvozdika with brambles growing through the tracks","荆棘从履带间长出来的“康乃馨”")],[Fe.chieftainField,"w",e("A Chieftain parked in the long grass","停在深草里的酋长坦克")],[Fe.yardLandrovers,"",e("Military Land Rovers in the yard","场地里的军用路虎")],[Fe.yardAutumn,"",e("The yard and the fields behind it, from a drone","无人机拍摄的场地和后面的田野")],[Fe.abbotGunView,"w",e("Over the Abbot’s 105 mm gun","从阿伯特的 105 毫米炮上方看出去")]];
  return u.jsxs("section",{id:"gallery",className:"tf-sec",children:[u.jsxs("div",{className:"tf-wrap",children:[u.jsx(TfHead,{k:e("Gallery","图库"),t:e("From the yard","场地实拍"),meta:e(`${shots.length} photographs`,`${shots.length} 张照片`)}),
      u.jsx("div",{className:"tf-shots",ref:grid,"data-all":all?"":void 0,children:shots.map(([src,k,cap],i)=>u.jsxs("button",{type:"button",onClick:()=>box.open(i),"aria-label":e(`${cap}. View larger`,`${cap}，查看大图`),className:"tf-shot"+(k?" tf-shot--"+k:""),"data-rv":!0,style:{"--i":i%4},children:[u.jsx("img",{...tfPic(src,k==="b"?"(min-width:1400px) 760px, (min-width:800px) 56vw, 122vw":k?"(min-width:1400px) 616px, (min-width:800px) 46vw, 92vw":"(min-width:1400px) 430px, (min-width:800px) 33vw, 52vw"),alt:"",loading:"lazy",decoding:"async"}),u.jsx("span",{children:cap})]},src))}),!all&&u.jsx("button",{type:"button",className:"tf-btn tf-btn--ghost tf-shots-more",onClick:more,children:e(`Show all ${shots.length} photos`,`显示全部 ${shots.length} 张照片`)})]}),
    u.jsx(TfLightbox,{images:shots.map(s=>$r(s[0])),names:shots.map(s=>s[2]),index:box.index,onClose:box.close,onChange:box.set})]})}

/* ---------- find us: drawn from open road data by map.py; labels are text, so they stay sharp and translate ---------- */
const TF_GATE="52.079243,-1.160171",TF_ADDR=["Spring Farm, Welsh Lane","Helmdon, Brackley","Northamptonshire","NN13 5QD"];
function TfFind(){const e=Tt(),[v,setV]=b.useState("area"),[done,setDone]=b.useState(!1);
  const V={area:{pin:[49.5,50.4],t:[["Banbury",11,69,1],["Brackley",55.5,86,1],["Towcester",87,28,1],["Silverstone",85,53],["Helmdon",62,44.5]],r:[["M40",17.6,79],["A43",62.1,62.9],["A422",32,63.5],["B4525",31,44.5]],alt:e("Map of the roads between Banbury, Brackley and Towcester. Tanks-Alot is on the B4525, about halfway between the M40 and the A43.","班伯里、布拉克利和托斯特之间的公路图。Tanks-Alot 位于 B4525 公路旁，大约在 M40 与 A43 的中间。")},
    gate:{pin:[45,55.6],t:[["Helmdon",68,25,1],["Greatworth",15,66],["Falcutt",79,49],["M40",7,27.5,2,"l"],[e("Brackley","往布拉克利"),62,91,2,"d"],["A43",92,66,2,"r"]],r:[["B4525",29,48.5]],alt:e("Close-up map. The entrance is on Welsh Lane, the B4525, just west of the Helmdon crossroads.","局部地图：入口位于 Welsh Lane（B4525）旁，Helmdon 十字路口以西不远处。")}}[v];
  const copy=()=>{const ok=()=>{setDone(!0);setTimeout(()=>setDone(!1),2200)};navigator.clipboard?.writeText(TF_ADDR.join(", ")).then(ok,()=>{})};
  return u.jsx("section",{id:"find",className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx(TfHead,{k:e("Find us","怎么来"),t:e("Near Helmdon, north of Brackley.","布拉克利（Brackley）以北，Helmdon 村附近。"),children:e("Tanks-Alot keeps the vehicles and the driving courses at Spring Farm, on the B4525 near Helmdon. Days here run by booking, so please arrange your visit before you set off.","Tanks-Alot 的车辆和驾驶场地都在 Spring Farm，紧邻 Helmdon 村附近的 B4525 公路。所有活动均需预约，出发前请先与我们约好。")}),
    u.jsxs("div",{className:"tf-find","data-rv":!0,children:[
      u.jsxs("div",{className:"tf-map",role:"img","aria-label":V.alt,children:[["area","gate"].map(k=>u.jsx("img",{src:`./images/map-${k}.svg`,alt:"",loading:"lazy",decoding:"async",width:1440,height:1000,"data-on":k===v?"":void 0},k)),
        u.jsxs("div",{className:"tf-map-l","aria-hidden":"true",children:[V.r.map(([n,x,y])=>u.jsx("b",{style:{left:x+"%",top:y+"%"},"data-m":n[0]==="M"?"":void 0,children:n},n)),V.t.map(([n,x,y,k,d])=>u.jsx("span",{style:{left:x+"%",top:y+"%"},"data-k":k||0,"data-d":d,children:n},n+x)),
          u.jsxs("i",{style:{left:V.pin[0]+"%",top:V.pin[1]+"%"},children:[u.jsx("svg",{viewBox:"0 0 32 40",children:u.jsx("path",{d:"M16 39C16 39 30 24.500 30 15A14 14 0 1 0 2 15C2 24.500 16 39 16 39Z"})}),u.jsx("em",{children:"Tanks-Alot"})]})]})]}),
      u.jsxs("div",{className:"tf-find-side",children:[
        u.jsx("div",{className:"tf-map-tabs",role:"group","aria-label":e("Map view","地图视图"),children:[["area",e("Getting here","前往路线")],["gate",e("The last mile","入口位置")]].map(([k,l])=>u.jsx("button",{type:"button","aria-pressed":v===k,onClick:()=>setV(k),children:l},k))}),
        u.jsx("address",{children:TF_ADDR.map((l,i)=>u.jsx("span",{children:l},i))}),
        u.jsxs("div",{className:"tf-find-go",children:[u.jsxs("a",{href:`https://www.google.com/maps/dir/?api=1&destination=${TF_GATE}`,target:"_blank",rel:"noopener noreferrer",className:"tf-btn",children:[e("Get directions","Google 地图"),u.jsx(TfIco,{d:"arrow"})]}),u.jsx("a",{href:`https://maps.apple.com/?daddr=${TF_GATE}&dirflg=d`,target:"_blank",rel:"noopener noreferrer",className:"tf-btn tf-btn--ghost",children:e("Apple Maps","Apple 地图")}),u.jsx("button",{type:"button",onClick:copy,className:"tf-btn tf-btn--ghost","aria-live":"polite",children:done?e("Copied","已复制"):e("Copy address","复制地址")})]}),
        u.jsxs("p",{className:"tf-map-c",children:[e("Map data ","地图数据 "),u.jsx("a",{href:"https://www.openstreetmap.org/copyright",target:"_blank",rel:"noopener noreferrer",children:"© OpenStreetMap contributors"}),", Overture Maps Foundation"]})]})]})]})})}

/* ---------- contact, footer ---------- */
function TfContact(){const e=Tt();
  return u.jsx("section",{id:"contact",className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap tf-contact",children:[
    u.jsx(TfHead,{k:e("Enquire","咨询"),t:e("Ready to roll?","准备出发了吗？"),children:e("An event, a shoot or a birthday that needs a tank. Expect a reply within a working day, usually.","活动、拍摄，或者一个需要坦克的生日。通常一个工作日内回复。")}),u.jsxs("div",{children:[u.jsxs("div",{"data-rv":!0,children:[u.jsxs("p",{className:"tf-formhint",children:[e("After a price for one of our services? ","想了解某项服务的价格？"),u.jsx("a",{href:"#estimate",children:e("Its own form is quicker","用专门的表单更快")})]}),u.jsx(u4,{}),u.jsxs("p",{className:"tf-formnote",children:[e("We pass your details to Tanks-Alot so they can quote. ","我们会把你的信息转给 Tanks-Alot，以便他们报价。"),u.jsx("a",{href:"/privacy",children:e("Privacy notice","隐私声明")})]})]})]}),
    u.jsxs("dl",{className:"tf-aside","data-rv":!0,children:[
      u.jsxs("div",{children:[u.jsx("dt",{children:e("Reply time","回复时间")}),u.jsx("dd",{children:e("Usually within a working day","通常一个工作日内")})]}),
      u.jsxs("div",{children:[u.jsx("dt",{children:e("Talk to us","直接联系")}),u.jsxs("dd",{className:"tf-aside-row",children:[u.jsxs("a",{href:Ec,className:"tf-btn tf-btn--ghost",children:[u.jsx(Sc,{className:"h-4 w-4"}),zh()]}),TF_WHATSAPP&&u.jsxs("a",{href:Hc,target:"_blank",rel:"noopener noreferrer",className:"tf-btn tf-btn--ghost",children:[u.jsx(Mh,{className:"h-4 w-4"}),"WhatsApp"]}),u.jsxs(Uh,{className:"tf-btn tf-btn--ghost",children:[u.jsx(Dh,{className:"h-4 w-4"}),e("WeChat","微信")]})]})]})]})]})})}
function TfFoot(){const e=Tt(),{t:d}=br(),[path]=h0(),at=h=>path==="/"?h.replace("/",""):h,y=new Date().getFullYear();
  const links=[["/#about",d("nav.about")],["/services",e("All services","全部服务")],["/#fleet",d("nav.fleet")],["/vouchers",e("Vouchers","礼品券")],["/#gallery",d("nav.gallery")],["/#reviews",e("Reviews","评价")],["/blog",e("News","新闻")],["/#contact",d("nav.contact")]];
  return u.jsxs("footer",{className:"tf-foot",children:[
    u.jsxs("div",{className:"tf-wrap tf-foot-grid",children:[
      u.jsxs("div",{children:[u.jsx("p",{className:"tf-foot-lead",children:e("Some days need a tank.","特别的日子，就得来辆坦克。")}),u.jsx("p",{style:{marginTop:16,maxWidth:"30rem"},children:tfNb(e("Partner of Tanks-Alot, with access to over 200 tanks, APCs and military vehicles for events, film, driving days and corporate hire.","Tanks-Alot 的合作伙伴，可调用 200 多辆坦克、装甲运兵车和军用车辆，用于活动、影视、驾驶体验和企业租用。"))}),u.jsxs("a",{href:at("/#estimate"),className:"tf-btn",style:{marginTop:24},children:[e("Plan your tank day","安排你的坦克体验"),u.jsx(TfIco,{d:"arrow"})]})]}),
      u.jsxs("div",{children:[u.jsx("h4",{"aria-level":2,children:e("Explore","浏览")}),u.jsx("ul",{children:links.map(([h,l])=>u.jsx("li",{children:u.jsx("a",{href:h.startsWith("/#")?at(h):h,children:l})},h))})]}),
      u.jsxs("div",{children:[u.jsx("h4",{"aria-level":2,children:e("Guides","指南")}),u.jsx("ul",{children:gdList(Object.keys(GUIDES),aa()).map(k=>u.jsx("li",{children:u.jsx("a",{href:"/guides/"+k,children:e(...GUIDES[k].n)})},k))})]}),
      u.jsxs("div",{children:[u.jsx("h4",{"aria-level":2,children:e("Contact","联系")}),u.jsxs("div",{className:"tf-foot-call",children:[u.jsxs("a",{href:Ec,className:"tf-foot-tel","aria-label":e("Call ","致电 ")+zh(),children:[u.jsx(Sc,{className:"h-6 w-6"}),zh()]}),
        u.jsx("p",{children:e("Replies usually within a working day","通常一个工作日内回复")}),
        TF_WHATSAPP&&u.jsx("a",{href:Hc,target:"_blank",rel:"noopener noreferrer",className:"tf-btn tf-btn--ghost",children:"WhatsApp"}),
        u.jsxs("p",{className:"tf-foot-at",children:["Spring Farm, Helmdon",u.jsx("br",{}),"NN13 5QD"]}),u.jsxs("a",{href:at("/#find"),className:"tf-btn tf-btn--ghost",children:[e("Map and directions","地图与路线"),u.jsx(TfIco,{d:"arrow",s:16})]})]})]})]}),
    u.jsx("div",{className:"tf-foot-mark","aria-hidden":"true",children:"TANKS FOR THAT"}),
    u.jsxs("div",{className:"tf-wrap tf-foot-base",children:[u.jsx("span",{children:d("footer.copyright",{year:y})}),u.jsx("nav",{className:"tf-foot-legal","aria-label":e("Legal pages","法律页面"),children:Object.keys(LEGAL_PAGES).map(x=>u.jsx("a",{href:"/"+x,children:e(...LEGAL_PAGES[x].t)},x))}),u.jsx("span",{children:e("Partner of Tanks-Alot","Tanks-Alot 合作伙伴")})]})]})}

/* ---------- home ---------- */
function TfHome(){const e=Tt();
  return u.jsxs("div",{className:"bg-background text-foreground",children:[
    u.jsx(mi,{title:e("Tank Driving and Military Vehicle Hire | Tanks For That","坦克驾驶与军用车辆租用 | Tanks For That"),description:e("Tank driving, car crushing, wedding and prom arrivals, film and corporate hire. Access to over 200 tanks and military vehicles through our partner Tanks-Alot. UK-wide.","坦克驾驶、碾车、专车接送的坦克体验日、坦克婚纱照、影视及企业租用。通过合作伙伴 Tanks-Alot 可调用 200 多辆坦克和军用车辆，服务覆盖全英。"),image:Fe.tankCrushingCar}),
    u.jsx(TfHero,{}),u.jsx(a4,{}),u.jsx(r4,{}),u.jsx(EstCalc,{}),u.jsx(TfReviews,{}),u.jsx(TfAbout,{}),u.jsx(TfFaq,{}),u.jsx(TfFleet,{}),u.jsx(TfFind,{}),u.jsx(TfGallery,{}),u.jsx(TfContact,{})]})}
