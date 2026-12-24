/* ===== Enquiry forms, service pages and the sent page. Readable source; build.py splices it into assets/app.js =====
   What each service asks is in forms/forms.json (Chinese in forms/forms.zh.json); forms_data.py turns that into TFF (forms), TFP (prices) and TFT (tiles).
   A question: k key, t type (one, many, number, text, area, date, time, money), l label, o options, r required, h help, u unit, x example,
   m the wording Tanks-Alot sees when it differs, if [[key, [option numbers]], or [key, 0, at least], or [key, 0, 0, this many answers]], all of which must hold,
   no {option number: the same, when it is left out}, cap [keys] no more than those numbers together. Every [a, b] pair is [English, Chinese]. An answer to a choice is kept as its number.
   Uses bundle symbols: b (React), u (jsx runtime), Tt, aa, h0, F2 (the query string, live), Uo, $o, VR (the enquiry request), rS, Mm, Kt, Hc, Ec, zh, Mh, Sc, yj, mi, $r, Fe, ct;
   from ui.js, estimate.js, legal.js: TfIco, tfNb, TfHead, TfQa, tkBack, tkStill, TfPick, LEGAL_TA_MAIL, TF_WHATSAPP. */
const TF_ELSE={n:["Something else","其他需求"],p:["Tell Tanks-Alot what you have in mind.","告诉 Tanks-Alot 你的想法。"],fx:[],st:[],s:"Enquiry",g:[{t:["Your idea","你的想法"],q:[{k:"idea",t:"area",l:["What do you have in mind?","你想做什么？"],r:1,m:"What they want"},{k:"when",t:"text",l:["When and where?","时间和地点？"],h:["If you know yet.","如已确定。"],m:"When and where"}]}]};
const enqForm=k=>Object.hasOwn(TFF,k||"")?TFF[k]:k==="other"?TF_ELSE:null,ENQ_EV={weddings:"wedding",proms:"prom",driving:"tour","car-crushing":"tour","tank-tours":"tour","team-building":"corporate",corporate:"corporate","film-tv":"film","stag-hen":"stag_do"};

/* ---------- memory: answers stay while the visitor looks at other pages; nothing is written to the device ---------- */
let tkEnq={a:{},who:{name:"",email:"",phone:""},note:{}},tkEnqSent=null;
const tkEnqL=new Set,enqSub=f=>(tkEnqL.add(f),()=>tkEnqL.delete(f)),enqSet=f=>{tkEnq=f(tkEnq);tkEnqL.forEach(g=>g())};
/* how each service's last send went: "busy", "again" (a retry), "fail", "sent". Kept here, not in the form, so leaving the page mid-send cannot send twice or lose the result */
const tkSend={},enqMark=(k,v)=>{v?tkSend[k]=v:delete tkSend[k];tkEnqL.forEach(g=>g())};
function enqPost(k,data,recap){const again=tkSend[k]==="fail",t0=Date.now();enqMark(k,again?"again":"busy");let over=!1;
  const no=()=>{if(!over){over=!0;setTimeout(()=>tkSend[k]!=="sent"&&enqMark(k,"fail"),Math.max(0,450-(Date.now()-t0)))}},wait=setTimeout(no,25e3);   /* "Sending" stays long enough to be seen, so a second try never looks like a dead button */
  VR(data).then(()=>{clearTimeout(wait);over=!0;tkEnqSent=recap;enqSet(o=>{const a={...o.a},note={...o.note};delete a[k];delete note[k];return{...o,a,note}});enqMark(k,"sent")},()=>{clearTimeout(wait);no()})}
try{const H=window.claude?.hot;if(H){H.snapshot?.(()=>({enq2:tkEnq}));const back=v=>{v?.enq2?.who&&!Object.keys(tkEnq.a).length&&enqSet(()=>v.enq2)};H.ready?H.ready(back):back(H.data)}}catch{}

