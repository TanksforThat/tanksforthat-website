/* ===== The opening of every service page: a pinned scene the page scrolls through. First the name and price, then the steps in turn,
   over a film where there is one, otherwise over photographs that wipe in from below. Uses ui.js, stage.js and hero.js. =====
   A film is `dir` with `n` frames (hero_pack.py), or `sheets` for a film that another page already uses.
   `cut`: a cross-fade between two flights, where the film must not come to rest.
   `to`: how many beats it lasts, when it is too short for all of them; photographs take over from there. */
const ST_FILM={
  driving:{dir:"roll",n:240,per:20,alt:["A Gvozdika self-propelled gun pulls away past the camera in a cloud of dust","一辆 2S1“康乃馨”自行榴弹炮扬起尘土，从镜头前驶过"]},
  "team-building":{dir:"team",n:300,from:135,per:20,alt:["Vehicles pull up in a field and people climb on to them","车辆陆续开进场地，人们爬上车"]},
  "tank-tours":{dir:"drone",n:216,per:20,alt:["A low drone flight along the track, past an Abbot","无人机沿车道低空飞过一辆阿伯特自行火炮"]},
  tiger:{dir:"tiger",n:216,per:20,alt:["The Tiger replica reversing across the muddy yard at Tanks-Alot","虎式坦克复制品在 Tanks-Alot 泥泞的场地里倒车"]},
  fv432:{dir:"mud",n:120,per:20,to:2,alt:["An FV432 armoured carrier driving away through the mud","一辆 FV432 装甲运兵车在泥地里驶离"]},
  "car-crushing":{dir:"hero",n:HERO_N,per:HERO_PER,use:240,alt:["A Chieftain tank drives over a hatchback","一辆酋长坦克碾过一辆两厢车"]},
  "vehicle-sales":{sheets:p=>({whole:1,n:YARD.n,per:YARD[p].per,cols:YARD[p].cols,url:s=>`./yard/${p}/${tkPad(s,2)}.webp`,lo:{url:"./yard/lo.webp",cols:YARD.lo}}),n:YARD.n,cut:[86,95],w:p=>[YARD[p].w,YARD[p].w*9/16],alt:["A drone flight over rows of military vehicles in the yard","无人机飞过停满军用车辆的场地"]},
  "film-tv":{sheets:()=>({whole:1,n:ORBIT.n,per:ORBIT.per,cols:ORBIT.cols,url:s=>`./orbit/${tkPad(s,2)}.webp`,lo:{url:"./orbit/lo.webp",cols:ORBIT.lo}}),n:ORBIT.n,cut:[91,100],w:()=>[1200,800],alt:["The film Chieftain, circled by a drone","无人机环绕拍摄用酋长坦克飞行"]},
  kettenkrad:{sheets:p=>({whole:1,n:HERO_VEH.kettenkrad.n,per:HERO_VEH.kettenkrad[p].per,cols:HERO_VEH.kettenkrad[p].cols,url:s=>`./kett/${p}/${tkPad(s,2)}.webp`,lo:{url:"./kett/lo.webp",cols:HERO_VEH.kettenkrad.lo}}),n:HERO_VEH.kettenkrad.n,w:p=>[HERO_VEH.kettenkrad[p].w,HERO_VEH.kettenkrad[p].w*9/16],alt:HERO_VEH.kettenkrad.alt},
  abbot:{sheets:()=>({whole:1,n:FIN.n,per:FIN.per,cols:FIN.cols,url:s=>`./finale/${tkPad(s,2)}.webp`,lo:{url:"./finale/lo.webp",cols:FIN.lo}}),get n(){return FIN.n},w:()=>[FIN.w,FIN.h],alt:["A 3D model of the Abbot turning in a hangar","阿伯特自行火炮的 3D 模型在机库中转动"]}};
