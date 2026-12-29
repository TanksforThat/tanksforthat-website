/* ---------- "What are you after?": the picker that starts every enquiry (home page, /enquire) ----------
   One tile per form in forms/forms.json. TFF, TFT: built by forms_data.py. The section keeps the id "estimate", which the menus and buttons link to. */
const TF_GROUPS=[[["Drive and visit","驾驶与参观"],["driving","car-crushing","tank-tours","vip"]],[["Single drives","单次驾驶"],["abbot","fv432","stormer"]],[["Speciality vehicles","特色车辆"],["tiger","fury-sherman","kettenkrad"]],[["Groups and gifts","团体活动与礼品"],["stag-hen","team-building","vouchers"]],[["Arrive in one","婚纱照与伦敦出行"],["weddings","wedding-photos","proms","london"]],[["Film and business","影视与企业"],["film-tv","corporate"]],[["Own and maintain","购买与养护"],["section-h","restoration","vehicle-sales"]]];
/* TF_GROUPS is the one list of services: the picker, both menus and the All services page all read it, so they cannot disagree */
/* Chinese visitors do not see these in any list, menu or the lane; each page still opens from its address. wedding-photos is listed in Chinese only. */
const TF_ZH_OFF=["stag-hen","proms","section-h","restoration","vehicle-sales","weddings"],TF_EN_OFF=["wedding-photos"];
/* the stops of the Chinese lane: the same, with wedding photos in place of weddings and the VIP day last */
const TK_ZH=[...Fr.filter(q=>!TF_ZH_OFF.includes(q.slug)||q.slug==="weddings").map(q=>q.slug==="weddings"?{...q,slug:"wedding-photos",asks:[["Photos in our wedding outfits","穿礼服和坦克合影"],["Something nobody else has","想拍点与众不同的"]]}:q),
  {slug:"vip",group:wo[0],asks:[["We are staying in London","我们住在伦敦"],["Just the two of us","就我们两个人"]]}];
/* one line under each group heading in the picker */
const TF_NOTE={"Drive and visit":["Days at Spring Farm in Helmdon: drive, crush a car or walk the yard.","在 Helmdon 的 Spring Farm：开坦克、碾汽车，或逛逛车场。"],"Single drives":["One vehicle, one drive, with an instructor beside you.","选一辆车，开一次，教练全程陪同。"],"Speciality vehicles":["The rare ones: a Tiger replica, the Sherman from Fury and a Kettenkrad.","少见的几辆：虎式坦克复制品、《狂怒》谢尔曼坦克和 Kettenkrad。"],"Groups and gifts":["Stag and hen days, team days and gift vouchers from £50.","团队活动和礼品券，礼品券 £50 起。"],"Arrive in one":["Turn up in something nobody expects: weddings, proms and London.","婚纱照拍摄和伦敦用车，按需报价。"],"Film and business":["Vehicles and crew for shoots, launches and company days.","为影视拍摄、发布会和企业活动提供车辆和车组。"],"Own and maintain":["Category H licence training, restoration and vehicles for sale.","H 类驾照培训、车辆修复和车辆出售。"]};
const tfGroups=zh=>TF_GROUPS.map(([t,l])=>[t,l.filter(k=>!(zh?TF_ZH_OFF:TF_EN_OFF).includes(k))]).filter(g=>g[1].length),tfSlugs=zh=>tfGroups(zh).flatMap(g=>g[1]);
const TF_SLUGS=TF_GROUPS.flatMap(g=>g[1]),svcHref=k=>k==="vouchers"?"/vouchers":"/services/"+k,svcName=(k,e)=>k==="section-h"?e("Category H licence","H 类驾照"):e(...TFF[k].n);
/* A tank tile's Get a quote button: straight to that service's own form. The bar at the top of the form leads back to the same spot. */
function tkConfigure(slug){e0("/enquire?service="+slug)}
function TfPick({vid,H="h3",pages}){const e=Tt(),G=tfGroups(aa()),to=k=>pages&&k!=="other"?svcHref(k):`/enquire${vid?"/"+vid:""}?service=${k}`;
  const jump=i=>ev=>ev.currentTarget.closest(".pick").querySelectorAll(".pick-g")[i].scrollIntoView({behavior:tkStill()?"instant":"smooth",block:"start"});
  return u.jsxs("div",{className:"pick",children:[u.jsx("div",{className:"pick-j",role:"group","aria-label":e("Jump to a group","跳转到分类"),children:G.map(([t],i)=>u.jsx("button",{type:"button",onClick:jump(i),children:e(...t)},t[0]))}),G.map(([t,l])=>u.jsxs("div",{className:"pick-g",children:[u.jsx(H,{className:"pick-h",children:e(...t)}),TF_NOTE[t[0]]&&u.jsx("p",{className:"pick-n",children:e(...TF_NOTE[t[0]])}),
    u.jsx("ul",{"data-n":l.length,children:l.map(k=>u.jsx("li",{children:u.jsxs("a",{href:to(k),className:"pick-t",children:[u.jsx("img",{...tfPic("./images/"+TFT[k][0],"(min-width:1100px) 440px, (min-width:700px) 46vw, 48vw"),alt:"",loading:"lazy",decoding:"async"}),
      u.jsxs("span",{children:[u.jsx("strong",{children:e(...TFF[k].n)}),TFT[k][1]&&u.jsx("small",{children:e(...TFT[k][1])})]})]})},k))})]},t[0])),
    u.jsxs("a",{href:to("other"),className:"tf-link pick-else",children:[e("Something else entirely? We aim to please!","有别的想法？说来听听，我们使命必达！"),u.jsx(TfIco,{d:"arrow",s:16})]})]})}
