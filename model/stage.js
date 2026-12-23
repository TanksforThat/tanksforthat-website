/* ===== Tanks For That scroll stage. Readable source; build.py splices it into assets/app.js =====
   Uses bundle symbols: b (React), u (jsx runtime), Tt (translate), $o (services), $r (image url), ct (Link), wo, Fr, e4, JR */
const tkClamp=(v,a=0,z=1)=>Math.min(z,Math.max(a,v)),tkEase=e=>e*e*(3-2*e),tkRand=(a,z)=>a+Math.random()*(z-a);
const tkStill=()=>window.matchMedia("(prefers-reduced-motion: reduce)").matches;
/* Frame driver for the scroll-driven scenes. Safari holds animation frames inside an embedded page to 30 a second until the first
   tap, and in Low Power Mode, yet still reports scrolling as it happens. So a scroll event runs the frame itself when the last one
   is more than half a frame old, and the animation frame queued behind it stands down. */
const tkTicker=(fn,can)=>{let raf=0,ran=-1e9;const run=t=>{raf=0;ran=t;fn(t)},frame=t=>{t-ran<5?raf=requestAnimationFrame(frame):run(t)},kick=()=>{(!can||can())&&!raf&&(raf=requestAnimationFrame(frame))};
  return{kick,scroll(){if(can&&!can())return;const t=performance.now();if(t-ran<11)return kick();raf&&cancelAnimationFrame(raf);run(t)},stop(){raf&&cancelAnimationFrame(raf);raf=0}}};
/* Picture decoding off the main thread. Safari runs createImageBitmap on the thread that calls it, so a worker does the calling.
   The worker is proved once with a one-pixel picture; if it cannot be made, fails that check or stalls (Safari before 17 cannot
   hand a picture to a worker inside an embedded page), an <img> decodes the picture instead, which Safari also does off this thread. */
const TK_PX="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR42mP4z8AAAAMBAQD3A0FDAAAAAElFTkSuQmCC";
const tkDecode=(()=>{
  let w=null,ok=null,id=0,misses=0;const wait=new Map;
  const here=blob=>new Promise((res,rej)=>{const im=new Image,src=URL.createObjectURL(blob);let done=!1;
    const end=v=>{if(done)return;done=!0;URL.revokeObjectURL(src);v?res(v):rej(new Error("picture"))};
    const keep=()=>{im.close=()=>{im.removeAttribute("src")};end(im)},ready=()=>{if(done)return;if(!im.naturalWidth)return end(null);window.createImageBitmap?createImageBitmap(im).then(m=>{im.removeAttribute("src");end(m)},keep):keep()};
    im.onerror=()=>end(null);im.src=src;im.decode?im.decode().then(ready,()=>{im.complete?ready():im.onload=ready}):im.onload=ready});
  const drop=()=>{ok=Promise.resolve(!1);try{w?.terminate()}catch(_){}w=null;for(const f of[...wait.values()])f(null);wait.clear()};
  const ask=blob=>new Promise(res=>{const i=++id,t=setTimeout(()=>{wait.delete(i)&&res(null)},6e3);wait.set(i,m=>{clearTimeout(t);res(m)});
    try{w.postMessage({i,b:blob})}catch(_){wait.delete(i);clearTimeout(t);res(null)}});
  const boot=()=>ok||(ok=new Promise(res=>{
    try{if(!window.Worker||!window.createImageBitmap||window.__tkNoWorker)return res(!1);
      w=new Worker(URL.createObjectURL(new Blob(["onmessage=e=>{const d=e.data;createImageBitmap(d.b).then(m=>postMessage({i:d.i,m},[m]),()=>postMessage({i:d.i}))}"],{type:"text/javascript"})));
      w.onmessage=e=>{const d=e.data,f=wait.get(d.i);f?(wait.delete(d.i),f(d.m||null)):d.m?.close?.()};w.onerror=()=>{res(!1);drop()};
      const t=setTimeout(()=>res(!1),2500);
      ask(new Blob([Uint8Array.from(atob(TK_PX),c=>c.charCodeAt(0))],{type:"image/png"})).then(m=>{clearTimeout(t);if(!m)return res(!1);
        const c=document.createElement("canvas");c.width=c.height=1;const g=c.getContext("2d");g.drawImage(m,0,0,1,1);m.close?.();const p=g.getImageData(0,0,1,1).data;res(p[0]>180&&p[1]<80&&p[2]<80&&p[3]>180)})
    }catch(_){res(!1)}}).then(v=>{v||drop();return v}));
  return blob=>boot().then(v=>v&&w?ask(blob).then(m=>m||(++misses>1&&drop(),here(blob))):here(blob))})();
/* The page is "awake" from the first sign that someone is moving on (scroll, touch, wheel, key, or arriving part-way down).
   Until then only what the first screen needs is downloaded: a rough set of the opening film, and none of the drive's pictures. */
let tkUp=!1;const tkUpSubs=new Set,tkWake=()=>{if(tkUp)return;tkUp=!0;document.documentElement.setAttribute("data-awake","1");for(const n of["scroll","touchstart","wheel","keydown","pointerdown"])window.removeEventListener(n,tkWake);for(const f of[...tkUpSubs])f()};
for(const n of["scroll","touchstart","wheel","keydown","pointerdown"])window.addEventListener(n,tkWake,{passive:!0});
(window.scrollY>0||location.hash.length>2)&&tkWake();
const tkOnWake=f=>{tkUpSubs.add(f);return()=>{tkUpSubs.delete(f)}},tkUseAwake=()=>b.useSyncExternalStore(tkOnWake,()=>tkUp);
/* Image-sequence player for films kept one frame to a file: downloads coarse-to-fine, decodes off the main thread and keeps only a
   small decoded window in memory. rest() lets every decoded frame go while the film is far off screen; start() wakes it again. */
function tkSequence(url,count,onReady,KEEP=9){
  const blobs=[],maps=new Map,busy=new Set;let started=false,dead=false,asleep=false,want=0,dir=1;
  const order=[];let first=0;for(const s of[16,8,4,2,1]){for(let i=0;i<count;i+=s)order.includes(i)||order.push(i);s===8&&(first=order.length)}
  const decode=i=>{if(dead||asleep||!blobs[i]||maps.has(i)||busy.has(i))return;busy.add(i);
    tkDecode(blobs[i]).then(m=>{busy.delete(i);if(dead||asleep||Math.abs(i-want)>KEEP&&maps.size>3){m.close?.();return}maps.set(i,m);onReady()},()=>{busy.delete(i)})};
  const fill=()=>{if(dead||asleep)return;for(const[k,m]of maps)if(Math.abs(k-want)>KEEP&&maps.size>3){m.close?.();maps.delete(k)}
    let n=0;for(let d=0;d<=KEEP&&n<4;d++)for(const k of d?[want+d*dir,want-d*dir]:[want])if(k>=0&&k<count&&blobs[k]&&!maps.has(k)){if(d>5&&k!==want+d*dir)continue;busy.has(k)||decode(k);n++}
    if(!maps.size&&!busy.size){let best=-1;for(let k=0;k<count;k++)if(blobs[k]&&(best<0||Math.abs(k-want)<Math.abs(best-want)))best=k;best>=0&&decode(best)}};
  return{start(){if(dead)return;asleep=false;if(started)return fill();started=true;let p=0,idle=0,off=null;const next=()=>{if(dead||p>=order.length)return;if(p>=first&&!tkUp){idle++;off??=tkOnWake(()=>{off();const n=idle;idle=0;for(let k=0;k<n;k++)next()});return}const i=order[p++];
      fetch(url(i)).then(r=>{if(!r.ok)throw 0;return r.blob()}).then(x=>{blobs[i]=x;Math.abs(i-want)<=KEEP||!maps.size?fill():0},()=>{}).then(next)};for(let k=0;k<6;k++)next()},
    get(i){if(i!==want){dir=i>want?1:-1;want=i}fill();let best=null,bd=1e9;for(const[k,m]of maps){const d=Math.abs(k-i);if(d<bd){bd=d;best=m}}return best},
    rest(){asleep=true;for(const m of maps.values())m.close?.();maps.clear()},
    stop(){dead=true;for(const m of maps.values())m.close?.();maps.clear();blobs.length=0}}}
/* Sheet player. A film is stored several frames to a file (sheets.py): `per` frames in `cols` columns, each in a cell with a TK_PAD
   border, plus one small proxy picture that holds every frame. Sharp sheets are fetched nearest-first and only those around the
   playhead stay decoded. A frame whose sheet is not ready is drawn from the proxy, so the picture on screen is always the right
   moment, sharp or soft. paint() takes a fractional frame and cross-fades the two frames either side of it. */
const TK_PAD=4;
function tkSheets(o,onReady){
  const S=Math.ceil(o.n/o.per),rows=Math.ceil(o.per/o.cols),loRows=o.lo?Math.ceil(o.n/o.lo.cols):1,KEEP=o.keep??1,blobs=new Array(S),maps=new Map,busy=new Set,asked=new Set,tries=new Map;
  let lo=null,loBlob=null,loBusy=false,dead=false,asleep=true,started=false,warm=false,at=0,dir=1,loads=0,last="";
  const sheet=i=>Math.floor(tkClamp(i,0,o.n-1)/o.per),near=s=>Math.abs(s-sheet(at))<=KEEP;
  const decode=s=>{if(dead||asleep||!blobs[s]||maps.has(s)||busy.has(s))return;busy.add(s);
    tkDecode(blobs[s]).then(m=>{busy.delete(s);/* late is still better than blurred: keep it unless a closer sharp sheet is already here */
    if(dead||asleep||(!near(s)&&[...maps.keys()].some(k=>Math.abs(k-sheet(at))<=Math.abs(s-sheet(at))))){m.close?.();return}maps.set(s,m);onReady();fill()},()=>{busy.delete(s)})};
  const soft=()=>{if(dead||asleep||lo||loBusy||!loBlob)return;loBusy=true;tkDecode(loBlob).then(m=>{loBusy=false;if(dead||asleep){m.close?.();return}lo=m;onReady()},()=>{loBusy=false})};
  const pump=()=>{if(dead||(asleep?!warm:!started))return;const net=asleep?{priority:"low"}:void 0;
    if(o.lo&&!asked.has(-1)){asked.add(-1);loads++;fetch(o.lo.url,net).then(r=>{if(!r.ok)throw 0;return r.blob()}).then(x=>{loBlob=x;soft()},()=>{}).then(()=>{loads--;pump()})}
    while(loads<(asleep?2:3)){const c=sheet(at);let best=-1,bd=1e9;for(let s=0;s<S;s++)if(!asked.has(s)&&(tries.get(s)||0)<3){const d=Math.abs(s-c)-((s-c)*dir>0?.5:0);if(d<bd){bd=d;best=s}}
      if(best<0)return;const s=best;asked.add(s);tries.set(s,(tries.get(s)||0)+1);loads++;
      fetch(o.url(s),net).then(r=>{if(!r.ok)throw 0;return r.blob()}).then(x=>{blobs[s]=x;near(s)&&fill()},()=>{setTimeout(()=>{asked.delete(s);pump()},900*tries.get(s))}).then(()=>{loads--;pump()})}};
  const again=()=>{tries.clear();o.lo&&!loBlob&&!loBusy&&asked.delete(-1);pump()};window.addEventListener("online",again);
  const fill=()=>{if(dead||asleep)return;const c=sheet(at),best=Math.min(...[...maps.keys()].map(k=>Math.abs(k-c)));for(const[s,m]of maps)if(Math.abs(s-c)>KEEP+1&&Math.abs(s-c)>best){m.close?.();maps.delete(s)}
    soft();for(let d=0;d<=KEEP;d++)for(const s of d?[c+d*dir,c-d*dir]:[c])s>=0&&s<S&&busy.size<2&&decode(s);pump()};
  const cell=i=>{const s=sheet(i),m=maps.get(s);
    if(m){const cw=m.width/o.cols,ch=m.height/rows,t=i-s*o.per;return{im:m,x:t%o.cols*cw+TK_PAD,y:Math.floor(t/o.cols)*ch+TK_PAD,w:cw-2*TK_PAD,h:ch-2*TK_PAD,sharp:1,k:s}}
    if(lo){const cw=lo.width/o.lo.cols,ch=lo.height/loRows;return{im:lo,x:i%o.lo.cols*cw+TK_PAD,y:Math.floor(i/o.lo.cols)*ch+TK_PAD,w:cw-2*TK_PAD,h:ch-2*TK_PAD,sharp:0,k:-1}}
    return null};
  /* a sharp frame a few places away beats a blurred one in the right place */
  const hold=i=>{let q=-1,bd=(o.hold??24)+1;for(const s of maps.keys()){const f=tkClamp(i,s*o.per,Math.min(o.n,(s+1)*o.per)-1),d=Math.abs(f-i);if(d<bd){bd=d;q=f}}return q};
  return{warm(){if(dead||warm)return;warm=true;pump()},start(){if(dead)return;started=true;asleep=false;fill()},
    /* draws frame p (fractional) into the rectangle; returns 0 when nothing could be drawn, 1 for a soft picture, 2 for a sharp one */
    paint(ctx,p,dx,dy,dw,dh,force){if(dead)return 0;p=tkClamp(p,0,o.n-1);if(p!==at){dir=p>at?1:-1;at=p}fill();
      const a=Math.floor(p),f=Math.round((p-a)*32)/32;let A=cell(a),B=f>0&&a<o.n-1?cell(a+1):null;if(!A||!A.sharp){const q=hold(a);if(q>=0){A=cell(q);B=null}}
      if(B&&!(A&&A.sharp&&B.sharp)){f>=.5&&(B.sharp||!A||!A.sharp)&&(A=B);B=null}
      if(!A)return 0;const key=`${A.k}|${A.x}|${A.y}|${B?B.k+"/"+B.x+"/"+B.y+"/"+f:0}|${dx}|${dy}|${dw}|${dh}`;
      if(key!==last||force){last=key;ctx.globalAlpha=1;ctx.drawImage(A.im,A.x,A.y,A.w,A.h,dx,dy,dw,dh);
        if(B){ctx.globalAlpha=f;ctx.drawImage(B.im,B.x,B.y,B.w,B.h,dx,dy,dw,dh);ctx.globalAlpha=1}}
      return A.sharp?2:1},
    rest(){asleep=true;for(const m of maps.values())m.close?.();maps.clear();lo?.close?.();lo=null;last=""},
    stop(){dead=true;window.removeEventListener("online",again);for(const m of maps.values())m.close?.();maps.clear();lo?.close?.();lo=null;loBlob=null;blobs.length=0}}}
