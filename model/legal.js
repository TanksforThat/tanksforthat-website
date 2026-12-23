/* ---------- privacy, cookies, terms ---------- */
/* Who runs the site. While name or address is empty the pages say plainly that they are still to be added.
   LEGAL.date changes whenever the wording does. */
const LEGAL={name:"",address:"care of Tanks-Alot, Spring Farm, Welsh Lane, Helmdon, Brackley, NN13 5QD",email:"tanksforthatbusiness@gmail.com",date:["23 December 2026","2026年12月23日"]};
const LEGAL_TA="https://tanks-alot.co.uk/terms-and-conditions/";
const LEGAL_TA_MAIL="info@tanks-alot.co.uk";
const LEGAL_PAGES={
  privacy:{t:["Privacy notice","隐私声明"],d:["What we do with the details you send us, who sees them and how long we keep them.","我们如何使用你提交的信息、谁会看到，以及保存多久。"],s:[
    [["The short version","简单来说"],
      ["You tell us what you want and the form sends it straight to Tanks-Alot, who run the vehicles and the driving ground. We don't keep a copy, we don't keep a list of customers and we don't sell anything about you. Tanks-Alot keep their own copy, so ask them if you want it deleted.","你告诉我们需求，表格会直接发送给负责车辆和场地的 Tanks-Alot。我们不保存副本，不保存客户名单，也不会出售你的任何信息。Tanks-Alot 会自行保存一份，如需删除，请联系他们。"]],
    [["What the form sends","表格会发送什么"],
      ["Your name and email, and your phone number and company if you give them. What you are asking about: the service, dates, places, group size and ages, the price shown to you and any note you add. Some services ask a little more, such as your budget, your vehicle, or your driving licence and experience. On the voucher form, the amount, the date you need it, the name of the person it is for, your message to them, and the name and postal address if you want it posted.","你的姓名和邮箱；如果你填写，还包括电话和公司名称。你咨询的内容：项目、日期、地点、人数和年龄段、所显示的价格，以及备注。部分项目会多问几项，例如预算、车辆情况，或驾照和驾驶经验。礼品券表格中还包括金额、希望送达日期、收礼人姓名、寄语，以及需要邮寄时的收件人姓名和地址。"],
      ["This comes from you. If you give someone else's name, please let them know and show them this notice. We never ask for card details, and please don't put health information in a note.","这些信息由你提供。如果你填写了他人的姓名，请告知对方并让对方阅读本声明。我们不会索要银行卡信息，也请不要在备注里填写健康信息。"]],
    [["Why we use it","我们为什么使用"],
      ["To pass your request to Tanks-Alot so they can quote, and to send you one email saying it has gone. The legal basis is legitimate interests: you asked for a price, and Tanks-Alot can't give one without knowing what you need.","为了把你的需求转给 Tanks-Alot 以便报价，并给你发送一封确认邮件。法律依据是“正当利益”：你想要报价，而 Tanks-Alot 必须了解你的需求才能报价。"],
      ["If you book, Tanks-Alot may pay us a commission. They tell us a reference number, the date and the value, not who you are.","如果你预订了，Tanks-Alot 可能会向我们支付佣金。他们只会告知我们编号、日期和金额，不会透露你的身份。"]],
    [["Who sees it","谁会看到"],
      ["Tanks-Alot, at Spring Farm, Helmdon. They send your quote, take the booking and look after your details under their own privacy policy. The companies that run this site and send its email handle the information for us on the way through, including the technical logs a web host keeps, such as your IP address.","Tanks-Alot，地址为 Helmdon 的 Spring Farm。他们负责报价和预订，并按其自己的隐私政策处理你的信息。为本网站提供托管和邮件发送服务的公司会在传送过程中代我们处理这些信息，包括网站托管商保存的技术日志，例如你的 IP 地址。"]],
    [["How long we keep it","保存多久"],
      ["We don't keep your enquiry. The service that sends the email holds a record of the message for up to 30 days, then deletes it. If you email us directly, we delete the email once it has been dealt with. Tanks-Alot decide how long they keep theirs.","我们不保存你的咨询内容。邮件发送服务商会保留该邮件的记录，最长 30 天，之后删除。如果你直接给我们发邮件，处理完毕后我们会删除该邮件。Tanks-Alot 自行决定其保存期限。"]],
    [["Your rights","你的权利"],
      ["You can ask for a copy of anything we hold, and ask us to correct it, delete it, limit how we use it or send it to someone else. It's free, and we'll answer within one month. For an enquiry you have sent, ask Tanks-Alot at info@tanks-alot.co.uk.","你可以索取我们持有的任何信息副本，也可以要求更正、删除、限制使用或转交他人。这些都是免费的，我们会在一个月内答复。对于已提交的咨询，请联系 Tanks-Alot：info@tanks-alot.co.uk。"],
      ["No decisions about you are made by a computer alone. The site is meant for adults. If you are under 18, please ask a parent or guardian to send the enquiry.","我们不会仅凭计算机对你作出决定。本网站面向成年人。如果你未满 18 岁，请由父母或监护人提交咨询。"]],
    [["Your right to object","你的反对权"],
      ["You can object at any time to us using your details on the basis of legitimate interests. Email us and we'll stop, unless we have a strong legal reason to carry on. We don't send marketing.","你可以随时反对我们基于“正当利益”使用你的信息。给我们发邮件即可，除非有充分的法律理由，否则我们会停止使用。我们不发送营销信息。"]],
    [["If you're not happy","如有不满"],
      ["Email us first and say it's a data protection complaint. We'll confirm we have it within 30 days. We'll then look into it without undue delay and tell you the outcome. You can also complain to the ICO, the UK's data protection regulator, at any time: ico.org.uk/make-a-complaint or 0303 123 1113.","请先给我们发邮件，说明是数据保护投诉。我们会在 30 天内确认收到你的投诉，随后及时调查，并告知你处理结果。你也可以随时向英国数据保护监管机构 ICO 投诉：ico.org.uk/make-a-complaint，或致电 0303 123 1113。"]]]},
  cookies:{t:["Cookies","Cookie 说明"],d:["What this site stores on your device. It is one small setting.","本网站在你的设备上保存什么：只有一项小设置。"],s:[
    [["What we store","我们保存什么"],
      ["This site sets no cookies. If you switch language, it saves one setting in your browser, called tft.lang, to remember your choice. It stays until you clear your browser's site data. It says nothing about who you are and it isn't sent to us.","本网站不设置 cookie。只有当你切换语言时，它才会在你的浏览器中保存一项名为 tft.lang 的设置，用来记住你的选择，直到你清除浏览器的网站数据。它不会透露你的身份，也不会发送给我们。"]],
    [["What we don't do","我们不做什么"],
      ["There are no adverts, no visitor tracking and no social media trackers on this site. That is why there is no pop-up asking you to accept cookies.","本网站没有广告、访客跟踪或社交媒体跟踪器，因此也没有要求你接受 cookie 的弹窗。"],
      ["The map on the home page is our own picture. Google Maps or Apple Maps only open if you tap them, and then their own rules apply.","首页的地图是我们自己的图片。只有当你点击时才会打开 Google 地图或 Apple 地图，届时适用其各自的规定。"]],
    [["If that changes","如有变化"],
      ["If we add visitor statistics or advertising, we'll update this page first. You'll be able to turn statistics off, and we'll ask first where the law requires it. Nothing used for advertising will load unless you say yes.","如果我们加入访客统计或广告，会先更新本页。你可以关闭访客统计；法律要求同意时，我们会先征求你的同意。任何用于广告的内容，未经你同意都不会加载。"]]]},
  terms:{t:["Terms","使用条款"],d:["How Tanks For That and Tanks-Alot work together, and what an enquiry does and doesn't commit you to.","Tanks For That 与 Tanks-Alot 如何合作，以及提交咨询意味着什么。"],s:[
    [["What we do","我们做什么"],
      ["Tanks For That introduces customers to Tanks-Alot. We are a separate business. We don't own or sell the vehicles, and we don't run the driving days, events, training or restoration work. Tanks-Alot may pay us a commission when you book.","Tanks For That 为 Tanks-Alot 介绍客户。我们是独立的经营者，不拥有也不出售车辆，也不运营驾驶体验、活动、培训或修复业务。你预订后，Tanks-Alot 可能会向我们支付佣金。"],
      ["Where this site says \"we have access to\" a vehicle or calls Tanks-Alot our partner, that is what it means. It is not a legal partnership. Where a page says \"we\" provide, sell, train, deliver or restore something, Tanks-Alot does it.","本网站所说的“我们可调用”某车辆，或称 Tanks-Alot 为合作伙伴，指的就是这种关系，并非法律意义上的合伙。页面上写“我们”提供、出售、培训、运送或修复的，均由 Tanks-Alot 负责。"]],
    [["Who Tanks-Alot are","Tanks-Alot 是谁"],
      ["Tanks A Lot Ltd, company number 04446059, registered in England and Wales at Spring Farm, Welsh Lane, Helmdon, Brackley, Northants NN13 5QD. They supply the services shown on this site.","Tanks A Lot Ltd，公司编号 04446059，在英格兰和威尔士注册，注册地址：Spring Farm, Welsh Lane, Helmdon, Brackley, Northants NN13 5QD。本网站展示的服务由他们提供。"]],
    [["Enquiries and bookings","咨询与预订"],
      ["Sending an enquiry is free and commits you to nothing. A booking only exists once Tanks-Alot has confirmed it with you. Your contract is with Tanks-Alot and you pay them, not us.","提交咨询是免费的，你不会因此承担任何义务。只有在 Tanks-Alot 与你确认后，预订才成立。合同由你与 Tanks-Alot 签订，款项也付给他们，而不是我们。"],
      ["Their terms cover deposits, changes, cancellations, refunds, age limits and safety on the day. Read them before you pay.","押金、更改、取消、退款、年龄限制和当天的安全事项，均以他们的条款为准。付款前请先阅读。"]],
    [["Prices","价格"],
      ["Prices on this site include VAT. They are guide prices: the lowest listed price for each service. Vehicle choice, date and travel can change the cost, and the quote from Tanks-Alot gives the full price before you commit.","本网站的价格已含增值税。这些是参考价，即每项服务的最低标价。车型、日期和路程可能影响费用，Tanks-Alot 的报价会在你确认之前列明完整价格。"]],
    [["Gift vouchers","礼品券"],
      ["Tanks-Alot sells the vouchers and takes the payment. Their vouchers do not run out. The driver can be changed free up to 48 hours before the day. Moving a booked date costs £10, or £100 inside 14 days. If you buy online, by phone or by email and no date has been fixed, you normally have 14 days to cancel for a refund. Any refund comes from Tanks-Alot.","礼品券由 Tanks-Alot 销售并收款。他们的礼品券没有有效期。活动前 48 小时可免费更换驾驶者。更改已订日期收费 £10，14 天内更改收费 £100。如果你通过网络、电话或邮件购买，且尚未确定日期，通常可在 14 天内取消并获得退款。退款由 Tanks-Alot 处理。"]],
    [["Vehicles and films","车辆与电影"],
      ["Vehicles get sold, repaired and booked, so the one in the picture may not be free on your date. Vehicle figures are for the type and can vary from one machine to the next.","车辆可能出售、维修或已被预订，因此图中的车辆在你选择的日期未必可用。车辆数据指该型号，每辆车可能有所不同。"],
      ["Films are named only to say where a vehicle has appeared. This site isn't connected with or endorsed by the studios that made them.","提及电影只是为了说明车辆曾在其中出现。本网站与制作这些电影的公司没有关联，也未获其认可。"]],
    [["Using this site","使用本网站"],
      ["You're welcome to share links and pages. Please ask before you copy the photos, film or models. We try to keep everything here right, but tell us if you spot a mistake.","欢迎分享链接和页面。复制照片、影片或模型前请先征得同意。我们尽力保证内容准确，如发现错误请告诉我们。"],
      ["Nothing here limits our responsibility where the law says it can't be limited, or takes away your rights as a consumer. The law of England and Wales applies. If you live in Scotland or Northern Ireland, you can also use your own courts.","对于法律规定不得限制的责任，本条款不会限制我们应承担的部分，也不影响你作为消费者的权利。本条款适用英格兰和威尔士法律。如果你居住在苏格兰或北爱尔兰，也可以在当地法院提起诉讼。"]]]}};