/* the All services page (/services): the same groups and tiles, each leading to its own page */
function TfAll(){const e=Tt();enqTop("all");
  return u.jsxs("div",{className:"svc svc-all",children:[u.jsx(mi,{title:e("Tank Hire and Driving: All Services","坦克租用与驾驶：全部服务"),description:e("Every way to drive, ride in or hire a tank: driving days, car crushing, weddings, proms, London trips, film hire, licence training and sales.","Tanks For That 的全部服务：坦克驾驶、碾车、单次驾驶、虎式复制品、《狂怒》谢尔曼、坦克婚纱照、伦敦出行、团建和影视租用。")}),
    u.jsx("section",{className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx(TfHead,{H:"h1",k:e("Our services","我们的服务"),t:e("All services","全部服务"),children:e("Pick one for how it works, what it costs and what to know.","选择一项，查看流程、价格和须知。")}),u.jsx(TfPick,{H:"h2",pages:!0})]})})]})}
/* Chinese visitors see one ready-made day here, not a list to choose from. The full list is one link away, on the All services page. */
function TfVip(){const e=Tt(),f=TFF.vip;return u.jsx("section",{id:"estimate",className:"tf-sec vip",children:u.jsxs("div",{className:"tf-wrap vip-in",children:[
  u.jsx("img",{src:$r("./images/"+TFT.vip[0],!0),alt:"",loading:"lazy",decoding:"async"}),
  u.jsxs("div",{className:"vip-txt",children:[u.jsx("p",{className:"tf-label",children:e("From Bicester Village or London. One or two people is fine","比斯特购物村或伦敦出发，一两个人也能成行，不用跟团")}),u.jsx("h2",{className:"tf-h2",children:e(...f.n)}),u.jsx("p",{className:"tf-lede",children:tfNb(e(...f.p))}),
    u.jsx("ol",{className:"vip-steps",children:f.st.slice(1).map(([t,p])=>u.jsxs("li",{children:[u.jsx("strong",{children:e(...t)}),u.jsx("span",{children:tfNb(e(...p))})]},t[0]))}),
    u.jsx("p",{className:"vip-cost",children:e("A drive is £260 to £500, depending on the vehicle. The car is quoted for your journey.","每次驾驶 £260 至 £500，视车型而定。专车费用按你的行程报价。")}),
    u.jsxs("div",{className:"vip-go",children:[u.jsxs("a",{href:"/enquire?service=vip",className:"tf-btn",children:[e("Get a quote","获取报价"),u.jsx(TfIco,{d:"arrow",s:16})]}),u.jsx("a",{href:svcHref("vip"),className:"tf-link",children:e("See how it works","查看详情")}),u.jsx("a",{href:"/services",className:"tf-link",children:e("All services","其他服务")})]})]})]})})}
function EstCalc(){const e=Tt();if(aa())return u.jsx(TfVip,{});return u.jsx("section",{id:"estimate",className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[
  u.jsx(TfHead,{k:e("Get a quote","获取报价"),t:e("What are you after?","想选哪个项目？"),children:e("Choose what you want to do, answer a few quick questions, then press Send enquiry.","先选择你想要的项目，再回答几个简单问题，最后点“发送咨询”。")}),
  u.jsx(TfPick,{})]})})}