/* A scrubbed film comes to rest on a whole frame, so a still picture is never a blend of two. */
function tkSettle(rest=Math.round){let p=-1;return(P,moving,dt,snap)=>{if(snap)return p=Math.round(P);if(p<0||moving)return p=P;const R=rest(P);p+=(R-p)*(1-Math.exp(-dt*16));Math.abs(R-p)<.03&&(p=R);return p}}
const tkPad=(i,n)=>String(i).padStart(n,"0");

/* ---------- particles ---------- */
const TK_TINT={dark:"52,48,44",grey:"150,152,154",dust:"188,164,126",mud:"92,68,44",stone:"150,146,138",water:"226,240,248",primer:"150,58,36",paint:"96,112,62"};
const TK_GROUND={grass:{dust:"mud",amt:.35,clods:["#3d2c1a","#54402a","#3f5a22","#2f4a1a"],n:.9,mark:.75},mud:{dust:"mud",amt:.6,clods:["#2e2013","#4a3520","#6b4f32","#3a2a18"],n:1.6,mark:.95},cobbles:{dust:"stone",amt:.4,clods:["#8d887d","#f4a9bd","#f1d488","#ffffff"],n:.35,mark:.4},road:{dust:"stone",amt:.22,clods:["#2a2a2a","#55534e"],n:.18,mark:.34},street:{dust:"stone",amt:.22,clods:["#2a2a2a","#55534e"],n:.18,mark:.34},workshop:{dust:"stone",amt:.12,clods:["#55534e"],n:.05,mark:.28}};
function tkParticles(back,front){
  const puffs=[],bits=[],tex={};let W=0,H=0,D=1;const img=new Image;
  img.onload=()=>{for(const k in TK_TINT)tex[k]=[0,1,2,3].map(i=>{const c=document.createElement("canvas");c.width=c.height=128;const g=c.getContext("2d");g.drawImage(img,i*256,0,256,256,0,0,128,128);g.globalCompositeOperation="multiply";g.fillStyle=`rgb(${TK_TINT[k]})`;g.fillRect(0,0,128,128);g.globalCompositeOperation="destination-in";g.drawImage(img,i*256,0,256,256,0,0,128,128);return c})};
  img.src="./tank/smoke.webp";
  const A=back.getContext("2d"),B=front.getContext("2d");let clean=true;
  return{size(w,h,d){W=w;H=h;D=d;for(const c of[back,front]){c.width=Math.round(w*d);c.height=Math.round(h*d);c.style.width=w+"px";c.style.height=h+"px"}},
    get busy(){return puffs.length+bits.length>0},
    puff(o){puffs.length<260&&puffs.push({age:0,a:tkRand(0,6.3),spin:tkRand(-.7,.7),i:Math.random()*4|0,...o})},
    bit(o){bits.length<420&&bits.push({age:0,z:0,a:tkRand(0,6.3),spin:tkRand(-15,15),s:[tkRand(-.5,-.1),tkRand(-.5,-.2),tkRand(.1,.5),tkRand(-.4,0),tkRand(0,.5),tkRand(.2,.5),tkRand(-.5,-.2),tkRand(0,.4)],...o})},
    draw(dt,sy,t){if(!puffs.length&&!bits.length){if(!clean){for(const g of[A,B]){g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,g.canvas.width,g.canvas.height)}clean=true}return}clean=false;
      for(const g of[A,B]){g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,g.canvas.width,g.canvas.height)}
      for(let k=puffs.length;k--;){const p=puffs[k];if((p.age+=dt)>=p.life){puffs[k]=puffs[puffs.length-1];puffs.pop();continue}
        const f=Math.exp(-(p.drag??2.2)*dt);p.vx=p.vx*f+(p.wx??-5)*(1-f)+Math.sin(p.y*.045+t*1.7+p.a)*22*dt;p.vy=p.vy*f+(p.wy??-14)*(1-f)+Math.cos(p.x*.05+t*1.3+p.a)*16*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.a+=p.spin*dt;
        const q=p.age/p.life,r=p.r+(p.to-p.r)*Math.sqrt(q),y=p.y-sy;if(y<-r||y>H+r||!tex[p.c])continue;
        const g=p.front?B:A,c=Math.cos(p.a)*D,s=Math.sin(p.a)*D;g.globalAlpha=p.o*Math.min(1,q*8)*(1-q)**1.5;g.setTransform(c,s,-s,c,(p.x+W/2)*D,y*D);g.drawImage(tex[p.c][p.i],-r,-r,r*2,r*2)}
      const poly=(p,k)=>{B.beginPath();for(let i=0;i<8;i+=2)B.lineTo(p.s[i]*p.w*k,p.s[i+1]*p.h*k);B.fill()};
      for(let k=bits.length;k--;){const p=bits[k];if((p.age+=dt)>=p.life){bits[k]=bits[bits.length-1];bits.pop();continue}
        if(p.z>0||p.vz>0){p.vz-=620*p.g*dt;p.z+=p.vz*dt;p.a+=p.spin*dt;if(p.z<=0){p.z=0;p.vz=p.vz<-90*p.g?-p.vz*.28:0}}
        const f=Math.exp((p.z>0?-1.1:-9)*dt);p.vx*=f;p.vy*=f;p.x+=p.vx*dt;p.y+=p.vy*dt;const y=p.y-sy;if(y<-60||y>H+60)continue;
        const o=Math.min(1,(p.life-p.age)*2.5),c=Math.cos(p.a)*D,s=Math.sin(p.a)*D,x=(p.x+W/2)*D;
        B.globalAlpha=.32*o;B.fillStyle="#000";B.setTransform(c,s,-s,c,x+p.z*.3*D,(y+2+p.z*.2)*D);poly(p,1);
        B.globalAlpha=o*(p.o??1);B.fillStyle=p.c;B.setTransform(c,s,-s,c,x,(y-p.z*.4)*D);poly(p,1+p.z/(150*p.g))}
      B.globalAlpha=A.globalAlpha=1}}}

/* ---------- the drive ---------- */
const TK_STOPS=12,TK_LONG=1.4,TK_HOLD=1,TK_GAIN=9.5,TK_PERIOD=6,TK_WEAVE=.035;
const TK_CARS=[{at:1,name:"car",angle:97,glass:"#c3c7c9"},{at:8,name:"car-b",angle:84,glass:"#1c4a86"}];
const tkWork=e=>{const n=(r,s)=>tkClamp((e-r)/(s-r));return{mud:e<5?.55*n(.4,3)*(1-n(3.45,3.8)):.62*n(5.6,6.9),wash:n(9.5,9.82),prime:n(9.88,10.12),paint:n(10.2,10.46),polish:n(10.52,10.85)}};
const tkOn=e=>e>.01&&e<.99,TK_FIN=["clean","mud","primer","fresh"];
/* the film Chieftain sprite: frame in metres, then fractions of its height (turret ring, muzzle, track front and rear, exhausts) and ring-to-muzzle in metres */
/* the Tank Limo sprite (limo.py): 7.4 x 3.6 m box, turret pivot, front and rear of the running gear, exhaust end; bride: her box on the sprite, % */
const TK_LIMO={h:7.4,w:3.6,piv:.523,nose:.971,front:.92,rear:.10,ex:.135,exX:1.19,aim:.16,bride:[22.22,25.68,55.83,41.08]};
const TK_PETALS=["#f6c3cf","#fbe9ec","#ffffff","#e98ba2","#f4d9a6"];
/* what a stop says in the lane: one or two whole sentences that fit the smallest phone. The full text is on the service's own page. */
const TK_SAY={
  weddings:["Arrive in the Tank Limo, two FV432 hulls built into one. It seats ten and comes with a uniformed crew.","乘坐由两辆 FV432 合二为一的坦克礼车抵达婚礼，可坐十人，配制服车组。"],
  proms:["Arrive in the Tank Limo or a black FV432 with the smoke machine running. Up to ten of you ride together.","坐坦克礼车或黑色 FV432 入场，烟雾效果全开，最多十人同乘。"],
  "film-tv":["The Chieftain from Fast & Furious 6 and a Sherman from Fury, with crew, repaints and safety cover.","《速度与激情6》的酋长和《狂怒》的谢尔曼，车组、改涂装和安全保障一并提供。"],
  driving:["Drive real armour over 100 acres of mud, water and gradients. No licence needed, from age 16.","在 100 英亩的泥地、涉水路段和坡道上驾驶真装甲。无需驾照，16 岁起。"],
  "car-crushing":["Take the controls of a 55-tonne Chieftain, instructor beside you, and drive it over a car.","亲手驾驶 55 吨的酋长坦克，教官在旁指导，直接从一辆车上碾过去。"],
  "tank-tours":["A guided walk round over 200 vehicles, the workshop and the armoury. Allow up to two hours.","讲解员带你参观 200 多辆车、维修车间和军械库，全程约一个半到两小时。"],
  "stag-hen":["Drive tanks, crush a car and ride in the Zombie Response Vehicle. Full days include a hot lunch.","开坦克、碾汽车、坐僵尸应急车。全日行程含热午餐。"],
  corporate:["Client days, launches and staff rewards on 100 acres, with your branding on the vehicles.","在 100 英亩场地招待客户、发布产品或奖励员工，车辆可加贵公司标识。"],
  "team-building":["Rival teams, scored driving, clay shooting and a Bren gun strip. The top scorer crushes a car.","分队对抗、驾驶计分、飞碟射击、布伦机枪拆装。得分最高的人去碾车。"],
  "section-h":["The licence category for driving tracked vehicles on UK roads. Training takes two days.","在英国公路上驾驶履带车辆所需的驾照类别，培训两天。"],
  restoration:["Rebuilds, repairs, welding and paint, in the workshop that looks after over 200 vehicles.","整车重造、维修、焊接和喷漆，都在这间养护 200 多辆车的车间里完成。"],
  "vehicle-sales":["From project vehicles to fully restored tanks and APCs, delivered UK-wide. View by appointment.","从待修项目车到完全修复的坦克和装甲运兵车，全英送货，可预约看车。"]};