function TfLegal(){const e=Tt(),[path]=h0(),k=path.split(/[?#]/)[0].slice(1),p=LEGAL_PAGES[k]??LEGAL_PAGES.terms,ok=LEGAL.name&&LEGAL.address,post=!ok&&LEGAL.address&&u.jsx("p",{children:e("Post: Tanks For That, "+LEGAL.address,"邮寄地址：Tanks For That, "+LEGAL.address)});
  b.useEffect(()=>{window.scrollTo({top:0,behavior:"instant"})},[k]);
  return u.jsxs("div",{className:"tf-wrap tf-legal",children:[u.jsx(mi,{title:e(...p.t),description:e(...p.d)}),
    u.jsxs("header",{children:[u.jsx("h1",{className:"tf-h2",children:e(...p.t)}),u.jsx("p",{className:"tf-lede",children:e(...p.d)}),
      u.jsx("nav",{"aria-label":e("Legal pages","法律页面"),children:Object.keys(LEGAL_PAGES).map(x=>u.jsx("a",{href:"/"+x,"aria-current":x===k?"page":void 0,children:e(...LEGAL_PAGES[x].t)},x))})]}),
    ...p.s.map(([h,...ps],i)=>u.jsxs("section",{children:[u.jsx("h2",{children:e(...h)}),u.jsxs("div",{children:[ps.map((x,j)=>u.jsx("p",{children:e(...x)},j)),
      k==="terms"&&i===2&&u.jsx("p",{children:u.jsx("a",{href:LEGAL_TA,target:"_blank",rel:"noopener noreferrer",children:e("Tanks-Alot terms and conditions","Tanks-Alot 条款与条件")})})]})]},h[0])),
    u.jsxs("section",{children:[u.jsx("h2",{children:e("Who we are","我们是谁")}),u.jsxs("div",{children:[
      ok?u.jsx("p",{children:e(`Tanks For That is a trading name of ${LEGAL.name}, ${LEGAL.address}.`,`Tanks For That 是 ${LEGAL.name} 的商业名称，地址：${LEGAL.address}。`)}):u.jsx("p",{className:"tf-legal-gap",children:e("This is a preview of the site. Before it opens for enquiries we'll add the name of the person who runs it, the companies that host it, and whether they keep anything outside the UK.","这是网站的预览版。正式开放咨询之前，我们会在此补充经营者的姓名、托管公司的名称，以及它们是否在英国境外保存信息。")}),
      post,u.jsxs("p",{children:[e("Email ","邮箱："),u.jsx("a",{href:"mailto:"+LEGAL.email,children:LEGAL.email})]}),
      u.jsx("p",{className:"tf-legal-date",children:e("Last changed "+LEGAL.date[0],"最近更新："+LEGAL.date[1])})]})]})]})}