/* ---------- answers -> what is shown, the price, the email ---------- */
const ENQ_MAIL=/^[^\s@,;:<>"().]+(\.[^\s@,;:<>"().]+)*@[^\s@,;:<>"().]+(\.[^\s@,;:<>"().]+)*\.[^\s@,;:<>"().]{2,}$/,enqGbp=n=>"£"+n.toLocaleString("en-GB");
const enqIso=t=>`${t.getFullYear()}-${String(t.getMonth()+1).padStart(2,"0")}-${String(t.getDate()).padStart(2,"0")}`;
const enqOne=s=>s==="people"?"person":s.replace(/s$/,"");   /* "1 driver", not "1 drivers" */
const enqDay=(iso,z)=>{const m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(iso);return m?new Date(Date.UTC(+m[1],m[2]-1,+m[3])).toLocaleDateString(z?"zh-CN":"en-GB",{timeZone:"UTC",weekday:"short",day:"numeric",month:"long",year:"numeric"}).replace(",",""):""};
const enqAll=f=>f.g.flatMap(g=>g.q),enqHas=v=>Array.isArray(v)?v.length>0:v!=null&&String(v).trim()!=="";
/* a follow-up shows only while the question it hangs from is on screen and answered that way */
const enqMeets=(f,a,L)=>L.every(([k,o,min,n])=>{const v=a[k],p=enqAll(f).find(x=>x.k===k);return enqShown(f,a,p)&&(o?(Array.isArray(v)?v:[v]).some(i=>o.includes(i)):n?(v||[]).length>=n:+v>=min)});
function enqShown(f,a,q){return!q.if||enqMeets(f,a,q.if)}
/* an answer that an earlier one rules out is not offered, and is dropped if it was already chosen */
const enqOff=(f,a,q,i)=>!!q.no?.[i]&&enqMeets(f,a,q.no[i]);
function enqTidy(f,a){const r={...a};for(const q of enqAll(f))if(q.no&&r[q.k]!=null)r[q.k]=Array.isArray(r[q.k])?r[q.k].filter(i=>!enqOff(f,r,q,i)):enqOff(f,r,q,r[q.k])?null:r[q.k];return r}
const enqCap=(a,q)=>{const n=q.cap?q.cap.reduce((t,k)=>t+(+a[k]||0),0):0;return n?{...q,max:Math.max(q.min||0,Math.min(q.max,n))}:q};
function enqSay(q,v,z){if(!enqHas(v))return"";
  if(q.t==="one")return q.o[v]?.[z]??"";if(q.t==="many")return v.filter(i=>q.o[i]).map(i=>q.o[i][z]).join(z?"、":", ");
  if(q.t==="date")return enqDay(v,z);if(q.t==="money")return enqGbp(+v);return String(v).trim()+(q.u?" "+(!z&&+v===1?enqOne(q.u[0]):q.u[z]):"")}
/* the price, line by line: null when this service is quoted, or when the answers so far do not fix one */
function enqPrice(k,a,z){const p=TFP[k],f=enqForm(k);if(!p||a[p.k]==null||!p.v[a[p.k]])return null;const[each,name]=p.v[a[p.k]],by=p.by&&enqAll(f).find(q=>q.k===p.by),n=by&&enqShown(f,a,by)?+a[p.by]||0:1;if(!n)return null;
  let t=n*each;const c=z?"：":": ",cap=s=>s[0].toUpperCase()+s.slice(1),L=[p.u?`${n} ${p.u[n>1?1:0][z]}${z?"，":", "}${name[z]}${c}${enqGbp(t)}`:`${cap(name[z])}${c}${enqGbp(t)}`];
  for(const[q,one,many,r]of p.add){const m=+a[q]||0;if(m>0&&r[a[p.k]]){L.push(`${m} ${(m>1?many:one)[z]}${c}${enqGbp(m*r[a[p.k]])}`);t+=m*r[a[p.k]]}}
  return{t:enqGbp(t),L}}
/* answered questions as [{title, rows: [label, value]}]. msg: for Tanks-Alot, so in English with the wording they need */
function enqSecs(k,a,z,msg){const f=enqForm(k);return f.g.map(g=>({title:msg?g.t[0].replace(/^Add more detail.*/,"More detail"):/optional/i.test(g.t[0])?z?"更多细节":"More detail":g.t[z],rows:g.q.filter(q=>enqShown(f,a,q)&&enqHas(a[q.k])).map(q=>[msg?q.m||q.l[0]:q.l[z],enqSay(q,a[q.k],msg?0:z)])})).filter(s=>s.rows.length)}
function enqSubject(k,a){const f=enqForm(k),all=enqAll(f);
  return f.s.replace(/\{(\w+)\}/g,(m,n)=>{const q=all.find(x=>x.k===n);return enqShown(f,a,q)?(q.t==="many"&&(a[n]||[]).length>2?enqSay(q,a[n].slice(0,2),0)+` and ${a[n].length-2} more`:enqSay({...q,u:null},a[n],0)).replace(q.t==="one"?/, £.*$/:/$^/,"").replace(/\s+/g," ").slice(0,70):""}).replace(/\s+,/g,",").replace(/(,\s*)+(?=,|$)/g,"").replace(/:\s*,/,":").replace(/\b1 (adult|driver|under 18)s\b/g,"1 $1").replace(/\b1 people\b/,"1 person").replace(/, needed by\s*$/,"").replace(/\s+/g," ").replace(/[:\s]+$/,"").trim().replace(/^(.{140}\S*)\s.*$/,"$1")}
/* the whole enquiry, grouped, as Tanks-Alot reads it */
function enqMailOf(k,a,d,veh){const pr=enqPrice(k,a,0),f=enqForm(k),note=(d.note[k]||"").trim(),miss=enqAll(f).filter(q=>enqShown(f,a,q)&&!enqHas(a[q.k])).map(q=>q.m||q.l[0]),S=[];
  S.push({title:"Customer",rows:[["Name",d.who.name.trim()],["Email",d.who.email.trim()],["Phone",d.who.phone.trim()]].filter(r=>r[1])});
  veh&&S.push({title:"Vehicle they were looking at",rows:[["Vehicle",veh]]});S.push(...enqSecs(k,a,0,!0));
  pr&&S.push({title:"Price shown to the customer",rows:[["Total, including VAT",pr.t],["Made up of",pr.L.join("; ")]]});
  note&&S.push({title:"Customer note",rows:[["Anything else",note]]});miss.length&&S.push({title:"Not answered",rows:[["Left blank",miss.join(", ")]]});
  return{subject:enqSubject(k,a),sections:S,text:S.map(s=>s.title.toUpperCase()+"\n"+s.rows.map(r=>r.join(": ")).join("\n")).join("\n\n")}}
const enqWa=t=>Hc+(t?(Hc.includes("?")?"&":"?")+"text="+encodeURIComponent(t):"");
/* Keep a focused field clear of the bars pinned to the top (navigation, way back) and to the bottom (send bar on phones). */
function enqReveal(el){const r=(el.closest(".enq-f,.enq-q")||el).getBoundingClientRect(),back=document.querySelector(".tf-back"),bar=document.querySelector(".enq-bar");
  const top=(back?back.getBoundingClientRect().bottom:64)+8,bot=(bar?bar.getBoundingClientRect().top:window.innerHeight)-8;
  const dy=r.top<top?r.top-top:r.bottom>bot?Math.min(r.bottom-bot,r.top-top):0;dy&&window.scrollBy({top:dy,behavior:"instant"})}

/* A tap on a one-answer chip brings the next open question up to the upper third of the screen. Never upwards, never for the keyboard,
   and the focus stays put, so no on-screen keyboard jumps out. The short wait lets a follow-up question appear first. */
let enqNextT=0,enqGlide=0;
function enqNext(el){clearTimeout(enqNextT);const y=window.scrollY;enqNextT=setTimeout(()=>{const f=el.closest("form");if(!f||Math.abs(window.scrollY-y)>40)return;
  const L=[...f.querySelectorAll("[data-n]")],open=n=>n.getClientRects().length&&(n.querySelector(".enq-chips")?!n.querySelector("[aria-pressed=true]"):![...n.querySelectorAll("input,textarea")].some(x=>x.value));
  const n=L.slice(L.indexOf(el.closest("[data-n]"))+1).find(open);if(!n)return;
  const dy=n.getBoundingClientRect().top-window.innerHeight*.32;if(dy<=8)return;if(tkStill()){window.scrollBy({top:dy,behavior:"instant"});return}
  /* our own glide, so that it stops the moment the visitor scrolls, or leaves the page */
  const y0=window.scrollY,t0=performance.now(),T=Math.min(700,320+dy*.5),my=++enqGlide,stop=()=>{enqGlide++},ev=["wheel","touchstart","pointerdown","keydown"];ev.forEach(k=>window.addEventListener(k,stop,{once:!0,passive:!0}));
  const go=t=>{const q=Math.min(1,Math.max(0,(t-t0)/T));if(my!==enqGlide||!f.isConnected||q>=1&&(window.scrollTo({top:y0+dy,behavior:"instant"}),!0)){ev.forEach(k=>window.removeEventListener(k,stop));return}
    window.scrollTo({top:y0+dy*(q<.5?4*q*q*q:1-Math.pow(2-2*q,3)/2),behavior:"instant"});requestAnimationFrame(go)};requestAnimationFrame(go)},140)}

/* ---------- chips that fill their row: the rows are evened out (no lone chip where two shorter rows would do), then stretched to the full width ---------- */
function EnqChips({t,children}){const r=b.useRef(null);
  b.useLayoutEffect(()=>{const n=r.current;if(!n)return;let w=0,live=!0;const fit=()=>{const W=n.clientWidth;if(!live||!W)return;w=W;const B=[...n.querySelectorAll("button")],K=[...n.querySelectorAll("i")];
      n.dataset.m="1";const q=B.map(x=>Math.min(W,Math.ceil(x.getBoundingClientRect().width)));delete n.dataset.m;
      const rows=c=>{const o=[];let s=0;q.forEach((x,i)=>{if(s&&s+8+x>c){o.push(i-1);s=x}else s+=(s?8:0)+x});return o};
      const R=rows(W).length;let lo=Math.max(...q),hi=W;while(hi-lo>1){const m=(lo+hi)/2;rows(m).length>R?lo=m:hi=m}const cut=rows(rows(lo).length<=R?lo:hi);K.forEach((x,i)=>x.toggleAttribute("data-on",cut.includes(i)))};
    fit();const ro=new ResizeObserver(()=>n.clientWidth!==w&&fit());ro.observe(n);document.fonts?.ready.then(fit);return()=>{live=!1;ro.disconnect()}},[t]);
  return u.jsx("div",{ref:r,className:"est-chips enq-chips",children:children.flatMap((c,i)=>i<children.length-1?[c,u.jsx("i",{"aria-hidden":"true"},"b"+i)]:[c])})}

/* ---------- a number: type it or step it. Empty until it is answered ---------- */
function EnqNum({id,q,v,label,desc,bad,on}){const e=Tt(),min=q.min??0,max=q.max??999,n=v===""||v==null?null:+v,set=x=>on(String(Math.max(min,Math.min(max,x))));
  return u.jsxs("div",{className:"enq-num",children:[u.jsxs("div",{className:"est-step enq-step",children:[
    u.jsx("button",{type:"button","aria-disabled":n==null||n<=min||void 0,onClick:()=>n!=null&&n>min&&set(n-1),"aria-label":e(`Fewer: ${label}`,`减少：${label}`),children:"−"}),
    u.jsx("input",{id,name:q.k,type:"text",inputMode:"numeric",autoComplete:"off",enterKeyHint:"done",value:v??"","aria-describedby":desc,"aria-invalid":bad||void 0,"aria-required":q.r?"true":void 0,onFocus:x=>x.target.select(),
      onChange:x=>on(x.target.value.replace(/\D/g,"").slice(0,4)),onBlur:()=>n!=null&&(n<min||n>max)&&set(n)}),
    u.jsx("button",{type:"button","aria-disabled":n!=null&&n>=max||void 0,onClick:()=>n==null?set(Math.max(min,1)):n<max&&set(n+1),"aria-label":e(`More: ${label}`,`增加：${label}`),children:"+"})]}),q.u&&u.jsx("span",{className:"enq-u",children:e(n===1?enqOne(q.u[0]):q.u[0],q.u[1])})]})}

/* ---------- the form ---------- */
const ENQ_WIDE=window.matchMedia("(min-width:768px) and (min-height:600px)");
function TfForm({k,vid,veh,page}){
  const e=Tt(),z=aa()?1:0,[,go]=h0(),f=enqForm(k),d=b.useSyncExternalStore(enqSub,()=>tkEnq),st=b.useSyncExternalStore(enqSub,()=>tkSend[k]||""),setD=enqSet,[err,setErr]=b.useState({}),[wide,setWide]=b.useState(()=>ENQ_WIDE.matches),[near,setNear]=b.useState(!page);
  const sending=st==="busy"||st==="again",failed=st==="fail"||st==="again",[say,setSay]=b.useState("");   /* on a retry the failure message stays while it goes */
  const form=b.useRef(null),bar=b.useRef(null),sum=b.useRef(null),a=b.useMemo(()=>enqTidy(f,d.a[k]||{}),[f,d.a[k]]);
  b.useEffect(()=>{if(st==="sent"){enqMark(k,"");go("/enquire/sent")}},[st,k]);
  b.useEffect(()=>{const g=()=>setWide(ENQ_WIDE.matches);ENQ_WIDE.addEventListener("change",g);return()=>ENQ_WIDE.removeEventListener("change",g)},[]);
  /* on a service page the send bar waits until the form is on screen; before that the bar leads down to the form */
  b.useEffect(()=>{if(!page||!form.current)return;const io=new IntersectionObserver(x=>setNear(x[x.length-1].isIntersecting),{rootMargin:"0px 0px -35% 0px"});io.observe(form.current);return()=>io.disconnect()},[page,k]);
  /* phones: tell the page how tall the bar is, so nothing ends up behind it (enquire.css reads data-enq and --enq-bar) */
  b.useLayoutEffect(()=>{const R=document.documentElement,n=bar.current;R.setAttribute("data-enq",n?"bar":"1");if(!n)return()=>R.removeAttribute("data-enq");
    const fit=()=>R.style.setProperty("--enq-bar",Math.ceil(n.getBoundingClientRect().height)+"px"),ro=new ResizeObserver(fit);fit();ro.observe(n);
    return()=>{ro.disconnect();R.style.removeProperty("--enq-bar");R.removeAttribute("data-enq")}},[wide]);
  const today=enqIso(new Date),last=today.replace(/^\d+/,y=>+y+5),inr=(q,v)=>q.t==="date"?/^\d{4}-\d\d-\d\d$/.test(v)&&v>=today&&v<=last:q.t==="number"||q.t==="money"?+v>=(q.min??0)&&+v<=(q.max??1/0):!0,okv=q=>{const v=a[q.k];return!enqHas(v)?!q.r:inr(q,v)};
  const vis=enqAll(f).filter(q=>enqShown(f,a,q)).map(q=>enqCap(a,q)),good={name:v=>v.trim().length>=2,email:v=>ENQ_MAIL.test(v.trim())};
  const need=[...vis.filter(q=>!okv(q)).map(q=>["q:"+q.k,e(...q.l)]),...(good.name(d.who.name)?[]:[["w:name",e("Name","姓名")]]),...(good.email(d.who.email)?[]:[["w:email",e("Email","邮箱")]])];
  const pr=enqPrice(k,a,z);
  const clear=n=>setErr(o=>o[n]?{...o,[n]:!1}:o),put=(q,v)=>{setD(p=>({...p,a:{...p.a,[k]:{...p.a[k],[q.k]:v}}}));clear("q:"+q.k)};
  const who=(n,v)=>{setD(p=>({...p,who:{...p.who,[n]:v}}));good[n]?.(v)&&clear("w:"+n)};
  const submit=ev=>{ev?.preventDefault?.();if(sending)return;
    if(need.length){setErr(Object.fromEntries(need.map(n=>[n[0],!0])));setSay(e(`${need.length} still needed. First: ${need[0][1]}`,`还差 ${need.length} 项。第一项：${need[0][1]}`));const box=form.current?.querySelector(`[data-n="${need[0][0]}"]`),t=box?.querySelector("input,textarea,button:not(:disabled)");box?.closest("details")?.setAttribute("open","");t?.focus({preventScroll:!0});box&&enqReveal(box);return}
    const x=enqMailOf(k,a,d,veh),dt=vis.find(q=>q.t==="date"&&a[q.k]),ev2=k==="stag-hen"&&a.party===1?"hen_do":ENQ_EV[k]||"other";setSay("");
    enqPost(k,{vehicleId:vid||void 0,customerName:d.who.name.trim(),customerEmail:d.who.email.trim(),customerPhone:d.who.phone.trim()||void 0,eventType:Kt[ev2]??Kt.other,preferredDate:dt?a[dt.k]:void 0,subject:x.subject,sections:x.sections,message:x.text,source:k==="vouchers"?"voucher":"website",lang:z?"zh":"en"},{k,a,who:d.who,note:d.note[k]||"",veh})};
  /* Return key: name -> email -> phone -> send. In any other one-line field it just puts the keyboard away. */
  const keys=ev=>{const t=ev.target;if(ev.key!=="Enter"||ev.nativeEvent.isComposing||ev.keyCode===229||!(t instanceof HTMLInputElement))return;ev.preventDefault();
    const nx={customerName:"customerEmail",customerEmail:"customerPhone"}[t.name];nx?form.current?.querySelector(`[name=${nx}]`)?.focus():t.name==="customerPhone"?submit():t.type!=="date"&&t.type!=="time"&&window.matchMedia("(pointer:coarse)").matches&&t.blur()};
  const seen=ev=>{const t=ev.target;t instanceof HTMLElement&&t.matches("input,textarea")&&requestAnimationFrame(()=>t.isConnected&&enqReveal(t))};
  const opt=e("optional","选填"),oops=(id,t)=>u.jsx("p",{id:id+"-e",className:"enq-err",children:t});

  const ask=q0=>{if(!enqShown(f,a,q0))return null;const q=enqCap(a,q0);const id=`enq-${k}-${q.k}`,L=e(...q.l),v=a[q.k],bad=!!err["q:"+q.k]&&!okv(q)||q.t==="date"&&enqHas(v)&&!inr(q,v),desc=[q.h&&id+"-h",bad&&id+"-e"].filter(Boolean).join(" ")||void 0;
    const chip=q.t==="one"||q.t==="many",label=[L,q.r?chip&&u.jsx("span",{className:"sr-only",children:e(", required","，必填")},"r"):u.jsx("small",{children:opt},"o"),q.t==="many"&&u.jsx("small",{children:e("choose any","可多选")},"m")],help=q.h&&u.jsx("p",{id:id+"-h",className:"enq-hint",children:tfNb(e(...q.h))});
    const why=bad&&oops(id,q.t==="date"&&enqHas(v)?v<today?e("Pick a date from today on","请选择今天或之后的日期"):e("Check the year","请检查年份"):enqHas(v)&&q.max!=null&&+v>q.max?e(`Up to ${q.max}`,`最多 ${q.max}`):enqHas(v)&&q.min!=null?e(`From ${q.t==="money"?enqGbp(q.min):q.min}`,`最少 ${q.t==="money"?enqGbp(q.min):q.min}`):q.t==="one"?e("Choose one","请选择一项"):q.t==="many"?e("Choose at least one","请至少选择一项"):e("Fill this in","请填写此项"));
    const cls=(chip?"enq-q":"enq-f")+(q.if?" enq-sub":"");
    if(chip)return u.jsxs("div",{className:cls,role:"group","data-n":"q:"+q.k,"aria-labelledby":id+"-l","aria-describedby":desc,children:[u.jsx("p",{id:id+"-l",className:"enq-l",children:label}),help,
      u.jsx(EnqChips,{t:q.o.filter((o,i)=>!enqOff(f,a,q,i)).map(o=>e(...o)).join("|"),children:q.o.map((o,i)=>{if(enqOff(f,a,q,i))return null;const on=q.t==="many"?(v||[]).includes(i):v===i;   /* a second tap on a chosen chip clears it */
        return u.jsx("button",{type:"button","aria-pressed":on,onClick:c=>{q.t==="one"&&!on&&c.detail&&enqNext(c.currentTarget);put(q,q.t==="many"?on?v.filter(x=>x!==i):q.x1?.includes(i)?[i]:[...(v||[]).filter(x=>!q.x1?.includes(x)),i].sort((x,y)=>x-y):on?null:i)},children:e(...o)},i)}).filter(Boolean)}),why]},q.k);
    const at={id,name:q.k,value:v||"","aria-describedby":desc,"aria-invalid":bad||void 0,"aria-required":q.r?"true":void 0,autoComplete:"off",onChange:x=>put(q,x.target.value)},eg=q.x?e("e.g. ","例如：")+e(...q.x):void 0;
    const box=q.t==="number"?u.jsx(EnqNum,{id,q,v,label:L,desc,bad,on:n=>put(q,n)}):q.t==="area"?u.jsx("textarea",{...at,rows:3,maxLength:1500,placeholder:eg}):q.t==="date"||q.t==="time"?u.jsx("input",{...at,type:q.t,min:q.t==="date"?today:void 0,max:q.t==="date"?last:void 0,"data-empty":v?void 0:"1","data-ph":q.t==="date"?e("Pick a date","选择日期"):e("Pick a time","选择时间"),className:"enq-day"})
      :q.t==="money"?u.jsxs("div",{className:"enq-money",children:[u.jsx("span",{"aria-hidden":"true",children:"£"}),u.jsx("input",{...at,type:"text",inputMode:"numeric",onChange:x=>put(q,x.target.value.replace(/\D/g,"").slice(0,9))})]}):u.jsx("input",{...at,type:"text",maxLength:200,enterKeyHint:"done",placeholder:eg});
    return u.jsxs("div",{className:cls,"data-n":"q:"+q.k,children:[u.jsx("label",{htmlFor:id,className:"enq-l",children:label}),help,box,why]},q.k)};
  const me=(n,nm,label,more,note)=>{const bad=!!err["w:"+n],id="enq-"+n;return u.jsxs("div",{className:"enq-f","data-n":"w:"+n,children:[u.jsxs("label",{htmlFor:id,className:"enq-l",children:[label,note&&u.jsx("small",{children:note})]}),
    u.jsx("input",{id,name:nm,value:d.who[n],onChange:x=>who(n,x.target.value),onBlur:good[n]&&(()=>d.who[n].trim()&&!good[n](d.who[n])&&setErr(o=>({...o,["w:"+n]:!0}))),"aria-invalid":bad?"true":void 0,"aria-describedby":bad?id+"-e":void 0,...more}),
    bad&&oops(id,n==="name"?e("Name is required","请填写姓名"):e("A valid email is required","请填写有效的邮箱"))]},n)};
  const block=g=>{const q=g.q.map(ask),n=q.filter(Boolean).length;if(!n)return null;const more=/optional/i.test(g.t[0]);
    return more?u.jsxs("details",{className:"enq-block enq-more",children:[u.jsxs("summary",{children:[u.jsx(TfIco,{d:"plus",s:16}),e("Add more detail","补充更多细节"),u.jsx("small",{children:opt})]}),u.jsx("div",{className:"enq-block",children:q})]},g.t[0])
      :u.jsxs("div",{className:"enq-block enq-part",children:[u.jsx("h2",{className:"tf-h3",children:e(...g.t)}),q]},g.t[0])};

  const x=enqMailOf(k,a,d,veh),left=need.length,live=left?e(`${left} to go. Next: ${need[0][1]}`,`还差 ${left} 项。下一项：${need[0][1]}`):e("Ready to send","可以发送了");
  const mail="mailto:"+LEGAL_TA_MAIL+"?subject="+encodeURIComponent(x.subject)+"&body="+encodeURIComponent("Introduced by Tanks For That\n\n"+x.text);
  const cost=u.jsx("div",{className:"enq-price","aria-live":"polite",children:pr&&u.jsxs(b.Fragment,{children:[u.jsxs("p",{children:[u.jsx("span",{children:e("Price, including VAT","价格，含增值税")}),u.jsx("b",{children:pr.t})]}),wide&&u.jsx("ul",{children:pr.L.map(l=>u.jsx("li",{children:l},l))})]})});
  const send=u.jsxs("div",{className:"enq-send",children:[
    failed&&u.jsxs("div",{className:"enq-fail",role:"alert",children:[u.jsx("p",{children:TF_WHATSAPP?e("That did not send. Try again, or send it on WhatsApp","没有发送成功。请重试，或用 WhatsApp 发送"):e("That did not send. Try again, or email it to Tanks-Alot","没有发送成功。请重试，或用邮件发给 Tanks-Alot")}),
      u.jsx("div",{children:TF_WHATSAPP?u.jsxs("a",{href:enqWa(x.text),target:"_blank",rel:"noopener noreferrer",className:"enq-quiet","aria-label":e("Send it on WhatsApp","用 WhatsApp 发送"),children:[u.jsx(Mh,{className:"h-4 w-4"}),"WhatsApp"]})
        :u.jsxs(b.Fragment,{children:[u.jsxs("a",{href:mail,className:"enq-quiet",children:[u.jsx(yj,{className:"h-4 w-4"}),e("Email it","用邮件发送")]}),u.jsxs("a",{href:Ec,className:"enq-quiet",children:[u.jsx(Sc,{className:"h-4 w-4"}),zh()]})]})})]}),
    cost,!(failed&&!left)&&u.jsx("p",{className:"enq-live",children:live}),u.jsx("p",{className:"sr-only",role:"status",children:say}),
    u.jsx("button",{type:"submit",className:"tf-btn enq-go"+(left||sending?"":" enq-ready"),"aria-busy":sending?"true":void 0,children:sending?e("Sending","发送中"):failed?e("Try again","重试"):k==="vouchers"?e("Request voucher","订购礼品券"):e("Send enquiry","发送咨询")})]});
  const notice=u.jsxs("p",{className:"enq-note",children:[tfNb(e("An enquiry, not a booking. It goes to Tanks-Alot as one email, and they reply to you directly.","这是咨询，不是预订。内容会以一封邮件发给 Tanks-Alot，由他们直接回复你。"))," ",u.jsx("a",{href:"/privacy",children:e("Privacy notice","隐私声明")})]});
  const S=enqSecs(k,a,z,!1);
  /* the panel beside the form follows along: the row that just changed is scrolled into view inside it */
  const was=b.useRef(null);b.useEffect(()=>{const n=sum.current,now=JSON.stringify(a);if(!n){was.current=null;return}
    const rows=[...n.querySelectorAll(".enq-rows>div")],txt=rows.map(r=>r.textContent),old=was.current;was.current=txt;if(!old)return;const r=rows.find(x=>!old.includes(x.textContent));if(!r)return;
    const p=n.getBoundingClientRect(),c=r.getBoundingClientRect();if(c.top<p.top||c.bottom>p.bottom-24)n.scrollTop+=c.top-p.top-p.height/2},[a]);
  b.useEffect(()=>{const n=sum.current;if(!n)return;const f=()=>n.toggleAttribute("data-more",n.scrollHeight-n.scrollTop-n.clientHeight>8);f();n.addEventListener("scroll",f,{passive:!0});const ro=new ResizeObserver(f);ro.observe(n);return()=>{n.removeEventListener("scroll",f);ro.disconnect()}});

  return u.jsxs("form",{ref:form,id:"form",className:"enq-grid",noValidate:!0,onSubmit:submit,onKeyDown:keys,onFocus:seen,"aria-label":e(...f.n),children:[
    u.jsxs("div",{className:"enq-main",children:[
      veh&&u.jsx("div",{className:"enq-svc",children:u.jsxs("div",{children:[u.jsx("span",{className:"tf-label",children:e("Vehicle","车辆")}),u.jsx("strong",{children:veh})]})}),
      f.g.map(block),
      u.jsxs("div",{className:"enq-block enq-part",children:[u.jsx("h2",{className:"tf-h3",children:e("Your details","你的信息")}),u.jsxs("div",{className:"enq-two",children:[
        me("name","customerName",e("Name","姓名"),{type:"text",autoComplete:"name",autoCapitalize:"words",enterKeyHint:"next",maxLength:120,"aria-required":"true"}),
        me("email","customerEmail",e("Email","邮箱"),{type:"email",autoComplete:"email",inputMode:"email",autoCapitalize:"none",spellCheck:!1,enterKeyHint:"next",maxLength:200,"aria-required":"true"}),
        me("phone","customerPhone",e("Phone","电话"),{type:"tel",autoComplete:"tel",inputMode:"tel",enterKeyHint:"send",maxLength:40},e("optional, for a quicker reply","选填，方便更快回复"))]}),
        k!=="other"&&u.jsxs("div",{className:"enq-f",children:[u.jsxs("label",{htmlFor:"enq-note",className:"enq-l",children:[e("Anything else","其他说明"),u.jsx("small",{children:opt})]}),u.jsx("textarea",{id:"enq-note",name:"note",rows:3,maxLength:1500,value:d.note[k]||"",onChange:v=>setD(p=>({...p,note:{...p.note,[k]:v.target.value}}))})]})]}),
      !wide&&notice,
      !wide&&u.jsx("div",{ref:bar,className:"enq-bar",children:near?send:u.jsx("a",{href:"#form",className:"tf-btn enq-go",children:k==="vouchers"?e("Request a voucher","订购礼品券"):e("Start your enquiry","开始咨询")})})]}),
    wide&&u.jsx("aside",{className:"enq-sum","aria-label":e("Your enquiry","你的咨询"),children:u.jsxs(b.Fragment,{children:[
      u.jsxs("div",{ref:sum,className:"enq-sum-in",tabIndex:0,role:"group","aria-label":e("What Tanks-Alot will get","发给 Tanks-Alot 的内容"),children:[u.jsx("p",{className:"tf-label",children:e("What Tanks-Alot will get","发给 Tanks-Alot 的内容")}),u.jsx("p",{className:"enq-sum-t",children:e(...f.n)}),
        S.length?S.map(s=>u.jsxs("div",{children:[u.jsx("p",{className:"enq-sum-h",children:s.title}),u.jsx("dl",{className:"enq-rows",children:s.rows.map(([n,v])=>u.jsxs("div",{children:[u.jsx("dt",{children:n}),u.jsx("dd",{children:v})]},n))})]},s.title)):u.jsx("p",{className:"enq-hint",children:e("Your answers appear here as you go.","你的回答会显示在这里。")})]}),
      send,notice]})})]})}

/* a new page starts at its top, and says its name to a screen reader */
function enqTop(k){b.useEffect(()=>{window.scrollTo({top:0,behavior:"instant"});tfFocus(document.querySelector("main h1"))},[k])}
/* ---------- /enquire: the picker, or one service's form ---------- */
/* the single vehicles have no page of their own, so their form opens with a picture */
const TF_PIC={abbot:1,fv432:1,stormer:1,tiger:1,"fury-sherman":1,kettenkrad:1};
function TfEnquire(){const e=Tt(),qs=F2(),vid=parseInt(Uo().vehicleId)||0,{data:v}=rS(vid,{query:{enabled:!!vid,queryKey:Mm(vid)}}),asked=new URLSearchParams(qs).get("service"),f=enqForm(asked),veh=v&&typeof v.name==="string"?v.name:"";
  enqTop(asked);
  if(!f)return u.jsx("div",{className:"enq",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx(mi,{title:e("Get a quote","获取报价"),description:e("Pick what you are after and answer a few questions. Tanks-Alot replies with your quote.","选择你想要的项目并回答几个问题，Tanks-Alot 会回复报价。")}),
    u.jsxs("header",{className:"enq-head",children:[u.jsx("h1",{className:"tf-h2 enq-h",children:e("What are you after?","想选哪个项目？")}),u.jsx("p",{className:"tf-lede",children:tfNb(veh?e(`Pick one, and we'll note that you were looking at the ${veh}.`,`选择一项，我们会注明你在看 ${veh}。`):e("Choose what you want to do, answer a few quick questions, then press Send enquiry.","先选择你想要的项目，再回答几个简单问题，最后点“发送咨询”。"))})]}),u.jsx(TfPick,{vid,H:"h2"})]})});
  return u.jsx("div",{className:"enq",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx(mi,{title:e(...f.n)+e(": get a quote","：获取报价"),description:e(...f.p)}),
    u.jsxs("header",{className:"enq-head",children:[u.jsx("a",{href:vid?"/enquire/"+vid:"/enquire",className:"tf-link enq-chg",children:e("Pick something else","重新选择")}),u.jsx("h1",{className:"tf-h2 enq-h",children:e(...f.n)}),u.jsx("p",{className:"tf-lede",children:tfNb(e(...f.p))})]}),
    TF_PIC[asked]&&u.jsx("div",{className:"enq-pic",children:asked==="tiger"?u.jsx(TfClip,{src:"tiger",w:960,h:540,label:e("The Tiger replica reversing across the muddy yard at Tanks-Alot","虎式坦克复制品在 Tanks-Alot 泥泞的场地里倒车")}):asked==="fv432"&&!tkStill()?u.jsx(TfClip,{}):u.jsx("img",{src:$r("./images/"+TFT[asked][0]),alt:e(...TFF[asked].n),decoding:"async"})}),
    f.fx.length>0&&u.jsxs("details",{className:"enq-know",children:[u.jsxs("summary",{children:[u.jsx(TfIco,{d:"plus",s:16}),e("Good to know first","先了解一下")]}),u.jsx("ul",{className:"svc-fx",children:f.fx.map(x=>u.jsx("li",{children:tfNb(e(...x))},x[0]))})]}),
    u.jsx(TfForm,{k:asked,vid,veh},asked)]})})}

