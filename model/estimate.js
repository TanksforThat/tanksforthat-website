/* ---------- "What are you after?": the picker that starts every enquiry (home page, /enquire) ----------
   One tile per form in forms/forms.json. TFF, TFT: built by forms_data.py. The section keeps the id "estimate", which the menus and buttons link to. */
const TF_GROUPS=[[["Drive and visit","驾驶与参观"],["driving","car-crushing","tank-tours"]],[["Single drives","单次驾驶"],["abbot","fv432","stormer"]],[["Speciality vehicles","特色车辆"],["tiger","fury-sherman","kettenkrad"]],[["Groups and gifts","团体活动与礼品"],["stag-hen","team-building","vouchers"]],[["Arrive in one","乘坦克到场"],["weddings","proms","london"]],[["Film and business","影视与企业"],["film-tv","corporate"]],[["Own and maintain","购买与养护"],["section-h","restoration","vehicle-sales"]]];
/* TF_GROUPS is the one list of services: the picker, both menus and the All services page all read it, so they cannot disagree */
const TF_SLUGS=TF_GROUPS.flatMap(g=>g[1]),svcHref=k=>k==="vouchers"?"/vouchers":"/services/"+k,svcName=(k,e)=>k==="section-h"?e("Category H licence","H 类驾照"):e(...TFF[k].n);
/* A tank tile's Get a quote button: straight to that service's own form. The bar at the top of the form leads back to the same spot. */
function tkConfigure(slug){e0("/enquire?service="+slug)}
function TfPick({vid,H="h3",pages}){const e=Tt(),to=k=>pages&&k!=="other"?svcHref(k):`/enquire${vid?"/"+vid:""}?service=${k}`;
  return u.jsxs("div",{className:"pick",children:[TF_GROUPS.map(([t,l])=>u.jsxs("div",{className:"pick-g",children:[u.jsx(H,{className:"pick-h",children:e(...t)}),
    u.jsx("ul",{"data-n":l.length,children:l.map(k=>u.jsx("li",{children:u.jsxs("a",{href:to(k),className:"pick-t",children:[u.jsx("img",{src:$r("./images/"+TFT[k][0]),alt:"",loading:"lazy",decoding:"async"}),
      u.jsxs("span",{children:[u.jsx("strong",{children:e(...TFF[k].n)}),TFT[k][1]&&u.jsx("small",{children:e(...TFT[k][1])})]})]})},k))})]},t[0])),
    u.jsxs("a",{href:to("other"),className:"tf-link pick-else",children:[e("Something else entirely? We aim to please!","有别的想法？说来听听，我们使命必达！"),u.jsx(TfIco,{d:"arrow",s:16})]})]})}
/* the All services page (/services): the same groups and tiles, each leading to its own page */
function TfAll(){const e=Tt();enqTop("all");
  return u.jsxs("div",{className:"svc svc-all",children:[u.jsx(mi,{title:e("All services","全部服务"),description:e("Everything Tanks For That offers: tank driving, car crushing, single drives, the Tiger replica, the Sherman from Fury, weddings, proms, London trips, film hire, training and sales.","Tanks For That 的全部服务：坦克驾驶、碾车、单次驾驶、虎式复制品、《狂怒》谢尔曼、婚礼、毕业舞会、伦敦出行、影视租用、培训与销售。")}),
    u.jsx("section",{className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[u.jsx(TfHead,{H:"h1",k:e("Our services","我们的服务"),t:e("All services","全部服务"),children:e("Pick one for how it works, what it costs and what to know.","选择一项，查看流程、价格和须知。")}),u.jsx(TfPick,{H:"h2",pages:!0})]})})]})}
function EstCalc(){const e=Tt();return u.jsx("section",{id:"estimate",className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[
  u.jsx(TfHead,{k:e("Get a quote","获取报价"),t:e("What are you after?","想选哪个项目？"),children:e("Choose what you want to do, answer a few quick questions, then press Send enquiry.","先选择你想要的项目，再回答几个简单问题，最后点“发送咨询”。")}),
  u.jsx(TfPick,{})]})})}