/* Tactica: sprite size in metres, then fractions of its height. slots = the four roof beacons, in % of the sprite; tubes = the discharger clusters */
const TK_TAC={h:6.1,w:2.8,piv:.2918,nose:.970,front:.702,rear:.18,aim:.5,slots:[[31.4,45.6],[68.6,45.6],[37.1,9.5],[62.9,9.5]],tubes:[[21,81.6,-1],[79,81.6,1],[25.5,52.2,-1],[74.5,52.2,1]]};
/* zombies on the road, rendered from overhead (zombies.py): [distance past the stop in screens, place across the lane, which one].
   Sheet: 8 frames a row; two rows each, shambling then knocked flat. Zombies 0 and 2 are thrown to the left verge, 1 and 3 to the right */
const TK_ZED=[[-.17,-.13,0],[.17,.16,1],[.27,-.19,2],[.43,.09,3],[.58,.18,1],[.93,-.12,2],[1.1,.14,3],[1.27,-.08,0]],TK_ZCELL=2.75;
const TK_CHIEF={h:11.3,w:4,piv:.3858,muz:.9823,front:.668,rear:.049,ex:.012,len:6.74,aim:.63};
function a4(){
  const e=Tt(),zhOn=aa(),svc=$o(),root=b.useRef(null),[still]=b.useState(tkStill);
  const[dim,setDim]=b.useState(()=>({h:window.innerHeight-64,vw:window.innerWidth}));
  const[ui,setUi]=b.useState({c:0,passed:false,party:false,siren:false,film:false,shop:false}),[used,setUsed]=b.useState(false);
  const phone=dim.vw<768,tier=phone?0:dim.vw<1024?1:2,H=[147,262,327][tier],TW=[72,128,160][tier],LW=[72,144,176][tier],h=dim.h,J=h*TK_LONG,S=J*(TK_STOPS-1)+h,P=TW*TK_PERIOD,carW=[66,122,150][tier];
  const PXM=H/6.577,CK=Math.min([.8,.88,.88][tier],(h-(phone?70:98))/(TK_CHIEF.h*PXM)),CH=TK_CHIEF.h*PXM*CK,CW=TK_CHIEF.w*PXM*CK,CT=.9857*H-TK_CHIEF.muz*CH;
  const LI=Math.min(1,(h-(phone?70:98))/(TK_LIMO.h*PXM)),LH=TK_LIMO.h*PXM*LI,LX=TK_LIMO.w*PXM*LI,LT=.9857*H-TK_LIMO.nose*LH;
  const TI=Math.min(1,(h-(phone?70:98))/(TK_TAC.h*PXM)),TH=TK_TAC.h*PXM*TI,TX=TK_TAC.w*PXM*TI,TT=.9857*H-TK_TAC.nose*TH,BK=phone?2.1:1.6;
  /* the four vehicles in the lane, in px from the top of the Abbot's box: 0 Abbot, 1 Chieftain, 2 Tank Limo, 3 Tactica */
  const VG=[{T:0,H,f:H*.88,r:H*.12,m:H*.45},{T:CT,H:CH,f:CT+TK_CHIEF.front*CH,r:CT+TK_CHIEF.rear*CH,m:CT+(TK_CHIEF.front+TK_CHIEF.rear)/2*CH},{T:LT,H:LH,f:LT+TK_LIMO.front*LH,r:LT+TK_LIMO.rear*LH,m:LT+LH*.49},{T:TT,H:TH,f:TT+TK_TAC.front*TH,r:TT+TK_TAC.rear*TH,m:TT+TH*.44}];
  const mid=Y=>(Y-.5)*J+h/2;
  const grounds=[[0,"grass"],[h*.7,"mud"],[mid(4),"cobbles"],[mid(5),"road"],[mid(7),"street"],[mid(9),"road"],[mid(10),"workshop"]];
  const cars=TK_CARS.map(c=>c.at*J+h*.55),cams=[.05,.4,.75,1.1].map(k=>7*J+h*(.3+k*.9)),chunks=Math.ceil(S/P);
  const puds=[[1.72,-.17,.62,0],[2.45,.2,.55,1],[3.12,-.2,.66,2],[6.32,.18,.6,0],[6.6,-.2,.5,1]].map(([a,x,w,i])=>({y:a*J+h*.5,x,w,i}));
  /* gates across the lane: [world y, vehicle beyond it] */
  const gates=[[cars[0]-h*.5,1],[cars[0]+h*.7,0],[4*J-h*.5,2],[6*J-h*.38,3],[7*J+h*.06,1],[cars[1]+h*.8,0]];
  /* spec lines under the strip, one list per vehicle: [Abbot, Chieftain, Tank Limo, Tactica]. A phone shows four of the six and swaps two at each stop */
  const SPEC=[[[e("Gun","火炮"),e("105 mm L13A1","105 毫米 L13A1")],[e("Weight","重量"),e("17.5 t","17.5 吨")],[e("Engine","发动机"),phone?"K60":e("Rolls-Royce K60","罗尔斯·罗伊斯 K60")],[e("Power","功率"),e("240 bhp","240 马力")],[e("Served","服役"),"1965–1995"],[e("Top speed","最高时速"),e("30 mph","30 英里")]],
    [[e("Gun","主炮"),e("120 mm L11","120 毫米 L11")],[e("Weight","重量"),e("55 t","55 吨")],[e("Engine","发动机"),e("Leyland L60","利兰 L60")],[e("Power","功率"),e("750 bhp","750 马力")],[e("Crew","乘员"),"4"],[phone?e("Since","始于"):e("In service","开始服役"),phone?"1967":e("from 1967","1967 年")]],
    [[e("Built from","车体"),"2 × FV432"],[e("Length","车长"),phone?e("6.7 m","6.7 米"):e("22 ft (6.7 m)","6.7 米")],[phone?e("Wheels","负重轮"):e("Road wheels","负重轮"),e("7 a side","每侧 7 个")],[e("Guests","载客"),phone?e("max 10","最多 10 人"):e("up to 10","最多 10 人")],[e("Turret","炮塔"),e("two-man","双人")],[e("On the road","公路时速"),e("20 mph","20 英里")]],
    [[e("Built by","制造"),"Glover Webb"],[e("Seats","座位"),"8"],[e("Engine","发动机"),phone?e("Perkins","珀金斯"):e("Perkins Phaser diesel","珀金斯 Phaser 柴油机")],[e("Glass","玻璃"),e("armoured","防弹")],[e("Gearbox","变速箱"),phone?e("5-speed auto","5 速自动"):e("five-speed automatic","5 速自动")],[e("Drive","驱动"),phone?"4×2":e("two-wheel drive","两轮驱动")]]];
  const zM=H/6.577*[1.32,1.25,1.2][tier],zC=Math.round(zM*TK_ZCELL),zH=zM*.62,zeds=TK_ZED.map(([k,x,v])=>({y:6*J+h*k,x:x*LW,v,s:v%2?1:-1}));
  const wheels=[gates[3][0],gates[4][0]];   /* the wheeled stretch: tyre marks instead of track marks */
  const jump=b.useRef(()=>{});
  b.useEffect(()=>{
    const el=root.current;if(!el)return;const $=q=>el.querySelector(q),$$=q=>[...el.querySelectorAll(q)];
    const pin=$("[data-pin]"),move=$("[data-move]"),pitch=$("[data-pitch]"),handle=$("[data-handle]"),shade=$("[data-shade]"),turrets=$$("[data-turret]"),tshades=$$("[data-tshade]"),barrels=$$("[data-barrel]"),flash=$("[data-flash]"),pudEls=$$("[data-puddle]"),left=$$("[data-slot=l]"),right=$$("[data-slot=r]"),panes=$("[data-panes]"),fins=Object.fromEntries(TK_FIN.map(k=>[k,$(`[data-fin=${k}]`)])),gantry=$("[data-gantry]"),polish=$$("[data-polish]"),glints=$("[data-glints]"),carEls=$$("[data-car]"),camEls=$$("[data-cam]").map(x=>({x,pan:x.querySelector("[data-pan]"),snap:x.querySelector("[data-snap]")})),lights=$$("[data-lights]"),chunkEls=$$("[data-chunk]"),hint=$("[data-hint]"),fx=$$("canvas"),hud=$("[data-hud]"),hudN=$("[data-hud-n]"),hudS=$("[data-hud-s]"),hudG=$("[data-hud-g]"),hudV=$("[data-hud-v]"),hudD=$("[data-hud-d]"),hudT=$("[data-hud-t]"),hudF=$("[data-hud-f]"),specs=$$("[data-spec]"),abb=$("[data-abbot]"),alt=$("[data-alt]"),cshade=$("[data-cshade]"),cturrets=$$("[data-cturret]"),ctshade=$("[data-ctshade]"),cbarrel=$("[data-cbarrel]"),cflash=$("[data-cflash]"),lim=$("[data-limo]"),lshade=$("[data-lshade]"),lturrets=$$("[data-lturret]"),ltshade=$("[data-ltshade]"),bride=$("[data-bride]"),tac=$("[data-tac]"),tacShade=$("[data-tacshade]"),tacTur=$("[data-tacturret]"),tacTs=$("[data-tacts]"),wash=$("[data-wash]"),zedEls=$$("[data-zed]"),VE=[abb,alt,lim,tac],VS=[shade,cshade,lshade,tacShade],NM=phone?[e("Abbot","阿伯特"),e("Chieftain","酋长"),e("Tank Limo","坦克礼车"),"Tactica"]:[e("Abbot FV433","阿伯特 FV433"),e("Chieftain FV4201","酋长 FV4201"),e("Tank Limo","坦克礼车"),e("Tactica","Tactica 装甲车")],names=Fr.map(q=>svc.find(x=>x.slug===q.slug)?.navTitle??""),GN={grass:e("Grass","草地"),mud:e("Mud","泥地"),cobbles:e("Cobbles","石板路"),road:e("Road","公路"),street:e("Street","街道"),workshop:e("Workshop","车间")};
    const txt=(n,v)=>{n.__t!==v&&(n.__t=v,n.textContent=v)};
    const parts=tkParticles(fx[0],fx[1]);
    const L={top:0,len:1,dx:0,cy:0,grow:1,cx:0,fw:0};
    const measure=()=>{const r=el.getBoundingClientRect(),vh=pin.clientHeight;L.top=r.top+window.scrollY-64;L.len=r.height;L.cx=phone?36:r.width/2;
      if(Math.abs(vh-dim.h)>1||window.innerWidth!==dim.vw){setDim({h:vh,vw:window.innerWidth});return}
      const st=document.querySelector("#parked [data-stage]")?.getBoundingClientRect(),ba=document.querySelector("#parked [data-bay]")?.getBoundingClientRect();
      L.has=!!(st&&ba);if(L.has){L.cy=ba.top-st.top+ba.height/2;L.dx=ba.left+ba.width/2-(r.left+L.cx);L.grow=ba.height*.9/H}
      const w=Math.round(Math.min(r.width,phone?r.width:LW*7.5)),off=phone?0:L.cx-w/2;if(w!==L.fw){L.fw=w;parts.size(w,vh,Math.min(window.devicePixelRatio||1,phone?1.5:1.75))}L.fx=L.cx-off;for(const c of fx)c.style.left=off+"px";kick()};
    const range=Math.max(0,h+64-H-190),homeY=c=>{const y=16+(.35+.65*c)*range,q=c*(TK_STOPS-1),n=(r,z)=>tkEase(tkClamp((q-r)/(z-r)));return y+Math.max(n(.15,.5)*(1-n(1.9,2.3)),n(6.3,6.65)*(1-n(8.9,9.25)))*Math.max(0,(phone?62:88)-(y+CT))+n(3.1,3.5)*(1-n(5.6,5.95))*Math.max(0,(phone?62:88)-(y+LT))};let vA=0,vB=0,vF=0,veh=0,petT=-9,petals=0,smokeT=-9,salvo=0,snapT=0,snaps=0;const snapN=[];let fireT=9,shot=false,filmed=false,raf=0,last=0,U=-1,wy0=null,V=0,acc=0,tur=0,turV=0,off=0,held=null,shake=0,idle=0,flying=false,key="",pitchA=0,pitchV=0,climbV=0,T=0,kickP=0,emitS=0,emitD=0,wet=0,visible=true;const carT=[-1,-1],zedT=zeds.map(()=>-1),zedW=[],cache=new WeakMap;
    const mixV=k=>VG[vA][k]+(VG[vB][k]-VG[vA][k])*vF;
    const css=(n,k,v)=>{let m=cache.get(n);m||cache.set(n,m={});m[k]!==v&&(m[k]=v,k[0]==="-"?n.style.setProperty(k,v):n.style[k]=v)};
    const tick=now=>{raf=0;const dt=Math.min(.05,(now-last)/1e3||.016);last=now;T+=dt;
      if(held){const lo=8+(vA||vB?Math.max(0,(phone?40:66)-mixV("T")):0),hi=h-H*.98;let want=held.y0+held.dy;const over=want>hi?want-hi:want<lo?want-lo:0;if(over)held.s0+=over*dt*14;off=tkClamp(want,lo,hi)-held.home;
        const to=tkClamp(held.s0+held.dy*TK_GAIN,L.top,L.top+L.len);held.s+=(to-held.s)*(1-Math.exp(-dt*22));window.scrollTo({top:held.s,behavior:"instant"})}else if(off){off*=Math.exp(-dt*5);Math.abs(off)<.3&&(off=0)}
      const sc=window.scrollY-L.top,inn=Math.max(0,sc),Ce=tkClamp(sc/Math.max(1,L.len-h)),want=Ce*(TK_STOPS-1);
      U=U<0||still?want:U+(want-U)*(1-Math.exp(-dt*(phone?14:10)));Math.abs(want-U)<.0015&&(U=want);
      const leave=still||!L.has?0:tkClamp((sc-(L.len-h))/h),lk=tkEase(leave);
      const hy=homeY(Ce);let ys=hy+(leave?0:off);if(held)held.home=hy;const home=ys;ys+=(L.cy-H/2-ys)*lk;
      const wy=inn+ys;if(wy0===null||Math.abs(wy-wy0)>h*1.5)wy0=wy;const dy=wy-wy0;wy0=wy;const v=dy/dt,V0=V;V+=(v-V)*(1-Math.exp(-dt*9));acc+=((V-V0)/dt-acc)*(1-Math.exp(-dt*8));
      const sp=tkClamp(Math.abs(V)/(h*1.1)),going=Math.abs(V)>12;idle=going||held?0:idle+dt;
      const seen=sc>-h&&sc<L.len+h*.1,calm=still?0:1;const over=sc>-h*.35&&sc<L.len+h*.6?"1":"";if(document.documentElement.dataset.tank!==over)document.documentElement.dataset.tank=over;
      /* gates: whatever has passed under one is the next vehicle */
      const Yt=Math.min(0,CT,LT,TT),Yb=Math.max(H,CT+CH,LT+LH,TT+TH);let st=0,cut=null;for(const[gy,to]of gates){const d=gy-wy;if(d<=Yt)st=to;else{if(d<Yb)cut=[d,to];break}}
      vF=cut?(Yb-cut[0])/(Yb-Yt):0;if(cut&&(still||leave)){if(vF>.5)st=cut[1];cut=null;vF=0}
      vA=st;vB=cut?cut[1]:st;veh=vF>.5?vB:vA;const chief=veh===1,limo=veh===2;
      /* steering: gentle S-bends that match the printed track marks */
      const mc=wy+H*.5,wv=calm*(1-lk),ph=mc/P*Math.PI*2,sx=Math.sin(ph)*TK_WEAVE*TW*wv,head=-Math.atan(Math.cos(ph)*TK_WEAVE*Math.PI*2/TK_PERIOD)*57.3*wv;
      /* cars */
      const front=wy+mixV("f"),back=mixV("r"),half=mixV("m");let climb=0,crunch=0;
      carEls.forEach((c,i)=>{const y=cars[i],near=Math.abs(y-wy)<h*2;css(c,"visibility",near?"visible":"hidden");if(!near)return;const ln=y+(phone?20:44),I=(front-ln)/(carW/2.5),t=tkClamp((I+1.75)/2.7),f=Math.round(t*11);
        const a=tkEase(tkClamp((front-y+carW*.35)/(carW*.55))),z=tkEase(tkClamp((wy+back-y)/(carW*.5)));climb=Math.max(climb,a*(1-z));kickP+=(a>0&&a<1?1:0)*sp*dt*0;
        const body=c.firstChild.nextSibling;css(body,"backgroundPosition",`${f/11*100}% 0`);css(body,"transform",`translate(-50%,-50%) translateY(${(t*carW*.1).toFixed(1)}px) rotate(${(TK_CARS[i].angle+t*4).toFixed(1)}deg) scale(${(1+t*.12).toFixed(3)},${(1+t*.05).toFixed(3)})`);css(c.firstChild,"opacity",tkClamp(t*1.6-.3).toFixed(2));
        const was=carT[i];carT[i]=t;if(was>=0&&t>was&&!still){const d=t-was,line=tkClamp(front-y,-carW*.4,carW*.45),k=carW/118;crunch+=d;
          if(d<.5){for(let n=tkRand(0,1)+d*120|0;n--;){const s=tkRand(-1,1);parts.puff({x:s*carW*.95+sx,y:y+line+tkRand(-14,10)*k,vx:(s*260+tkRand(-70,70))*k,vy:tkRand(-90,130)*k,r:tkRand(12,26)*k,to:tkRand(60,120)*k,life:tkRand(1,2.4),o:tkRand(.35,.8),c:n%3?"dust":"stone",front:n%3===0,wx:s*14})}
            const col=["#a9c3c8","#7f999e","#dcebee","#4a595c",TK_CARS[i].glass,TK_CARS[i].glass,TK_CARS[i].glass,"#161617","#232325","#8a1712","#d98a1a"];
            for(let n=tkRand(0,1)+d*260|0;n--;){const s=tkRand(-1,1),an=s<0?tkRand(2.3,3.9):tkRand(-.75,.85),q=tkRand(90,520)*k,j=Math.random()**3;parts.bit({x:s*carW*.95+sx,y:y+line+tkRand(-8,12)*k,vx:Math.cos(an)*q,vy:Math.sin(an)*q+tkRand(0,80)*k,vz:tkRand(80,340)*k,g:k,w:(1.8+j*22)*k,h:(1.4+j*9)*k,life:tkRand(1.4,3.4),c:col[n%col.length]})}}}});
      if(crunch)shake=Math.min(1,shake+crunch*2.6);shake*=Math.exp(-dt*5.5);if(shake<.01)shake=0;
      /* suspension: nose rears up over the car, dips under braking, squats under power */
      const nose=climb*11-climbV*0,trail=climb>0&&cars.some(y=>wy+half>y)?-1:1,tgt=calm*(nose*trail+tkClamp(acc/(h*14),-1,1)*3.2+(going?Math.sin(mc*.055)*.9+Math.sin(mc*.021)*.7:0));
      pitchV+=((tgt-pitchA)*95-pitchV*11)*dt;pitchA+=pitchV*dt;const buzz=calm*(1-lk)*(seen?(going?.35+sp*.55:.12):0),jx=Math.sin(T*83)*buzz+shake*tkRand(-2.5,2.5),jy=Math.cos(T*71)*buzz*.7-(fireT<.5?Math.sin(fireT/.5*Math.PI)*H*.022*Math.exp(-fireT*4):0),roll=calm*(1-lk)*((going?Math.sin(mc*.033)*.45:0)+climb*Math.sin(mc*.11)*1.6);
      move.style.transform=`translate3d(${(L.cx+sx+L.dx*lk).toFixed(2)}px,${ys.toFixed(2)}px,0) scale(${(1+(L.grow-1)*lk).toFixed(4)})`;
      pitch.style.transform=`perspective(${H*3}px) translate3d(${jx.toFixed(2)}px,${jy.toFixed(2)}px,${(climb*H*.075).toFixed(2)}px) rotateX(${pitchA.toFixed(3)}deg) rotate(${(head+roll).toFixed(3)}deg)`;
      {const so=TW*(.05+climb*.07),p=v=>v.toFixed(1)+"px",X="-90%";
        VE.forEach((x,i)=>{const on=i===vA||i===vB,sh=VS[i],{T:t,H:q}=VG[i];css(x,"visibility",on?"":"hidden");css(sh,"visibility",on?"":"hidden");if(!on){css(x,"clipPath","none");css(sh,"clipPath","none");return}
          css(sh,"transform",`translate(${(TW*(.035+climb*.05)).toFixed(1)}px,${so.toFixed(1)}px) rotate(${head.toFixed(2)}deg)`);
          if(!cut){css(x,"clipPath","none");css(sh,"clipPath","none")}
          else if(i===vB){css(x,"clipPath",`inset(${p(cut[0]-t)} ${X} -60% ${X})`);css(sh,"clipPath",`inset(${p(cut[0]-so-t)} ${X} -30% ${X})`)}
          else{css(x,"clipPath",`inset(-60% ${X} ${p(t+q-cut[0])} ${X})`);css(sh,"clipPath",`inset(-30% ${X} ${p(t+q-cut[0]+so)} ${X})`)}});
        /* the bride rides for the wedding only, and is back inside before the prom */
        const up=U>3.55&&U<4.6&&(vA===2||vB===2)?"1":"";bride.dataset.on!==up&&(bride.dataset.on=up)}
      handle.style.transform=`translate3d(${(L.cx+sx).toFixed(1)}px,${ys.toFixed(1)}px,0)`;css(handle,"visibility",leave>.02||!seen?"hidden":"visible");
      /* hand-off: the parked film takes over once it has a frame; until then the sprite waits on the bay, and it never rides the layer when that un-sticks */
      const parked=document.getElementById("parked"),gone=leave>=.999&&parked?.dataset.ready==="1"||still&&inn+ys+H>L.len;css(move,"visibility",gone||sc>L.len+h*TK_HOLD-8?"hidden":"");
      /* turret: heavy, geared traverse */
      const C=Math.round(U),aim=leave>.12?0:(C%2?-1:1)*(phone?11:38);turV+=((aim-tur)*16-turV*7.2)*dt;tur+=turV*dt;if(still)tur=0;if(leave>.12&&Math.abs(tur)<.02&&Math.abs(turV)<.02)tur=turV=0;
      const tr=`rotate(${tur.toFixed(3)}deg)`;for(const x of turrets)css(x,"transform",tr);for(const x of tshades)css(x,"transform",`translate(${TW*.035}px,${TW*.05}px) ${tr}`);
      const trC=`rotate(${(tur*TK_CHIEF.aim).toFixed(3)}deg)`;for(const x of cturrets)css(x,"transform",trC);css(ctshade,"transform",`translate(${TW*.035}px,${TW*.05}px) ${trC}`);
      const trL=`rotate(${(tur*TK_LIMO.aim).toFixed(3)}deg)`;for(const x of lturrets)css(x,"transform",trL);css(ltshade,"transform",`translate(${TW*.03}px,${TW*.04}px) ${trL}`);
      const trT=`rotate(${(tur*TK_TAC.aim).toFixed(3)}deg)`;css(tacTur,"transform",trT);css(tacTs,"transform",`translate(${TW*.022}px,${TW*.03}px) ${trT}`);
      /* gun: fast recoil, slow run-out */
      fireT+=dt;const rec=fireT<.045?fireT/.045:fireT<.9?Math.pow(1-tkClamp((fireT-.045)/.8),2.2):0;for(const x of barrels)css(x,"transform",`${tr} translateY(${(-rec*H*.05).toFixed(2)}px)`);css(cbarrel,"transform",`${trC} translateY(${(-rec*H*.05).toFixed(2)}px)`);
      const fl=fireT<.11?1-fireT/.11:0;for(const x of[flash,cflash]){css(x,"display",fl>0?"block":"none");if(fl>0){css(x,"opacity",fl.toFixed(2));css(x,"scale",(.7+Math.min(fireT,.2)*7).toFixed(2))}}
      /* finish wipes */
      const w=tkWork(U);css(fins.mud,"opacity",w.mud.toFixed(2));css(fins.mud,"display",w.mud>.01&&w.wash<1?"block":"none");css(fins.mud,"clipPath",`inset(${w.wash>0?(w.wash*100).toFixed(1):-20}% -80% -20% -80%)`);
      for(const[k,q]of[["primer",w.prime],["fresh",w.paint]]){css(fins[k],"display",q>0?"block":"none");css(fins[k],"clipPath",`inset(-20% -80% ${q<1?((1-q)*100).toFixed(1):-20}% -80%)`)}
      const jet=tkOn(w.wash)?[w.wash,"water"]:tkOn(w.prime)?[1-0,"primer",w.prime]:tkOn(w.paint)?[1,"paint",w.paint]:null,at=jet?(jet[2]??jet[0]):0;
      css(gantry,"opacity",jet?1:0);if(jet)css(gantry,"top",`${(at*100).toFixed(1)}%`);
      const pol=tkOn(w.polish);for(const x of polish){css(x,"display",pol?"block":"none");if(pol){const c=w.polish*130;css(x,"background",`linear-gradient(155deg,transparent ${(c-16).toFixed(1)}%,rgba(255,255,255,.55) ${(c-9).toFixed(1)}%,transparent ${(c-2).toFixed(1)}%)`);x.dataset.polish==="turret"&&css(x,"transform",tr)}}css(glints,"display",w.polish>.15&&w.polish<1?"block":"none");
      if(U>8&&U<12)$$("[data-bar]").forEach((x,i)=>{const q=[w.wash,w.prime,w.paint,w.polish][i];css(x,"transform",`scaleX(${q.toFixed(3)})`);const li=x.closest("li");css(li,"opacity",q>0?1:.5);const tick_=li.querySelector("[data-tick]");css(tick_,"opacity",q===1?1:0)});
      /* text and photo panels */
      const p0=Math.floor(U),g=U-p0,seg=a=>still?Math.round(tkClamp((g-a)/.35)):tkEase(tkClamp((g-a)/.35)),lv=p0+seg(phone?.32:.15),rv=p0+seg(phone?.32:.5); /* on a phone the photo and its words are one pair, so they change together */
      for(const[set,q]of[[left,lv],[right,rv]])set.forEach((x,i)=>{const d=i-q,on=Math.abs(d)<1;css(x,"visibility",on?"visible":"hidden");on&&css(x,"transform",`translate3d(0,${(d*100).toFixed(3)}%,0)`)});
      css(panes,"transform",shake&&!still?`translate3d(${(tkRand(-1,1)*shake*5).toFixed(1)}px,${(tkRand(-1,1)*shake*4).toFixed(1)}px,0)`:"none");
      /* pressed track marks */
      const rear=wy+H*.2;chunkEls.forEach((x,i)=>{const k=tkClamp((rear-i*P)/P);css(x,"visibility",k>0&&Math.abs((i+.5)*P-wy)<h+P?"visible":"hidden");css(x,"transform",`translate3d(0,${((k-1)*P).toFixed(1)}px,0)`);css(x.firstChild,"transform",`translate3d(0,${((1-k)*P).toFixed(1)}px,0)`)});
      /* film cameras pan with the tank */
      const cy=wy+H*.5;snaps=0;camEls.forEach(({x,pan,snap},i)=>{const near=Math.abs(cams[i]-wy)<h*1.4;css(x,"visibility",near?"visible":"hidden");if(!near)return;const a=Math.atan2((cams[i]-cy)*.85,LW*1.15)*57.3,f=tkClamp(Math.round((a+54)/9),0,12),r=(f*9-54)/57.3;css(pan,"backgroundPosition",`${f/12*100}% 0`);
        /* the flash sits on the lens. It goes off as soon as its camera is on screen with the tank coming, then every 2.8 s;
           never two within .4 s, so a fast scroll stays under three flashes a second */
        if(snap){css(snap,"left",`${(47+30*Math.cos(r)).toFixed(1)}%`);css(snap,"top",`${(28-20*Math.sin(r)).toFixed(1)}%`);const a=cams[i]-cy,on=cams[i]-inn,go=seen&&leave<.05&&a>-h*.35&&a<h*.75&&on>0&&on<h-12?"1":"";if(snap.dataset.go!==go){snap.dataset.go=go;snapN[i]=0}
          if(go){snaps++;if(now>=snapN[i]&&now-snapT>=400){snapT=now;snapN[i]=now+2800;for(const q of snap.children)q.animate([{opacity:0},{opacity:1,offset:.06},{opacity:1,offset:.24},{opacity:.45,offset:.5},{opacity:0}],{duration:520})}}}});
      flying=false;
      /* zombies: they shamble towards the Tactica, its bumper knocks each one flat and shoves it to the verge; reverse and they get back up */
      {const nose=wy+TT+TH*.965;zeds.forEach((z,i)=>{const near=Math.abs(z.y-wy)<h*1.5,x=zedEls[i];css(x,"visibility",near?"visible":"hidden");const gap=z.y-nose,to=gap<zC*.17?1:0;let t=zedT[i];const was=t;t=t<0||still||!near?to:tkClamp(t+(to?1:-1)*dt/.7);zedT[i]=t;t!==to&&(flying=true);const dn=t>.05?"1":"";x.dataset.down!==dn&&(x.dataset.down=dn);if(!near)return;
        if(was===0&&t>0){pitchV-=9;for(let n=9;n--;)parts.puff({x:z.x+sx+tkRand(-8,8),y:z.y+zC*.1,vx:z.s*tkRand(20,120)*TW/160,vy:tkRand(-10,60)*TW/160,r:tkRand(3,7)*TW/160+1,to:tkRand(20,44)*TW/160,life:tkRand(.5,1.2),o:tkRand(.3,.6),c:"stone",front:true})}
        const k=1-Math.pow(1-t,2.2),up=Math.sin(Math.min(1,t*1.2)*Math.PI),X=z.x+(z.s*(LW/2+zC*(phone?-.09:.1))-z.x)*k,Y=tkClamp(gap/h,0,1)*zM*-1.1*(1-k)+k*zC*(.12+i%3*.07);
        /* steps follow the clock and the closing distance, so a slow scroll still walks them */
        const f=t>0?8+Math.min(6,Math.floor(k*6.99))+(t>=1&&!still&&(T*1.7+i*.37)%1.9<.16?1:0):still?1:Math.floor(((T*.85+i*.31+gap/zM*.35)%1+1)%1*8);if(zedW[i]!==f){zedW[i]=f;x.firstElementChild.style.backgroundPosition=`${-(f%8)*zC}px ${-(z.v*2+(f>>3))*zC}px`}
        css(x,"transform",`translate(${X.toFixed(1)}px,${Y.toFixed(1)}px) scale(${(1+up*.16).toFixed(3)})`)})}
      /* reflections slide as the viewpoint moves */
      pudEls.forEach((x,i)=>{const near=Math.abs(puds[i].y-wy)<h*1.3;css(x,"visibility",near?"visible":"hidden");near&&css(x.lastChild.firstChild,"transform",`translate3d(0,${(((puds[i].y-inn)/h-.5)*-46-18).toFixed(2)}%,0)`)});
      for(const x of lights)css(x,"opacity",(tkClamp((.7-Math.abs(U-6.5))*4)*.9*(1-lk)).toFixed(2));
      css(hint,"opacity",!usedRef.v&&seen&&sc>0&&U<(phone?.35:.7)&&!held&&!vA&&!vB?1:0);
      /* instrument strip: stop, ground, speed (tops out at 30 mph for the Abbot, 27 for the Chieftain, 20 for the Tank Limo), distance at the tank's own scale */
      css(hud,"opacity",still&&sc>L.len-h*.5?0:(1-lk).toFixed(2));if(seen){txt(hudT,NM[veh]);specs.forEach((x,i)=>css(x,"display",i===veh?phone?"grid":"flex":"none"));css(hudF,"display",chief?"inline":"none");txt(hudN,tkPad(C+1,2));txt(hudS,names[C]);txt(hudG,GN[grounds.reduce((a,q)=>wy+H*.6>q[0]?q[1]:a,"grass")]);txt(hudV,tkPad(still?0:Math.round([30,27,20,30][veh]*(1-Math.exp(-Math.abs(V)/(h*.9)))),2));txt(hudD,tkPad(Math.round(Math.max(0,wy)/(H/6.577)),3))}
      /* exhaust, dust and thrown dirt */
      if(!still&&seen&&visible&&leave<.98){const k=TW/160*(1+(L.grow-1)*lk),kind=grounds.reduce((a,q)=>wy+H*.6>q[0]?q[1]:a,"grass"),G=TK_GROUND[kind],rad=(head)*Math.PI/180,loc=(x,y)=>{const a=(x-.5)*TW,c=(y-.5)*H;return[L.cx-L.fx+0+sx+L.dx*lk+(a*Math.cos(rad)-c*Math.sin(rad))*(1+(L.grow-1)*lk),wy+H*.5+(a*Math.sin(rad)+c*Math.cos(rad))]};
        const ox=L.fx-L.fw/2;const load=tkClamp(Math.abs(acc)/(h*7)),moved=Math.min(Math.abs(dy),h*.5);
        if(shot){shot=false;const q=tur*(chief?TK_CHIEF.aim:1)*Math.PI/180,A=q+rad,R=chief?TK_CHIEF.len*PXM*CK:.655*H,[x,y]=loc(.5-Math.sin(q)*R/TW,(chief?(CT+TK_CHIEF.piv*CH)/H:.333)+Math.cos(q)*R/H),X=x-(L.cx-L.fx)+ox,ux=-Math.sin(A),uy=Math.cos(A);
          for(let n=0;n<34;n++){const side=n%3?(n%2?1:-1):0,v=tkRand(60,side?300:380)*k,j=tkRand(-.35,.35),ax=side?side*uy+ux*(.25+j):ux+uy*j*.6,ay=side?-side*ux+uy*(.25+j):uy-ux*j*.6;
            parts.puff({x:X+ax*4*k,y:y+ay*4*k,vx:ax*v,vy:ay*v,r:tkRand(6,13)*k,to:tkRand(46,96)*k,life:tkRand(1.1,3),o:tkRand(.45,.9),c:n%5?"grey":"stone",front:true,wx:8*k,wy:-10*k,drag:3.1})}
          for(let n=0;n<22;n++){const an=n/22*6.283+tkRand(-.1,.1),v=tkRand(150,330)*k;parts.puff({x:X+Math.cos(an)*10*k,y:y+Math.sin(an)*10*k,vx:Math.cos(an)*v,vy:Math.sin(an)*v,r:tkRand(5,10)*k,to:tkRand(26,50)*k,life:tkRand(.6,1.3),o:tkRand(.2,.45)*Math.min(1,G.amt*2+.3),c:G.dust,front:false,drag:3.6})}}
        /* a tap on the Tank Limo throws petals instead of firing */
        if(petals){petals=0;const[x,y]=loc(.5,(LT+TK_LIMO.piv*LH)/H);for(let n=110;n--;){const an=tkRand(0,6.283),q=tkRand(30,210)*k,w=tkRand(3.4,6.6)*k+1;parts.bit({x:x-(L.cx-L.fx)+ox+Math.cos(an)*8*k,y:y+Math.sin(an)*8*k,vx:Math.cos(an)*q,vy:Math.sin(an)*q,vz:tkRand(140,330)*k,g:k*.55,w,h:w*.72,life:tkRand(1.8,3.6),c:TK_PETALS[n%5]})}}
        /* a tap on the Tactica fires its smoke dischargers: thrown forward and out, never the gun */
        if(salvo){salvo=0;for(const[px,py,s]of TK_TAC.tubes)for(let t=0;t<4;t++){const an=1.57-s*(.52+(t-1.5)*.58)+rad,q=tkRand(230,300)*k,[x,y]=loc(.5+(px/100-.5)*TX/TW,(TT+py/100*TH)/H),X=x-(L.cx-L.fx)+ox;
          for(let n=0;n<7;n++){const j=.45+n*.1;parts.puff({x:X+Math.cos(an)*6*k,y:y+Math.sin(an)*6*k,vx:Math.cos(an)*q*j+tkRand(-14,14)*k,vy:Math.sin(an)*q*j+tkRand(-14,14)*k,r:tkRand(4,8)*k+1,to:tkRand(34,74)*k,life:tkRand(1.6,3.4),o:tkRand(.45,.85),c:n%4?"stone":"grey",front:true,wx:7*k,wy:-8*k,drag:2.5})}}}
        /* standing water: thrown sideways as the tracks go in */
        puds.forEach(q=>{const z=q.w*LW*.7,nr=tkClamp(1-Math.abs(wy+H*.86-q.y)/z)+tkClamp(1-Math.abs(wy+H*.45-q.y)/z)*.6;if(!nr||!going)return;
          wet+=moved*nr*.34;while(wet>=1){wet--;const s=q.x<0?-1:1,o=Math.random()<.75?s:-s,yy=q.y+tkRand(-.6,.6)*z,v=tkRand(60,230)*k*(.45+sp);
            parts.bit({x:o*TW*.42+sx,y:yy,vx:o*v,vy:tkRand(-70,70)*k,vz:tkRand(60,210)*k,g:k,w:tkRand(1,3.4)*k+.6,h:tkRand(1,3)*k+.6,life:tkRand(.5,1.1),c:Math.random()<.4?"#cfd6d6":"#7b6146",o:.85});
            Math.random()<.4&&parts.puff({x:o*TW*.4+sx,y:yy,vx:o*v*.7,vy:tkRand(-20,20)*k,r:tkRand(4,8)*k,to:tkRand(18,36)*k,life:tkRand(.35,.8),o:tkRand(.2,.45),c:Math.random()<.5?"water":"mud",front:true,wy:0})}});
        emitS+=(dt*(going?14+sp*18+load*22:idle<6?6:0)*(chief?1.5:1)+moved*.03)*(veh===3?.45:1);
        while(emitS>=1){emitS--;const f=Math.random(),es=Math.random()<.5?-1:1,[x,y]=chief?loc(.5+es*1.47*PXM*CK/TW,(CT+TK_CHIEF.ex*CH)/H):limo?loc(.5+TK_LIMO.exX*PXM*LI/TW,(LT+TK_LIMO.ex*LH)/H):veh===3?loc(.5-.24*TX/TW,(TT+.03*TH)/H):loc(.9,.52),black=load>.35||shake>.2;parts.puff({x:x-(L.cx-L.fx)+ox,y:y-dy*f,vx:(chief?es*tkRand(8,34):tkRand(26,58))*k,vy:(chief?tkRand(-58,-22):tkRand(-34,-6))*k-V*.05,r:tkRand(5,9)*k+2,to:tkRand(38,72)*k+9,life:tkRand(1.5,3.2),o:black?tkRand(.7,1):going?tkRand(.5,.8):tkRand(.28,.45),c:black?"dark":"grey",front:true,wx:9*k,wy:-20*k,drag:2.6})}
        if(going&&leave<.4){emitD+=moved*.06*G.amt*2+dt*sp*8*G.amt;while(emitD>=1){emitD--;const s=Math.random()<.5?-1:1,f=Math.random(),r0=V>0?tkRand(.08,.3):tkRand(.7,.92),r=veh?(VG[veh].r+(r0-.08)/.84*(VG[veh].f-VG[veh].r))/H:r0,[x,y]=loc(.5+s*.38,r);parts.puff({x:x-(L.cx-L.fx)+ox,y:y-dy*f,vx:s*tkRand(10,50)*k,vy:-Math.sign(V)*tkRand(0,30)*k,r:tkRand(6,12)*k,to:tkRand(26,58)*k,life:tkRand(.8,1.9),o:tkRand(.35,.8)*Math.min(1,G.amt*2),c:G.dust,front:Math.random()<.35,wx:s*6})
            if(Math.random()<G.n*.8)for(let n=1+Math.random()*2*G.n|0;n--;){const an=(V>0?-1.57:1.57)+tkRand(-.8,.8)+s*.35,q=tkRand(40,190)*k*(.5+sp),z=Math.random()**2;parts.bit({x:x-(L.cx-L.fx)+ox+tkRand(-5,5)*k,y:y-dy*f,vx:Math.cos(an)*q,vy:Math.sin(an)*q,vz:tkRand(50,190)*k,g:k,w:(1.6+z*7)*k+.6,h:(1.3+z*5)*k+.6,life:tkRand(.7,1.7),c:G.clods[Math.random()*G.clods.length|0]})}}}
        if(jet)for(let n=7;n--;){const px=tkRand(.02,.98),[x,y]=loc(px,at),c=jet[1],X=x-(L.cx-L.fx)+ox;parts.puff({x:X,y,vx:tkRand(-22,22)*k,vy:tkRand(30,120)*k,r:tkRand(4,8)*k,to:tkRand(22,42)*k,life:tkRand(.35,.8),o:tkRand(.25,.5),c,front:true,wy:0});c==="water"&&n%2&&parts.bit({x:X,y:y+4*k,vx:tkRand(-90,90)*k,vy:tkRand(20,170)*k,vz:tkRand(30,150)*k,g:k,w:tkRand(1,3)*k+.5,h:tkRand(1,3)*k+.5,life:tkRand(.3,.7),c:"#e6f4fb",o:.8})}}
      parts.draw(dt,inn,T);
      const nx={c:C,passed:Math.abs(U-9)<.3,party:C===4&&seen&&sc>0&&leave===0};const nk=JSON.stringify(nx);if(nk!==key){key=nk;setUi(nx)}
      const settle=U!==want||Math.abs(V)>1||Math.abs(aim-tur)>.02||Math.abs(turV)>.05||Math.abs(pitchV)>.02||off||held||shake||flying;
      if(visible&&!document.hidden&&(settle||parts.busy||(seen&&!still&&(idle<6||snaps))||jet&&!still))kick();else last=0};
    const fire=()=>{if(veh===2&&!still){if(T-petT>.7){petT=T;petals=1;poke()}return}if(veh===3&&!still){if(T-smokeT>1.6){smokeT=T;salvo=1;pitchV-=16;poke()}return}if(still||fireT<1.1||window.scrollY-L.top>L.len-h*.9)return;fireT=0;shot=true;shake=Math.min(1,shake+.45);pitchV+=46;poke()};
    const pace=tkTicker(tick),kick=pace.kick,poke=()=>{idle=0;kick()},roll=()=>{idle=0;pace.scroll()},usedRef={v:used};
    /* hold the tank and drag: it stays under the finger while the route scrolls beneath it */
    const down=ev=>{if(ev.button)return;ev.preventDefault();handle.setPointerCapture(ev.pointerId);const home=homeY(tkClamp((window.scrollY-L.top)/Math.max(1,L.len-h)));held={id:ev.pointerId,y:ev.clientY,dy:0,y0:home+off,home,s0:window.scrollY,s:window.scrollY,t:performance.now(),far:0};handle.dataset.held="1";poke()};
    const drag=ev=>{if(held&&ev.pointerId===held.id){held.dy=ev.clientY-held.y;held.far=Math.max(held.far,Math.abs(held.dy));if(Math.abs(held.dy)>12&&!usedRef.v){usedRef.v=true;setUsed(true)}poke()}};
    const up=ev=>{if(held&&ev.pointerId===held.id){const tap=ev.type==="pointerup"&&held.far<7&&performance.now()-held.t<400;held=null;if(tap){fire();usedRef.v||(usedRef.v=true,setUsed(true))}delete handle.dataset.held;poke()}};
    handle.addEventListener("pointerdown",down);handle.addEventListener("pointermove",drag);for(const k of["pointerup","pointercancel","lostpointercapture"])handle.addEventListener(k,up);
    jump.fire=fire;jump.current=n=>{window.scrollTo({top:L.top+tkClamp(Math.round(U)+n,0,TK_STOPS-1)*J+2,behavior:still?"instant":"smooth"})};
    const io=new IntersectionObserver(es=>{visible=es[es.length-1].isIntersecting;visible&&poke()},{rootMargin:"20% 0px 120% 0px"});io.observe(el);
    const ro=new ResizeObserver(measure);ro.observe(document.body);ro.observe(pin);measure();
    window.addEventListener("scroll",roll,{passive:true});window.addEventListener("resize",measure);document.addEventListener("visibilitychange",poke);
    return()=>{io.disconnect();ro.disconnect();pace.stop();window.removeEventListener("scroll",roll);delete document.documentElement.dataset.tank;window.removeEventListener("resize",measure);document.removeEventListener("visibilitychange",poke);handle.removeEventListener("pointerdown",down);handle.removeEventListener("pointermove",drag);for(const k of["pointerup","pointercancel","lostpointercapture"])handle.removeEventListener(k,up)}
  },[still,dim.h,dim.vw,zhOn]);
  /* the words of a stop always fit their tile: trim the paragraph by whole lines, then drop the quieter parts one at a time */
  const fit=b.useCallback(all=>{const host=root.current;if(!host)return;
    for(const W of host.querySelectorAll(".tf-words")){const B=W.firstElementChild,P=B.querySelector(".tf-words-p"),key=`${W.clientWidth}x${W.clientHeight}|${B.textContent.length}`;
      if(!all&&W.dataset.fitKey===key)continue;W.dataset.fitKey=key;const cs=getComputedStyle(W),room=W.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom);
      for(let lv=0;lv<6;lv++){W.dataset.fit=lv;B.style.removeProperty("--lines");const over=B.offsetHeight-room;if(over<=0)break;
        if(lv<2){const lh=parseFloat(getComputedStyle(P).lineHeight)||24,keep=Math.round(P.offsetHeight/lh)-Math.ceil(over/lh);if(keep>=(lv?2:3)){B.style.setProperty("--lines",keep);break}}}}},[]);
  b.useLayoutEffect(()=>{fit()});
  b.useEffect(()=>{let live=!0;document.fonts?.ready?.then(()=>{live&&fit(!0)});return()=>{live=!1}},[fit]);
  const words=Y=>{const T=Fr[Y],I=svc.find(q=>q.slug===T.slug),n=wo.indexOf(T.group),cost=/£/.test(I.priceFrom)?`${I.priceFrom} ${I.priceUnit}`:e(`Quoted ${I.priceUnit}`,I.priceFrom);
    return u.jsx("div",{className:"tf-words flex h-full flex-col justify-center px-5 md:px-12 lg:px-20",style:{background:e4[n]},children:u.jsxs("div",{className:"max-w-md mx-auto w-full",children:[
      u.jsxs("p",{className:"tf-label",children:[u.jsx("b",{children:tkPad(Y+1,2)}),u.jsx("span",{children:e(...T.group.name)})]}),
      u.jsx("h3",{children:I.navTitle}),u.jsx("p",{className:"tf-price",children:cost}),
      u.jsx("p",{className:"tf-words-p",children:e(...TK_SAY[T.slug])}),
      u.jsxs("div",{className:"tf-words-asks hidden md:block",children:[u.jsx("p",{className:"tf-label mt-6 mb-2",children:e("People ask us for","常见需求")}),u.jsx("ul",{className:"tf-asks",children:T.asks.map(q=>u.jsx("li",{children:e(`“${q[0]}”`,`“${q[1]}”`)},q[0]))})]}),
      u.jsxs("div",{className:"tf-words-go",children:[u.jsxs("button",{type:"button",className:"tf-btn",onClick:()=>tkConfigure(T.slug),children:[e("Configure","定制方案"),u.jsx(TfIco,{d:"arrow",s:16})]}),u.jsx(ct,{href:`/services/${T.slug}`,className:"tf-btn tf-btn--more",children:phone?e("Details","详情"):e("More details","了解详情")})]})]})})};
  const photo=Y=>{const T=svc.find(q=>q.slug===Fr[Y].slug),I=u.jsx("img",{src:tkUp?$r(T.heroImage,!0):void 0,alt:T.navTitle,decoding:"async",loading:Y<2?"eager":"lazy",className:"h-full w-full object-cover"});
    if(Fr[Y].slug==="restoration")return u.jsxs("div",{className:"relative h-full",children:[I,u.jsx("ol",{className:"absolute inset-x-0 top-0 grid grid-cols-2 gap-x-5 gap-y-3 bg-black/75 px-5 py-4 md:gap-y-5 md:px-8 md:py-7",style:{paddingTop:phone?80:76},children:[e("Pressure wash","高压清洗"),e("Red primer","红色底漆"),e("Fresh paint","全新喷漆"),e("Polish","抛光")].map(q=>u.jsxs("li",{className:"text-sm font-semibold md:text-lg text-foreground",children:[u.jsxs("span",{className:"flex justify-between",children:[q,u.jsx("span",{"data-tick":!0,className:"text-primary",style:{opacity:0},children:"✓"})]}),u.jsx("span",{className:"mt-1.5 block h-1 bg-white/15 md:h-1.5",children:u.jsx("span",{"data-bar":!0,className:"block h-full origin-left bg-primary",style:{transform:"scaleX(0)"}})})]},q))})]});
    return Fr[Y].slug!=="section-h"?I:u.jsxs("div",{className:"relative h-full",children:[I,u.jsx("div",{className:"absolute inset-0 grid place-items-center bg-black/35",style:phone?{paddingTop:74}:void 0,children:phone?u.jsx("div",{className:"tk-badge",children:u.jsx(JR,{passed:ui.passed})}):u.jsx(JR,{passed:ui.passed})})]})};
  const col=(side,pick)=>u.jsx("div",{className:"relative h-full w-full overflow-hidden",children:Fr.map((I,n)=>u.jsx("div",{"data-slot":side,inert:n!==ui.c,className:"tk-slot absolute inset-0 overflow-hidden",style:{transform:`translate3d(0,${n*100}%,0)`,visibility:n?"hidden":"visible"},children:Math.abs(n-ui.c)<3?pick(n):null},I.slug))});
  const L=n=>phone||n%2?photo(n):words(n),R=n=>phone?words(n):n%2?words(n):photo(n);
  const awake=tkUseAwake(),im=(n,p={})=>u.jsx("img",{src:awake?`./tank/${n}.webp`:void 0,alt:"",draggable:!1,decoding:"async",...p});
  const marks=n=>{const[a,z]=wheels.map(q=>tkClamp((q-n*P)/P)),pic=(src,t,m)=>m>t&&im(src,{className:"absolute inset-0 h-full w-full max-w-none",style:t>0||m<1?{clipPath:`inset(${t*100}% 0 ${(1-m)*100}% 0)`}:void 0},src+t);return[pic("track-marks",0,a),pic("tyre-marks",a,z),pic("track-marks",z,1)]};
  const zed=(z,n)=>u.jsx("div",{className:"tk-zed absolute h-0 w-0 pointer-events-none","aria-hidden":"true",style:{zIndex:14,top:z.y,left:phone?LW/2:"50%"},children:u.jsx("div",{"data-zed":!0,className:"absolute h-0 w-0",children:u.jsx("i",{style:{width:zC,height:zC,left:-zC/2,top:-zC/2,backgroundSize:`${zC*8}px ${zC*8}px`}})})},"z"+n);
  const edge=(on,k)=>({left:phone?LW+k:`calc(50% ${on?"-":"+"} ${LW/2+k}px)`}),cw=[78,112,178][tier];
  return u.jsxs("section",{id:"services",className:"border-b border-border",children:[
    u.jsxs("div",{className:"tf-wrap tf-intro",children:[u.jsxs("div",{className:"tf-head","data-rv":!0,children:[u.jsx("h2",{className:"tf-h2",children:e("What you can do","可以做什么")})]}),u.jsx("nav",{className:"tf-jump","data-rv":!0,"aria-label":e("Service groups","服务分类"),children:wo.map(Y=>u.jsxs("a",{href:`#${Y.id}`,children:[e(...Y.name),u.jsx("i",{children:Y.stops.length})]},Y.id))})]}),
    u.jsxs("div",{ref:root,className:"relative z-[5] border-t border-border",style:{height:`calc(${(TK_STOPS-1)*TK_LONG+1} * (100svh - 4rem))`},children:[
      wo.map(Y=>u.jsx("div",{id:Y.id,className:"absolute left-0 h-px w-px scroll-mt-16",style:{top:Fr.findIndex(q=>q.group===Y)*J}},Y.id)),
      u.jsxs("div",{"data-panes":!0,className:"sticky top-16 flex h-[calc(100svh-4rem)] flex-col overflow-hidden pl-[4.5rem] md:flex-row md:pl-0",children:[u.jsx("div",{className:"h-[45%] md:h-full md:flex-1",children:col("l",L)}),u.jsx("div",{className:"hidden md:block md:w-36 lg:w-44 md:shrink-0"}),u.jsx("div",{className:"h-[55%] md:h-full md:flex-1",children:col("r",R)})]}),
      u.jsxs("div",{className:"absolute inset-y-0 left-0 w-[4.5rem] md:left-1/2 md:w-36 lg:w-44 md:-translate-x-1/2 z-10 pointer-events-none overflow-hidden border-x border-black/60","aria-hidden":"true",children:[
        grounds.map(([Y,T],n)=>{const bg={backgroundImage:`url(./tank/ground-${T}.webp)`,backgroundSize:"100% auto"},end=grounds[n+1]?grounds[n+1][0]+90:S;return u.jsxs(b.Fragment,{children:[u.jsx("div",{className:"absolute inset-x-0",style:{...bg,top:n?Y+90:0,height:end-(n?Y+90:0),backgroundPosition:n?"0 -90px":"0 0"}}),n>0&&u.jsx("div",{className:"tk-blend absolute inset-x-0",style:{...bg,top:Y,height:91}})]},n)}),
        Array.from({length:chunks},(Y,n)=>{const g=grounds.reduce((a,q)=>(n+.5)*P>q[0]?q[1]:a,"grass");return u.jsx("div",{"data-chunk":!0,className:"absolute left-1/2 overflow-hidden",style:{top:n*P,height:P,width:TW,marginLeft:-TW/2,visibility:"hidden",opacity:TK_GROUND[g].mark},children:u.jsx("div",{className:"relative h-full w-full",children:marks(n)})},n)}),
        puds.map((q,n)=>{const w=q.w*LW;return u.jsxs("div",{"data-puddle":!0,className:"absolute",style:{left:`calc(50% + ${q.x*LW-w/2}px)`,top:q.y-w*.7,width:w,height:w*1.4,transform:n%2?"scaleX(-1)":void 0},children:[im(`puddle-wet-${q.i}`,{className:"absolute inset-0 h-full w-full max-w-none",style:{scale:"1.12"}}),u.jsx("div",{className:"tk-pud absolute inset-0 overflow-hidden",style:{maskImage:`url(./tank/puddle-${q.i}.webp)`,WebkitMaskImage:`url(./tank/puddle-${q.i}.webp)`},children:u.jsx("div",{className:"tk-sky absolute inset-x-0"})})]},"p"+n)}),
        u.jsx("div",{className:"tk-verge absolute inset-0"})]}),
      cars.map((Y,n)=>u.jsxs("div",{"data-car":!0,"aria-hidden":"true",className:"absolute z-10 h-0 w-0 pointer-events-none",style:{top:Y,left:phone?LW/2:"50%"},children:[im("debris",{className:"absolute max-w-none",style:{width:carW*2.5,left:-carW*1.25,top:-carW*.95,opacity:0}}),u.jsx("div",{className:"tk-car absolute left-0 top-0",style:{width:carW,height:carW*577/300,backgroundImage:`url(./tank/${TK_CARS[n].name}-crush.webp)`,backgroundSize:"1200% 100%"}})]},n)),
      zeds.map(zed),
      cams.map((Y,n)=>{const l=n%2===0&&!phone;return u.jsx("div",{"data-cam":!0,"aria-hidden":"true",className:"tk-cam absolute z-20 h-0 w-0 pointer-events-none",style:{top:Y,...edge(l,phone?-6:l?cw*.2:-cw*.05)},children:u.jsxs("div",{className:"absolute",style:{width:cw,height:cw,left:-cw/2,top:-cw/2,transform:l?void 0:"scaleX(-1)"},children:[u.jsx("i",{className:"tk-pool"}),u.jsx("div",{"data-pan":!0,className:"tk-pan absolute inset-0"}),!still&&u.jsxs("div",{"data-snap":!0,className:"tk-snap",children:[u.jsx("i",{className:"tk-snap-wash"}),u.jsx("i",{className:"tk-snap-glow"}),u.jsx("i",{className:"tk-snap-star"})]})]})},n)}),
      gates.map(([Y,to],n)=>u.jsxs("div",{"aria-hidden":"true",className:"tk-gate absolute z-20 pointer-events-none",style:{top:Y,left:phone?0:`calc(50% - ${LW/2}px)`,width:LW},children:[u.jsx("i",{}),u.jsx("span",{children:to===1?e("Fast & Furious 6","《速度与激情6》"):to===2?e("Tank Limo","坦克礼车"):to===3?"Tactica":e("Cut","卡")})]},"g"+n)),
      u.jsx("div",{className:"absolute inset-x-0 top-0 z-[15] pointer-events-none tk-clipx",style:{height:`calc(${(TK_STOPS-1)*TK_LONG+2+TK_HOLD} * (100svh - 4rem))`},children:u.jsxs("div",{"data-pin":!0,className:"sticky top-16 h-[calc(100svh-4rem)]",children:[
        u.jsx("canvas",{"aria-hidden":"true",className:"absolute top-0 max-w-none"}),
        u.jsx("div",{"data-move":!0,"aria-hidden":"true",className:"tk-move absolute left-0 top-0",style:{width:TW,height:H,marginLeft:-TW/2},children:u.jsxs("div",{className:"absolute inset-0",children:[
          u.jsx("div",{"data-wash":!0,className:"tk-wash absolute",style:{left:TW/2-TX*2.1,width:TX*4.2,top:TT-TH*.35,height:TH*1.7,opacity:0}}),
          im("tank-shadow",{"data-shade":!0,className:"absolute inset-0 h-full w-full"}),
          im("chief-shadow",{"data-cshade":!0,className:"absolute max-w-none",style:{left:(TW-CW)/2,top:CT,width:CW,height:CH,visibility:"hidden"}}),
          im("limo-shadow",{"data-lshade":!0,className:"absolute max-w-none",style:{left:(TW-LX)/2,top:LT,width:LX,height:LH,visibility:"hidden"}}),
          im("tac-shadow",{"data-tacshade":!0,className:"absolute max-w-none",style:{left:(TW-TX)/2,top:TT,width:TX,height:TH,visibility:"hidden"}}),
          u.jsxs("div",{"data-pitch":!0,className:"tk-pitch absolute inset-0",children:[u.jsxs("div",{"data-abbot":!0,className:"absolute inset-0",children:[
            im("headlights",{"data-lights":!0,className:"absolute max-w-none",style:{width:"190%",left:"-45%",top:"86%",opacity:0}}),
            TK_FIN.map(k=>u.jsxs("div",{"data-fin":k,className:"absolute inset-0",style:{display:k==="clean"?"block":"none"},children:[im(`tank-hull-${k}`,{className:"absolute inset-0 h-full w-full"}),im("turret-shadow",{"data-tshade":!0,className:"tk-tur absolute inset-0 h-full w-full"}),im(`tank-turret-${k}`,{"data-barrel":!0,className:"tk-tur tk-barrel absolute inset-0 h-full w-full"}),im(`tank-turret-${k}`,{"data-turret":!0,className:"tk-tur tk-body absolute inset-0 h-full w-full"})]},k)),
            u.jsx("div",{"data-turret":!0,className:"tk-tur absolute inset-0",children:u.jsx("i",{"data-flash":!0,className:"tk-flash"})}),
            ["hull","turret"].map(k=>u.jsx("div",{"data-polish":k,className:"tk-tur absolute inset-0",style:{display:"none",maskImage:`url(./tank/tank-${k}-fresh.webp)`,WebkitMaskImage:`url(./tank/tank-${k}-fresh.webp)`,maskSize:"100% 100%",WebkitMaskSize:"100% 100%"}},k)),
            u.jsx("div",{"data-glints":!0,style:{display:"none"},children:[[22,24],[74,31],[38,52],[80,74],[20,80]].map(([g,y],v)=>u.jsx("span",{className:"tft-glint absolute block h-7 w-7 md:h-12 md:w-12",style:{left:`${g}%`,top:`${y}%`,animationDelay:`${v*.23}s`}},g))})]}),
            u.jsxs("div",{"data-alt":!0,className:"tk-alt absolute",style:{left:(TW-CW)/2,top:CT,width:CW,height:CH,visibility:"hidden"},children:[im("chief-hull",{className:"absolute inset-0 h-full w-full"}),im("chief-turret-shadow",{"data-ctshade":!0,className:"tk-ctur absolute inset-0 h-full w-full"}),im("chief-turret",{"data-cbarrel":!0,className:"tk-ctur tk-cbarrel absolute inset-0 h-full w-full"}),im("chief-turret",{"data-cturret":!0,className:"tk-ctur tk-cbody absolute inset-0 h-full w-full"}),u.jsx("div",{"data-cturret":!0,className:"tk-ctur absolute inset-0",children:u.jsx("i",{"data-cflash":!0,className:"tk-flash"})})]}),
            u.jsxs("div",{"data-limo":!0,className:"tk-limo absolute",style:{left:(TW-LX)/2,top:LT,width:LX,height:LH,visibility:"hidden"},children:[im("limo-hull",{className:"absolute inset-0 h-full w-full"}),im("limo-turret-shadow",{"data-ltshade":!0,className:"tk-ltur absolute inset-0 h-full w-full"}),
              u.jsxs("div",{"data-lturret":!0,className:"tk-ltur absolute inset-0",children:[im("limo-turret",{className:"absolute inset-0 h-full w-full"}),u.jsxs("div",{"data-bride":!0,className:"tk-bride",style:{left:TK_LIMO.bride[0]+"%",top:TK_LIMO.bride[1]+"%",width:TK_LIMO.bride[2]+"%",height:TK_LIMO.bride[3]+"%"},children:[im("limo-bride"),im("limo-veil",{className:"tk-veil"}),im("limo-arm",{className:"tk-arm"})]})]})]}),
            u.jsxs("div",{"data-tac":!0,className:"absolute",style:{left:(TW-TX)/2,top:TT,width:TX,height:TH,visibility:"hidden"},children:[im("headlights",{"data-lights":!0,className:"absolute max-w-none",style:{width:"190%",left:"-45%",top:"90%",opacity:0}}),im("tac-hull",{className:"absolute inset-0 h-full w-full"}),
              TK_TAC.slots.map(([x,y],n)=>u.jsxs("div",{"data-roofb":!0,className:"tk-roofb",style:{left:x+"%",top:y+"%","--on":1,"--reach":phone?"250px":"560px","--d":`${-n*.47}s`,"--p":`${n%3?-.6:0}s`},children:[(n===0||n===3)&&u.jsx("i",{className:"tk-beam"}),im("beacon-top-0",{className:"tk-bt",style:{width:.56*PXM*BK}}),im("beacon-top-1",{className:"tk-bt tk-blink",style:{width:.56*PXM*BK}}),u.jsx("i",{className:"tk-halo"})]},n)),
              im("tac-turret-shadow",{"data-tacts":!0,className:"tk-ttur absolute inset-0 h-full w-full"}),im("tac-turret",{"data-tacturret":!0,className:"tk-ttur absolute inset-0 h-full w-full"})]}),
            u.jsx("div",{"data-gantry":!0,className:"absolute h-0",style:{left:"-22%",right:"-22%",opacity:0},children:im("gantry",{className:"tk-gantry absolute left-0 w-full max-w-none"})})]})]})}),
        u.jsx("canvas",{"aria-hidden":"true",className:"absolute top-0 max-w-none"}),
        u.jsx("div",{"data-handle":!0,role:"slider",tabIndex:0,"aria-orientation":"vertical","aria-label":e("Drive the tank through our services","驾驶坦克浏览各项服务"),"aria-valuemin":1,"aria-valuemax":TK_STOPS,"aria-valuenow":ui.c+1,"aria-valuetext":svc.find(q=>q.slug===Fr[ui.c].slug)?.navTitle,onKeyDown:q=>{const d={ArrowDown:1,ArrowRight:1,PageDown:1,ArrowUp:-1,ArrowLeft:-1,PageUp:-1}[q.key];d?(q.preventDefault(),jump.current(d)):(q.key==="Enter"||q.key===" ")&&(q.preventDefault(),q.repeat||jump.fire?.())},className:"tk-handle absolute left-0 top-0",style:{width:TW*.96,height:H,marginLeft:-TW*.48},children:u.jsxs("span",{"data-hint":!0,className:"tk-hint",children:[u.jsx("svg",{viewBox:"0 0 12 20",width:"9",height:"15",fill:"none",stroke:"currentColor",strokeWidth:"2.2",strokeLinecap:"round",strokeLinejoin:"round","aria-hidden":"true",children:u.jsx("path",{d:"M2 7l4-4 4 4M2 13l4 4 4-4"})}),e("Drag, or tap to fire","拖动，或轻点开炮")]})})]})}),
      /* the readout: above the gates, barriers and cameras, which stand over the vehicles */
      u.jsx("div",{className:"absolute inset-x-0 top-0 pointer-events-none",style:{zIndex:25,height:`calc(${(TK_STOPS-1)*TK_LONG+2+TK_HOLD} * (100svh - 4rem))`},children:u.jsx("div",{className:"sticky top-16 h-[calc(100svh-4rem)]",children:
        u.jsxs("div",{"data-hud":!0,className:"tf-dash","aria-hidden":"true",children:[u.jsxs("div",{className:"tf-hud",children:[u.jsxs("span",{children:[u.jsx("em",{className:"tf-hud-x",children:e("Stop ","站点 ")}),u.jsx("b",{"data-hud-n":!0}),"/"+TK_STOPS]}),u.jsxs("span",{className:"tf-hud-t",children:[u.jsx("span",{"data-hud-t":!0}),u.jsx("i",{"data-hud-f":!0,className:"tf-hud-w",style:{display:"none"},children:e(" · Fast & Furious 6"," ·《速度与激情6》")})]}),u.jsx("span",{"data-hud-s":!0,className:"tf-hud-x"}),u.jsxs("span",{className:"tf-hud-x",children:[u.jsx("em",{children:e("Ground ","地面 ")}),u.jsx("span",{"data-hud-g":!0})]}),u.jsxs("span",{children:[u.jsx("b",{"data-hud-v":!0}),e(" mph"," 英里/时")]}),u.jsxs("span",{children:[u.jsx("span",{"data-hud-d":!0}),e(" m"," 米")]})]}),
          SPEC.map((R,n)=>u.jsx("dl",{"data-spec":n,className:"tf-spec",children:(phone?[0,1,2,3].map(k=>R[(k+ui.c%2*2)%R.length]):R).map(([k,v])=>u.jsxs("div",{children:[u.jsx("dt",{children:k}),u.jsx("dd",{children:v})]},k))},n))]})})}),
      ui.party&&u.jsx("div",{"aria-hidden":"true",className:"tft-confetti-layer pointer-events-none fixed inset-0 z-30 overflow-hidden",children:Array.from({length:phone?22:36},(Y,T)=>u.jsx("span",{className:"tft-confetti absolute top-0 block h-3 w-1.5",style:{left:`${T*37%100}%`,background:mx[T%mx.length],animation:`tft-confetti ${4+T%5}s linear ${-(T*.7)%6}s infinite`}},T))}),
      u.jsx("span",{className:"sr-only",children:e(...Fr[ui.c].group.name)})]})]})}

