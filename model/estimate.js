/* ---------- "What are you after?": the picker that starts every enquiry (home page, /enquire) ----------
   One tile per form in forms/forms.json. TFF, TFT: built by forms_data.py. The section keeps the id "estimate", which the menus and buttons link to. */
const TF_GROUPS=[[["Drive and visit","驾驶与参观"],["driving","car-crushing","tank-tours"]],[["Single drives","单次驾驶"],["abbot","fv432","stormer"]],[["Speciality vehicles","特色车辆"],["tiger","fury-sherman","kettenkrad"]],[["Groups and gifts","团体活动与礼品"],["stag-hen","team-building","vouchers"]],[["Arrive in one","乘坦克到场"],["weddings","proms","london"]],[["Film and business","影视与企业"],["film-tv","corporate"]],[["Own and maintain","拥有与保养"],["section-h","restoration","vehicle-sales"]]];
/* A tank tile's Configure button: straight to that service's own form. The bar at the top of the form leads back to the same spot. */
function tkConfigure(slug){e0("/enquire?service="+slug)}
function TfPick({vid,H="h3"}){const e=Tt(),to=k=>`/enquire${vid?"/"+vid:""}?service=${k}`;
  return u.jsxs("div",{className:"pick",children:[TF_GROUPS.map(([t,l])=>u.jsxs("div",{className:"pick-g",children:[u.jsx(H,{className:"pick-h",children:e(...t)}),
    u.jsx("ul",{"data-n":l.length,children:l.map(k=>u.jsx("li",{children:u.jsxs("a",{href:to(k),className:"pick-t",children:[u.jsx("img",{src:$r("./images/"+TFT[k][0]),alt:"",loading:"lazy",decoding:"async"}),
      u.jsxs("span",{children:[u.jsx("strong",{children:e(...TFF[k].n)}),TFT[k][1]&&u.jsx("small",{children:e(...TFT[k][1])})]})]})},k))})]},t[0])),
    u.jsxs("a",{href:to("other"),className:"tf-link pick-else",children:[e("Something else","其他需求"),u.jsx(TfIco,{d:"arrow",s:16})]})]})}
function EstCalc(){const e=Tt();return u.jsx("section",{id:"estimate",className:"tf-sec",children:u.jsxs("div",{className:"tf-wrap",children:[
  u.jsx(TfHead,{k:e("Get a quote","获取报价"),t:e("What are you after?","你想要什么？"),children:e("Pick one. The next screen asks only what matters for that, and sends it to Tanks-Alot as one email.","选择一项。下一页只问与它相关的问题，并汇总成一封邮件发给 Tanks-Alot。")}),
  u.jsx(TfPick,{})]})})}