function TfStory({k,eyebrow,title,lede,price,ask,photo}){
  const e=Tt(),f=TFF[k],V=ST_FILM[k],N=f.st.length+1,sec=b.useRef(null),cv=b.useRef(null),[phone,setPhone]=b.useState(()=>TF_STACK.matches);
  b.useEffect(()=>{const g=()=>setPhone(TF_STACK.matches);TF_STACK.addEventListener("change",g);return()=>TF_STACK.removeEventListener("change",g)},[]);
  const to=V?V.to||N:0,pics=[];for(let i=to;i<N;i++)pics.push([i,i?"./images/"+f.st[i-1][2]:photo]);
  b.useEffect(()=>{const d=sec.current,h=cv.current,pin=d.firstElementChild,P=phone?"m":"d",lis=[...d.querySelectorAll("[data-beat]")],fills=[...d.querySelectorAll("[data-fill]")],ims=[...d.querySelectorAll("[data-pic]")].map(n=>[+n.dataset.pic,n]);
    let y=-1,last=0,top=0,len=1,soft=0,on=!1,act=-1,dirty=!0,drawn=null,seq=null,ctx=null;
    if(V){ctx=h.getContext("2d",{alpha:!1});ctx.imageSmoothingQuality="high";
      if(V.sheets){[h.width,h.height]=V.w(P);seq=tkSheets(V.sheets(P),()=>kick())}
      else seq=tkSequence(i=>`./${V.dir}/${P}/${tkPad(i,2)}.webp`,V.n,V.per,()=>{dirty=!0;kick()},phone?7:9,!0)}
    const measure=()=>{const r=d.getBoundingClientRect();top=r.top+window.scrollY-parseFloat(getComputedStyle(pin).top);len=Math.max(1,r.height-pin.offsetHeight);soft=-2*parseFloat(getComputedStyle(d).marginBottom)||0;dirty=!0;kick()};
    const tick=t=>{const dt=Math.min(.05,(t-last)/1e3||.016);last=t;const at=window.scrollY-top,E=tkClamp(at/len);
      /* the same gentle way out as the home page's film: see TfHero */
      const q=soft?tkClamp((at-len+soft)/soft):0;pin.style.transform=q?`translate3d(0,${(-q*q*soft/2).toFixed(1)}px,0)`:"none";
      y=y<0?E:y+(E-y)*(1-Math.exp(-dt*13));Math.abs(E-y)<3e-4&&(y=E);const g=y*N;
      if(V){let p=Math.round(tkClamp(g/to)*((V.use||V.n)-1-(V.from||0)))+(V.from||0);const[c0,c1]=V.cut||[0,0];if(y===E&&p>c0&&p<c1)p=p-c0<c1-p?c0:c1;
        if(V.sheets)seq.paint(ctx,p,0,0,h.width,h.height,dirty)&&(dirty=!1,h.dataset.ready="1");
        else{const im=seq.get(p);if(im&&(im!==drawn||dirty)){if(h.width!==im.width||h.height!==im.height){h.width=im.width;h.height=im.height}ctx.drawImage(im,0,0);drawn=im;dirty=!1;h.dataset.ready="1"}}}
      for(const[i,n]of ims){const a=i===0?1:tkEase(tkClamp((g-i+.45)/.45));n.style.visibility=a?"visible":"hidden";n.style.clipPath=a<1?`inset(${((1-a)*100).toFixed(2)}% 0 0 0)`:"none";n.firstChild.style.transform=`scale(${(1.14-.14*tkClamp((g-i+.25)/1.25)).toFixed(4)})`}
      const c=Math.min(N-1,Math.floor(g+.02));if(c!==act){act=c;lis.forEach((n,i)=>n.toggleAttribute("data-on",i===c));fills.forEach((n,i)=>i===c?n.parentElement.setAttribute("aria-current","step"):n.parentElement.removeAttribute("aria-current"))}
      fills.forEach((n,i)=>{n.style.transform=`scaleX(${tkClamp(g-i).toFixed(3)})`});
      y!==E&&kick()};
    const pace=tkTicker(tick,()=>on),kick=pace.kick;
    const io=new IntersectionObserver(es=>{const v=es[es.length-1].isIntersecting;if(v===on)return;on=v;v?(seq?.start(),kick()):seq?.rest()},{rootMargin:"60% 0px"});io.observe(d);
    const ro=new ResizeObserver(measure);ro.observe(pin);ro.observe(document.body);measure();window.addEventListener("scroll",pace.scroll,{passive:!0});
    return()=>{io.disconnect();ro.disconnect();pace.stop();seq?.stop();window.removeEventListener("scroll",pace.scroll)}},[k,phone]);
  const go=i=>{const d=sec.current,pin=d.firstElementChild,r=d.getBoundingClientRect(),len=r.height-pin.offsetHeight;window.scrollTo({top:i?r.top+window.scrollY-parseFloat(getComputedStyle(pin).top)+len*(i+.45)/N:0,behavior:"smooth"})};
  return u.jsx("header",{ref:sec,className:"st","data-k":k,style:{"--st-n":N},children:u.jsxs("div",{className:"st-pin",children:[
    u.jsxs("div",{className:"st-media",children:[V&&u.jsx("canvas",{ref:cv,role:"img","aria-label":e(...V.alt),style:V.dir?{backgroundImage:`url(./${V.dir}/${V.dir==="hero"?(phone?"m":"d")+"/001":"still"}.webp)`}:void 0},phone?"m":"d"),
      ...pics.map(([i,s])=>u.jsx("div",{"data-pic":i,className:"st-pic",children:u.jsx("img",{src:$r(s,!0),alt:"",decoding:"async",loading:i>1?"lazy":"eager"})},i))]}),
    u.jsxs("div",{className:"st-side",children:[
      u.jsxs("div",{className:"st-beats",children:[
        u.jsxs("div",{"data-beat":0,"data-on":"",onFocus:()=>{sec.current.querySelector("[data-beat='0']").hasAttribute("data-on")||go(0)},children:[u.jsx("p",{className:"tf-label",children:eyebrow}),u.jsx("h1",{className:"tf-h2",children:title}),u.jsx("p",{className:"tf-lede",children:lede}),price&&u.jsx("p",{className:"svc-price",children:price}),ask]}),
        ...f.st.map(([t,p],i)=>u.jsxs("div",{"data-beat":i+1,children:[u.jsx("p",{className:"tf-label",children:e(`Step ${i+1} of ${N-1}`,`第 ${i+1} 步，共 ${N-1} 步`)}),u.jsx("h2",{className:"tf-h2",children:tfNb(e(...t))}),u.jsx("p",{className:"tf-lede",children:tfNb(e(...p))})]},i+1))]}),
      u.jsx("nav",{className:"st-rail","aria-label":e("How it works, step by step","流程步骤"),children:Array.from({length:N},(_,i)=>u.jsx("button",{type:"button",onClick:()=>go(i),"aria-label":i?`${i}. ${e(...f.st[i-1][0])}`:e("Start","开头"),children:u.jsx("span",{children:u.jsx("i",{"data-fill":!0})})},i))})]})]})})}