/* ---------- parts of a service page ---------- */
function TfSteps({k}){const e=Tt(),f=TFF[k];return u.jsx("ol",{className:"svc-steps",tabIndex:0,"aria-label":e("How it works, step by step","流程步骤"),children:f.st.map(([t,p,i],n)=>u.jsxs("li",{children:[i&&u.jsx("img",{src:$r("./images/"+i),alt:"",loading:"lazy",decoding:"async"}),u.jsxs("div",{children:[u.jsx("span",{className:"tf-label",children:String(n+1)}),u.jsx("h3",{className:"tf-h3",children:e(...t)}),u.jsx("p",{children:tfNb(e(...p))})]})]},t[0]))})}
function TfAsk({k}){const e=Tt(),f=TFF[k];return u.jsx("section",{className:"tf-sec svc-form",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx(TfHead,{k:e(...f.n),t:k==="vouchers"?e("Order a voucher","订购礼品券"):e("Tell Tanks-Alot what you need","告诉 Tanks-Alot 你的需求"),children:e("Only the questions that matter for this. It goes to them as one email, and they reply to you.","只问与此相关的问题。内容会以一封邮件发给他们，由他们回复你。")}),u.jsx(TfForm,{k,page:!0},k)]})})}
/* the FV432 swinging away through the mud: four seconds, silent, once, then it rests on its last frame. edited/drive.mp4 is cut so that no passenger can be recognised */
function TfClip({src="drive",w=1280,h=800,label}){const e=Tt(),r=b.useRef(null);b.useEffect(()=>{const v=r.current;v.muted=!0;v.play?.().catch(()=>{})},[]);
  return u.jsx("video",{ref:r,src:`./images/${src}.mp4`,poster:`./images/${src}.webp`,muted:!0,playsInline:!0,preload:"auto",width:w,height:h,"aria-label":label||e("An FV432 armoured carrier driving away through the mud","一辆 FV432 装甲运兵车在泥地里驶离")})}