/* ---------- parked finale ---------- */
const FIN={n:100,per:4,cols:2,lo:10,w:1440,h:810};   /* finale_pack.py must match */
function r4(){
  const e=Tt(),sec=b.useRef(null),cv=b.useRef(null),cta=b.useRef(null),[still]=b.useState(tkStill);
  b.useEffect(()=>{const g=sec.current,c=cv.current,q=cta.current;if(!g||!c||!q)return;const ctx=c.getContext("2d",{alpha:false}),settle=tkSettle();let raf=0,C=-1,last=0,top=0,len=1,drawn=0,shown=null,live=null,on=false,fitS=1;
    c.width=FIN.w;c.height=FIN.h;ctx.imageSmoothingQuality="high";
    const seq=tkSheets({n:FIN.n,per:FIN.per,cols:FIN.cols,url:s=>`./finale/${tkPad(s,2)}.webp`,lo:{url:"./finale/lo.webp",cols:FIN.lo}},()=>kick());
    const measure=()=>{const r=g.getBoundingClientRect();top=r.top+window.scrollY-64;len=Math.max(1,r.height-(window.innerHeight-64));fitS=Math.min(1,1.34*r.width/Math.max(1,c.offsetWidth));kick()};
    const tick=t=>{raf=0;const dt=Math.min(.05,(t-last)/1e3||.016);last=t;const O=still?1:tkClamp((window.scrollY-top)/len);C=C<0?O:C+(O-C)*(1-Math.exp(-dt*12));Math.abs(O-C)<4e-4&&(C=O);
      /* the film takes the tank over from the lane only once it has a sharp frame to show */
      const p=settle(tkClamp((C-.04)/.76)*(FIN.n-1),C!==O,dt,still),got=seq.paint(ctx,p,0,0,FIN.w,FIN.h);if(got>drawn){drawn=got;got===2&&g.dataset.ready!=="1"&&(g.dataset.ready="1",window.dispatchEvent(new Event("scroll")))}
      const vis=(drawn===2||drawn===1&&C>.2)&&(still||window.scrollY>=top-2);if(vis!==shown){shown=vis;c.style.opacity=vis?1:0}
      /* a screen narrower than the film: ease back as the camera drops, so the whole tank is in the last picture */
      if(fitS<1){const z=1-(1-fitS)*tkEase(tkClamp((C-.12)/.6));c.parentElement.style.scale=z.toFixed(4)}else if(c.parentElement.style.scale)c.parentElement.style.scale="";
      const a=tkClamp((C-.78)/.14);q.style.opacity=a;q.style.transform=`translateY(${(1-a)*16}px)`;const l=a>=.5;l!==live&&(live=l,q.inert=!l);(C!==O||p!==Math.round(p))&&kick()};
    const pace=tkTicker(tick,()=>on),kick=pace.kick;
    const io=new IntersectionObserver(es=>{const v=es[es.length-1].isIntersecting;if(v===on)return;on=v;v?(seq.start(),kick()):seq.rest()},{rootMargin:"300% 0px"});io.observe(g);const ro=new ResizeObserver(measure);ro.observe(document.body);measure();
    /* the frames are 5 MB: start fetching them, quietly, as soon as the visitor scrolls, so they are here long before the tank parks */
    const early=()=>{window.removeEventListener("scroll",early);still||navigator.connection?.saveData||seq.warm()};window.addEventListener("scroll",early,{passive:true});
    window.addEventListener("scroll",pace.scroll,{passive:true});return()=>{io.disconnect();ro.disconnect();pace.stop();seq.stop();window.removeEventListener("scroll",early);window.removeEventListener("scroll",pace.scroll)}},[still]);
  return u.jsx("section",{ref:sec,id:"parked",className:`relative border-b border-border bg-black ${still?"h-[calc(100svh-4rem)]":"h-[320vh]"}`,children:u.jsxs("div",{"data-stage":!0,className:"sticky top-16 flex h-[calc(100svh-4rem)] flex-col items-center justify-center overflow-hidden",children:[
    u.jsx("div",{"data-bay":!0,className:"relative aspect-square w-[min(118vw,calc(100svh-4rem-9rem))] shrink-0",children:u.jsxs("div",{className:"tk-bay absolute inset-y-0 left-1/2 aspect-video -translate-x-1/2",children:[u.jsx("img",{src:"./tank/finale-floor.webp",alt:"",className:"absolute inset-0 h-full w-full"}),u.jsx("canvas",{ref:cv,role:"img","aria-label":e("The tank parked, facing you with its headlights on","坦克停好，车头灯亮起，正对着您"),className:"absolute inset-0 h-full w-full",style:{opacity:0}})]})}),
    u.jsx("div",{ref:cta,className:"relative z-10 flex h-36 w-full items-center justify-center px-6",style:{opacity:0},children:u.jsxs("a",{href:"#estimate",onClick:ev=>{const t=document.getElementById("estimate");if(t){ev.preventDefault();t.scrollIntoView({behavior:still?"auto":"smooth",block:"start"})}},className:"tk-getin",children:[e("Get In","上车"),u.jsx("svg",{viewBox:"0 0 20 20",width:"18",height:"18",fill:"none",stroke:"currentColor",strokeWidth:"2.2",strokeLinecap:"round",strokeLinejoin:"round","aria-hidden":"true",children:u.jsx("path",{d:"M10 3v13M4.5 10.5 10 16l5.5-5.5"})})]})})]})})}
