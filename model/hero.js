/* ===== Star vehicles: a pinned turntable that the page turns, with facts that change as it goes round =====
   One vehicle is one entry in HERO_VEH; a new one needs its sheets (hero_media.py) and an entry here. Uses ui.js and stage.js. */
const HERO_VEH={
  kettenkrad:{dir:"kett",n:72,lo:12,d:{per:6,cols:3,w:1280},m:{per:9,cols:3,w:768},ask:"/enquire?service=kettenkrad",
    k:["Star vehicle","明星车辆"],name:["Kettenkrad","Kettenkrad 半履带摩托"],type:["Sd.Kfz. 2, NSU HK 101","Sd.Kfz. 2，NSU HK 101"],
    lede:["An original, lightly refurbished and fully running. Drive it on site, or hire it for film and TV.","原装车辆，经过轻度翻新，可正常行驶。可在场地内驾驶，也可租用于影视拍摄。"],
    go:["Ride it, drive it or film it","乘坐、驾驶或用于拍摄"],
    alt:["A Kettenkrad half-track motorcycle in mottled camouflage, turning on the spot as the page scrolls","一辆斑驳迷彩涂装的 Kettenkrad 半履带摩托，随页面滚动原地旋转"],
    beats:[
      [["Half motorcycle, half tractor","一半摩托，一半拖拉机"],["Handlebars and one wheel at the front. Tracks do the pulling behind.","前面是车把和单轮，后面由履带驱动。"],
        [[3,"m",["long","车长"],2],[1,"m",["wide","车宽"],2],[1235,"kg",["unladen","空车重量"]]]],
      [["A family car engine","家用轿车的发动机"],["The 1.5-litre four-cylinder comes from the Opel Olympia.","1.5 升四缸发动机来自欧宝 Olympia 轿车。"],
        [[36,"PS",["at 3,400 rpm","3,400 转/分"]],[43,"mph",["top speed","最高时速"]],[6,"",["forward gears","前进挡"]]]],
      [["It steers twice","两种转向方式"],["A small turn of the bars moves the front wheel. Turn further and the track brakes join in.","车把小幅转动时由前轮转向，幅度加大后履带制动也会介入。"],
        [[4,"",["road wheels a side","每侧负重轮"]],[40,"",["links in each track","每条履带的链节"]],[23,"cm",["ground clearance","离地间隙"]]]],
      [["Small enough to fly","小到可以空运"],["Sized to fit inside a Ju 52 transport plane. Later, some towed jets around airfields.","尺寸按 Ju 52 运输机的机舱设计，后来有些在机场牵引喷气机。"],
        [[8300,"+",["built in wartime","战时产量"]],[3,"",["seats, two facing back","座位，其中两个朝后"]],[325,"kg",["payload with driver","载重，含驾驶员"]]]]]}};