/* the service pages that open with a clip. yard_photos.py cuts the last two */
const TF_TOPCLIP={driving:()=>({}),"tank-tours":e=>({src:"tour",w:960,h:540,label:e("A low drone flight along the track, past an Abbot","无人机沿车道低空飞过一辆阿伯特自行火炮")}),"team-building":e=>({src:"gvozdika-drive",w:960,h:540,label:e("Two Gvozdikas driving off across the field","两辆 2S1“康乃馨”自行榴弹炮驶过田野")})};
/* common questions for the pages the bundle has none for. Facts: Tanks-Alot's own pages and forms.json */
const TF_QA={"london":[["What do I get for £3,000?","£3,000 包含什么？","A sightseeing tour for two of about an hour and a half, riding in the turret. The price is for both of you and includes VAT.","双人观光，约一个半小时，坐在炮塔里游览。这是两个人的总价，含增值税。"],["Where does the tour start?","从哪里出发？","Tanks-Alot can pick you up from your hotel. Put where you are staying in the form.","Tanks-Alot 可以到酒店接你。请在表单里填写你的住处。"],["What times can we go?","有哪些时段？","11:30, 1:15, 3:00, 4:45 or 6:15. You can choose one in the form, or say any of them will do.","11:30、13:15、15:00、16:45 或 18:15。可以在表单里选一个，也可以选任意时段。"],["Is the tour in the Tank Limo?","观光坐的是坦克礼车吗？","Check with Tanks-Alot. Their tour page says two people in the turret and does not name the vehicle. If you want the Tank Limo, ask for a trip planned around you.","请向 Tanks-Alot 确认。他们的页面只写明两人坐在炮塔里，没有说明车型。如果想坐坦克礼车，请选择定制行程。"],["Can more than two of us go?","可以超过两个人吗？","Yes, on a trip planned around you. The Tank Limo and the FV432 seat up to 10 each, and Tanks-Alot quotes for the trip.","可以，选择定制行程即可。坦克礼车和 FV432 各可坐 10 人，由 Tanks-Alot 报价。"],["Can I drive it?","我可以自己开吗？","Not in London. Tanks-Alot's own driver is always at the controls on public roads. To drive one yourself, book a single drive at Helmdon.","在伦敦不行。公共道路上始终由 Tanks-Alot 的驾驶员驾驶。想亲自开，可以预订 Helmdon 的单次驾驶。"]],
 "tiger":[["Is it a real Tiger?","是真的虎式坦克吗？","No, it is a replica of the Tiger I. The originals were built between August 1942 and August 1944, and only 1,347 were made.","不是，这是虎式坦克的复制品。原车在 1942 年 8 月至 1944 年 8 月间生产，总共只有 1,347 辆。"],["What do I get for £500?","£500 包含什么？","One drive in the Tiger replica, with an instructor, on private land at Spring Farm, Helmdon. The price includes VAT.","在 Helmdon 的 Spring Farm 私人场地，由教练陪同驾驶一次虎式坦克复制品。价格含增值税。"],["How long is a drive?","一次驾驶多长时间？","There is no set time published. Ask in the note on the form and Tanks-Alot will tell you before you book.","目前没有公布固定时长。请在表单备注里询问，Tanks-Alot 会在预订前告诉你。"],["How old do I have to be, and do I need a licence?","需要多大年龄？要驾照吗？","You must be 16 or over, and under 18s need a parent's consent. You do not need a licence, because you drive on private land with an instructor.","须年满 16 岁，未满 18 岁需家长同意。因为是在私人场地由教练陪同驾驶，所以不需要驾照。"],["Can I hire it for a film, a shoot or an event?","可以租去拍影视、拍照或办活动吗？","Yes. Choose film, photo or event in the form. Tanks-Alot quotes for each job.","可以。在表单里选择影视、拍照或活动，Tanks-Alot 会按每次的具体需求单独报价。"],["Can I buy it?","可以买下来吗？","No. Tanks-Alot lists it for hire only. Other vehicles are for sale.","不可以，这辆车只租不卖。Tanks-Alot 另有其他车辆在售。"]],
 "fury-sherman":[["Was it really in Fury?","它真的出现在《狂怒》里吗？","Yes. It was a stunt tank on the 2014 film, and Tanks-Alot lists it as the Stunt Sherman, ex Fury film.","是的。它是 2014 年这部电影的特技坦克，Tanks-Alot 的车辆名单上写的是“特技谢尔曼，曾用于电影《狂怒》”。"],["Is it the same as a wartime Sherman?","它和战时的谢尔曼一样吗？","No. It weighs about 12 tonnes and has a turbo diesel engine. A wartime Sherman weighed 30 tonnes or more.","不一样。它重约 12 吨，装有涡轮增压柴油机。战时的谢尔曼重 30 吨以上。"],["What do I get for £350?","£350 包含什么？","One drive in the Sherman from Fury, with an instructor, on private land at Spring Farm, Helmdon. The price includes VAT.","在 Helmdon 的 Spring Farm 私人场地，由教练陪同驾驶一次《狂怒》里的谢尔曼。价格含增值税。"],["How long is a drive?","一次驾驶多长时间？","There is no set time published. Ask in the note on the form and Tanks-Alot will tell you before you book.","目前没有公布固定时长。请在表单备注里询问，Tanks-Alot 会在预订前告诉你。"],["How old do I have to be, and do I need a licence?","需要多大年龄？要驾照吗？","You must be 16 or over, and under 18s need a parent's consent. You do not need a licence, because you drive on private land with an instructor.","须年满 16 岁，未满 18 岁需家长同意。因为是在私人场地由教练陪同驾驶，所以不需要驾照。"],["Can I hire it for a film, a shoot or an event?","可以租去拍影视、拍照或办活动吗？","Yes. Choose film, photo or event in the form. Tanks-Alot quotes for each job.","可以。在表单里选择影视、拍照或活动，Tanks-Alot 会按每次的具体需求单独报价。"]],
 "abbot":[["Is the Abbot a tank?","阿伯特算坦克吗？","Not strictly. It is a self-propelled gun: a 105 mm gun in a turret, on tracks. The Royal Artillery used it from 1965 to 1995.","严格来说不算。它是自行火炮：履带底盘，炮塔里装一门 105 毫米火炮，1965 至 1995 年在英国皇家炮兵服役。"],["What do I get for £275?","£275 包含什么？","One drive in the Abbot, with an instructor, on private land at Spring Farm, Helmdon. The price includes VAT.","在 Helmdon 的 Spring Farm 私人场地，由教练陪同驾驶一次阿伯特。价格含增值税。"],["How long is a drive?","一次驾驶多长时间？","There is no set time published. Ask in the note on the form and Tanks-Alot will tell you before you book.","目前没有公布固定时长。请在表单备注里询问，Tanks-Alot 会在预订前告诉你。"],["How old do I have to be, and do I need a licence?","需要多大年龄？要驾照吗？","You must be 16 or over, and under 18s need a parent's consent. You do not need a licence, because you drive on private land with an instructor.","须年满 16 岁，未满 18 岁需家长同意。因为是在私人场地由教练陪同驾驶，所以不需要驾照。"],["Does the gun still fire?","火炮还能开火吗？","No. The weapons on the vehicles you drive are deactivated. For filming, you can ask about smoke and blank firing in the form.","不能。你驾驶的车辆，武器均已失效处理。如需拍摄，可在表单里询问烟雾和空包弹效果。"],["Can I hire it for a film, a shoot or an event?","可以租去拍影视、拍照或办活动吗？","Yes. Choose film, photo or event in the form. Tanks-Alot quotes for each job.","可以。在表单里选择影视、拍照或活动，Tanks-Alot 会按每次的具体需求单独报价。"]],
 "fv432":[["What is an FV432?","FV432 是什么车？","A tracked armoured carrier that the British Army has used since the 1960s to move troops. It has a Rolls-Royce engine.","一种履带式装甲运兵车，英国陆军自 1960 年代起用它运送士兵，装有罗尔斯·罗伊斯发动机。"],["Is it hard to drive?","难开吗？","Tanks-Alot calls it child's play to drive, and an instructor is with you.","Tanks-Alot 说它开起来轻而易举，而且有教练陪同。"],["What do I get for £260?","£260 包含什么？","One drive in the FV432, with an instructor, on private land at Spring Farm, Helmdon. The price includes VAT.","在 Helmdon 的 Spring Farm 私人场地，由教练陪同驾驶一次 FV432。价格含增值税。"],["How long is a drive?","一次驾驶多长时间？","There is no set time published. Ask in the note on the form and Tanks-Alot will tell you before you book.","目前没有公布固定时长。请在表单备注里询问，Tanks-Alot 会在预订前告诉你。"],["How old do I have to be, and do I need a licence?","需要多大年龄？要驾照吗？","You must be 16 or over, and under 18s need a parent's consent. You do not need a licence, because you drive on private land with an instructor.","须年满 16 岁，未满 18 岁需家长同意。因为是在私人场地由教练陪同驾驶，所以不需要驾照。"],["Can I hire it for a film, a shoot or an event?","可以租去拍影视、拍照或办活动吗？","Yes. Choose film, photo or event in the form. Tanks-Alot quotes for each job.","可以。在表单里选择影视、拍照或活动，Tanks-Alot 会按每次的具体需求单独报价。"]],
 "stormer":[["What is a Stormer?","风暴者（Stormer）是什么车？","A British tracked vehicle by Alvis, a larger development of the family that includes the Scorpion and Scimitar. The British Army fitted it with Starstreak air defence missiles.","英国阿尔维斯公司的履带车辆，由“蝎”式和“弯刀”所属的车族放大发展而来。英国陆军为它配备了“星光”防空导弹。"],["What do I get for £260?","£260 包含什么？","One drive in the Stormer, with an instructor, on private land at Spring Farm, Helmdon. The price includes VAT.","在 Helmdon 的 Spring Farm 私人场地，由教练陪同驾驶一次风暴者。价格含增值税。"],["How long is a drive?","一次驾驶多长时间？","There is no set time published. Ask in the note on the form and Tanks-Alot will tell you before you book.","目前没有公布固定时长。请在表单备注里询问，Tanks-Alot 会在预订前告诉你。"],["How old do I have to be, and do I need a licence?","需要多大年龄？要驾照吗？","You must be 16 or over, and under 18s need a parent's consent. You do not need a licence, because you drive on private land with an instructor.","须年满 16 岁，未满 18 岁需家长同意。因为是在私人场地由教练陪同驾驶，所以不需要驾照。"],["Can I hire it for a film, a shoot or an event?","可以租去拍影视、拍照或办活动吗？","Yes. Choose film, photo or event in the form. Tanks-Alot quotes for each job.","可以。在表单里选择影视、拍照或活动，Tanks-Alot 会按每次的具体需求单独报价。"]],
 "kettenkrad":[["Is it an original?","是原装车辆吗？","Yes. It is an original with light refurbishment, and it is fully running.","是的，原装车辆，经过轻度翻新，可正常行驶。"],["How many can ride?","可以坐几个人？","Two passengers at a time, plus the driver. The passenger seats face backwards.","每次两名乘客，另加驾驶员。乘客座位朝后。"],["Can children ride?","孩子可以坐吗？","Tell Tanks-Alot the youngest passenger's age in the form. They will tell you if under 7s can ride.","请在表单里填写最小乘客的年龄，Tanks-Alot 会告诉你未满 7 岁能否乘坐。"],["What does it cost?","多少钱？","Tanks-Alot quotes for rides, drives and film hire. Prices include VAT.","乘坐、驾驶和影视租用均由 Tanks-Alot 报价。价格含增值税。"],["Can it go on the road, or come to us?","可以上路或开到我们那里吗？","Rides and drives are at Helmdon only. It leaves the site only for film or TV hire.","乘坐和驾驶只在 Helmdon 场地内进行。只有影视租用才会离开场地。"]],
 "vouchers":[["Do vouchers run out?","礼品券会过期吗？","No. Vouchers bought from Tanks-Alot do not run out.","不会。从 Tanks-Alot 购买的礼品券不会过期。"],["Can someone else use it?","可以换别人使用吗？","Yes. The driver can be changed free up to 48 hours before.","可以。提前 48 小时以上可免费更换驾驶者。"],["Can the date be moved?","可以改日期吗？","Yes. Moving a booked date costs £10, or £100 inside 14 days.","可以。更改已订日期收费 £10，距活动不足 14 天则收费 £100。"],["How old does the driver have to be?","驾驶者需要多大年龄？","16 or over on the day, with a parent's consent under 18. If they are too young, give a set amount or wait.","体验当天须年满 16 岁，未满 18 岁需家长同意。如果年龄不够，可以改送固定金额的礼品券，或等对方年满 16 岁再送。"]]};
/* the general service page (/services/:slug) and the voucher page (/vouchers): a photo, the steps, the fixed facts, the form, the questions */
function TfService({slug}){const e=Tt(),z=aa(),L=$o(),at=Uo().slug,k=slug||at,s=L.find(p=>p.slug===k),f=TFF[k];
  enqTop(k);
  if(!TF_SLUGS.includes(k))return u.jsx(jm,{});
  const o=s||k!=="vouchers"&&{navTitle:e(...f.n),eyebrow:e(...TF_GROUPS.find(g=>g[1].includes(k))[0]),title:e(...f.n),accent:"",heroImage:"./images/"+TFT[k][0],priceFrom:TFT[k][1]?e(...TFT[k][1]):"",priceUnit:"",metaDescription:e(...f.p),faqs:[]}||{navTitle:e("Gift vouchers","礼品券"),eyebrow:e("Gift vouchers","礼品券"),title:e("Give someone","送人一份"),accent:e("a tank day","坦克体验"),heroImage:Fe.tankCrushingCar,priceFrom:e("From £369","£369 起"),priceUnit:"",metaDescription:e("Gift vouchers for tank driving and car crushing, sold by Tanks-Alot. Printed or by email.","坦克驾驶与碾车礼品券，由 Tanks-Alot 销售，有纸质券，也有通过邮件发送的电子券。"),faqs:[]};
  const i=TF_SLUGS.indexOf(k),nn=TF_SLUGS.length,pv=TF_SLUGS[(i-1+nn)%nn],nx=TF_SLUGS[(i+1)%nn],nm=q=>svcName(q,e),qa=[...(o.bullets?[{q:o.bulletsHeading||e("What is included?","包含什么？"),a:o.bullets.join(z?"；":". ")+(z?"。":".")}]:[]),...(o.faqs||[]),...(TF_QA[k]||[]).map(([q,qz,a,az])=>({q:e(q,qz),a:e(a,az)}))];
  return u.jsxs("div",{className:"svc",children:[u.jsx(mi,{title:o.navTitle,description:o.metaDescription,image:o.heroImage}),
    u.jsxs("header",{className:"tf-wrap tf-filmhead",children:[u.jsxs("div",{children:[u.jsx("p",{className:"tf-label",children:o.eyebrow}),u.jsxs("h1",{className:"tf-h2",children:[o.title,z?"":" ",o.accent]}),u.jsx("p",{className:"tf-lede",children:tfNb(e(...f.p))}),/£/.test(o.priceFrom)&&u.jsx("p",{className:"svc-price",children:e(`${o.priceFrom} ${o.priceUnit}`,`${o.priceUnit} ${o.priceFrom}`).trim()}),
      u.jsxs("a",{href:"#form",className:"tf-btn",children:[k==="vouchers"?e("Request a voucher","订购礼品券"):e("Start your enquiry","开始咨询"),u.jsx(TfIco,{d:"down",s:16})]})]}),TF_TOPCLIP[k]&&!tkStill()?u.jsx(TfClip,TF_TOPCLIP[k](e)):u.jsx("img",{src:$r(o.heroImage,!0),alt:"",decoding:"async"})]}),
    u.jsx("section",{className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx("h2",{className:"tf-h3",children:e("How it works","服务流程")}),u.jsx(TfSteps,{k}),
      u.jsx("h2",{className:"tf-h3 svc-know",children:e("Good to know","须知")}),u.jsx("ul",{className:"svc-fx",children:f.fx.map(x=>u.jsx("li",{children:tfNb(e(...x))},x[0]))})]})}),
    u.jsx(TfAsk,{k}),
    qa.length>0&&u.jsx("section",{className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx("h2",{className:"tf-h3",children:e("Questions people ask","常见问题")}),u.jsx("div",{className:"tf-filmqa",children:qa.map(q=>u.jsx(TfQa,{q:q.q,a:q.a},q.q))})]})}),
    u.jsxs("nav",{className:"tf-wrap svc-nav","aria-label":e("More services","更多服务"),children:[u.jsxs("a",{href:svcHref(pv),children:[u.jsx("small",{children:e("Previous","上一项")}),nm(pv)]}),u.jsxs("a",{href:svcHref(nx),children:[u.jsx("small",{children:e("Next","下一项")}),nm(nx)]})]})]})}