/* a figure that counts up when its turn comes; the finished number is what is in the page for anyone not watching */
const tkNum=(v,dp)=>v.toLocaleString("en-GB",{minimumFractionDigits:dp||0,maximumFractionDigits:dp||0});
function TfTurn({id}){
  const e=Tt(),V=HERO_VEH[id],sec=b.useRef(null),cv=b.useRef(null),[still]=b.useState(tkStill),[phone,setPhone]=b.useState(()=>TF_STACK.matches);
  b.useEffect(()=>{const f=()=>setPhone(TF_STACK.matches);TF_STACK.addEventListener("change",f);return()=>TF_STACK.removeEventListener("change",f)},[]);
  b.useEffect(()=>{const d=sec.current,h=cv.current;if(!d||!h)return;const T=phone?V.m:V.d,N=V.beats.length,ctx=h.getContext("2d",{alpha:!1}),lis=[...d.querySelectorAll("[data-beat]")],bar=d.querySelector("[data-bar]"),settle=tkSettle();
    let y=-1,last=0,top=0,len=1,on=!1,act=-1,dirty=!0,cnt=0;
    const seq=tkSheets({n:V.n,per:T.per,cols:T.cols,url:s=>`./${V.dir}/${phone?"m":"d"}/${tkPad(s,2)}.webp`,lo:{url:`./${V.dir}/lo.webp`,cols:V.lo}},()=>kick());
    const measure=()=>{const r=d.getBoundingClientRect();top=r.top+window.scrollY-64;len=Math.max(1,r.height-(window.innerHeight-64));
      const s=Math.min(window.devicePixelRatio||1,3),w=Math.max(2,Math.min(T.w,Math.round(h.clientWidth*s))),hh=Math.round(w*9/16);if(h.width!==w||h.height!==hh){h.width=w;h.height=hh;ctx.imageSmoothingQuality="high";dirty=!0}kick()};
    const count=li=>{cancelAnimationFrame(cnt);const q=[...li.querySelectorAll("[data-n]")],t0=performance.now(),f=t=>{const k=Math.min(1,Math.max(0,(t-t0)/650)),z=1-(1-k)**3;for(const n of q)n.textContent=tkNum(n.dataset.n*z,+n.dataset.dp);k<1&&(cnt=requestAnimationFrame(f))};cnt=requestAnimationFrame(f)};
    const tick=t=>{const dt=Math.min(.05,(t-last)/1e3||.016);last=t;const E=still?0:tkClamp((window.scrollY-top)/len);
      y=y<0||still?E:y+(E-y)*(1-Math.exp(-dt*12));Math.abs(E-y)<3e-4&&(y=E);
      /* the turn is finished a little before the page moves on, so the last facts hold still */
      const g=tkClamp(y/.94),p=settle(g*(V.n-1),y!==E,dt,still);seq.paint(ctx,p,0,0,h.width,h.height,dirty)&&(dirty=!1);d.dataset.turn=g.toFixed(3);
      if(!still){const a=Math.min(N-1,Math.floor(g*N));if(a!==act){act=a;lis.forEach((n,i)=>n.toggleAttribute("data-on",i===a));count(lis[a])}bar.style.transform=`scaleX(${g.toFixed(4)})`}
      (y!==E||p!==Math.round(p))&&kick()};
    const pace=tkTicker(tick,()=>on),kick=pace.kick;
    const io=new IntersectionObserver(es=>{const v=es[es.length-1].isIntersecting;if(v===on)return;on=v;v?(seq.start(),kick()):seq.rest()},{rootMargin:"120% 0px"});io.observe(d);
    const ro=new ResizeObserver(measure);ro.observe(h);ro.observe(document.body);measure();window.addEventListener("scroll",pace.scroll,{passive:!0});
    return()=>{cancelAnimationFrame(cnt);io.disconnect();ro.disconnect();pace.stop();seq.stop();window.removeEventListener("scroll",pace.scroll)}},[still,phone,V]);
  return u.jsx("section",{id,ref:sec,className:"tf-turn","data-still":still?"1":void 0,"aria-label":e(...V.name),children:u.jsx("div",{className:"tf-turn-pin",children:u.jsxs("div",{className:"tf-wrap tf-turn-in",children:[
    u.jsxs("header",{className:"tf-turn-head",children:[
      u.jsxs("div",{className:"tf-head-top",children:[u.jsx("span",{className:"tf-label",children:e(...V.k)}),u.jsx("span",{className:"tf-label",children:e(...V.type)})]}),
      u.jsxs("div",{className:"tf-turn-top",children:[u.jsx("h2",{className:"tf-h2",children:e(...V.name)}),u.jsx("p",{className:"tf-p",children:tfNb(e(...V.lede))})]})]}),
    u.jsx("figure",{className:"tf-turn-film",children:u.jsx("canvas",{ref:cv,role:"img","aria-label":e(...V.alt)})}),
    u.jsxs("div",{className:"tf-turn-foot",children:[
      u.jsx("ol",{className:"tf-turn-beats",children:V.beats.map(([t,p,s],i)=>u.jsxs("li",{"data-beat":i,"data-on":still||i===0?"":void 0,children:[
        u.jsxs("div",{children:[u.jsx("h3",{className:"tf-h3",children:e(...t)}),u.jsx("p",{className:"tf-p",children:tfNb(e(...p))})]}),
        u.jsx("dl",{children:s.map(([v,un,l,dp],j)=>u.jsxs("div",{children:[u.jsx("dt",{children:e(...l)}),u.jsxs("dd",{children:[u.jsx("b",{"data-n":v,"data-dp":dp||0,children:tkNum(v,dp)}),un&&u.jsx("small",{children:un})]})]},j))})]},i))}),
      u.jsx("div",{className:"tf-turn-rail","aria-hidden":"true",children:u.jsx("i",{"data-bar":!0})}),
      u.jsxs("a",{href:V.ask,className:"tf-btn tf-turn-go",children:[e(...V.go),u.jsx(TfIco,{d:"arrow",s:16})]})]})]})})})}

/* ---------- London: no list price, so the section says what decides it and the form asks exactly that ---------- */
function TfLondon(){const e=Tt();
  const s=[[e("Which tank","哪辆坦克"),e("The Tank Limo, or something else from the fleet.","坦克礼车，或车队里的其他车辆。")],[e("When","什么时候"),e("The date, and the time of day.","日期和时段。")],[e("Where","在哪里"),e("Where you start, and where you want to end up.","从哪里出发，到哪里结束。")],[e("How far","走多远"),e("One short hop, or a longer trip with stops.","只走一小段，或中途停靠的长线。")]];
  return u.jsx("section",{id:"london",className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap tf-london",children:[
    u.jsxs("div",{children:[u.jsx(TfHead,{k:e("London trips","伦敦出行"),t:e("London, by tank.","坐坦克，逛伦敦"),children:e("The sightseeing tour is about an hour and a half in the turret for two, and costs £3,000. Any other trip is priced on its own. Answer a few questions and Tanks-Alot will tell you what is possible and what it costs.","双人观光行程约一个半小时，坐在炮塔里游览，价格 £3,000。其他行程单独报价。回答几个问题，Tanks-Alot 会告诉你能不能安排、需要多少钱。")}),
      u.jsxs("a",{href:"/enquire?service=london",className:"tf-btn",children:[e("Plan a London trip","规划伦敦行程"),u.jsx(TfIco,{d:"arrow",s:16})]})]}),
    u.jsx("ol",{className:"tf-steps",children:s.map(([a,c])=>u.jsxs("li",{children:[u.jsx("strong",{children:a}),u.jsx("span",{children:tfNb(c)})]},a))})]})})}