/* ---------- the sent page ---------- */
function TfSent(){return tkEnqSent?u.jsx(TfSentIn,{s:tkEnqSent}):u.jsx(TfEnquire,{})}   /* opened with nothing sent: the picker */
function TfSentIn({s}){const e=Tt(),z=aa()?1:0,pr=s&&enqPrice(s.k,s.a,z);enqTop("sent");
  const S=s?[...enqSecs(s.k,s.a,z,!1),...(pr?[{title:e("Price","价格"),rows:[[e("Total, including VAT","合计，含增值税"),pr.t]]}]:[]),{title:e("Your details","你的信息"),rows:[...(s.note.trim()?[[e("Anything else","其他说明"),s.note.trim()]]:[]),[e("Reply goes to","回复发送至"),s.who.email.trim()]]}]:null;
  return u.jsx("div",{className:"enq enq-sent",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx(mi,{title:e("Enquiry sent","咨询已发送")}),
    u.jsxs("header",{className:"enq-head",children:[u.jsx("span",{className:"enq-tick",children:u.jsx(TfIco,{d:"tick",s:22})}),u.jsx("h1",{className:"tf-h2 enq-h",children:e("Tanks for getting in touch","已发送，多谢联系")}),
      u.jsx("p",{className:"tf-lede",children:tfNb(s?.k==="vouchers"?e("Tanks-Alot will contact you to take payment, usually within a working day","Tanks-Alot 会联系你付款，通常在一个工作日内"):e("Tanks-Alot will email your quote, usually within a working day","Tanks-Alot 会通过邮件发送报价，通常在一个工作日内"))})]}),
    S&&u.jsxs("div",{className:"enq-recap",children:[u.jsx("p",{className:"tf-label",children:e("What you sent","你发送的内容")}),u.jsx("p",{className:"enq-sum-t",children:e(...enqForm(s.k).n)}),
      S.map(g=>u.jsxs("div",{children:[u.jsx("p",{className:"enq-sum-h",children:g.title}),u.jsx("dl",{className:"enq-rows",children:g.rows.map(([k,v])=>u.jsxs("div",{children:[u.jsx("dt",{children:k}),u.jsx("dd",{children:v})]},k))})]},g.title))]}),
    u.jsxs("div",{className:"enq-after",children:[u.jsxs("button",{type:"button",className:"tf-btn",onClick:tkBack,children:[u.jsx(TfIco,{d:"back",s:16}),e("Back to the tanks","回去看坦克")]}),
      u.jsxs("div",{className:"enq-links",children:[TF_WHATSAPP&&u.jsxs("a",{href:Hc,target:"_blank",rel:"noopener noreferrer",className:"enq-quiet",children:[u.jsx(Mh,{className:"h-4 w-4"}),"WhatsApp"]}),u.jsxs("a",{href:Ec,className:"enq-quiet",children:[u.jsx(Sc,{className:"h-4 w-4"}),zh()]})]})]})]})})}
