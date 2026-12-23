"""Fixes from the full review (23 December 2026) to parts of the original bundle that have no readable source of their own."""
import re
SITE_URL=''   # the final address, e.g. 'https://www.example.co.uk/'. Empty: no canonical link, pictures resolved against the page
WORDS=[
 # one description of the Tank Limo everywhere
 ('A fully converted FV432 APC finished in white UN livery','Two ex-British Army FV432 hulls built into one and finished in white UN livery'),
 ('由 FV432 装甲运兵车全面改装、白色联合国涂装的礼车','由两辆 FV432 装甲运兵车的车体合二为一、白色联合国涂装的礼车'),
 # claims nobody can prove
 ('With 100 acres of courses and over 200 vehicles, we are the only venue in the UK equipped to handle large corporate promotions at this scale.',"With 100 acres of courses and over 200 vehicles, our partner's site has the room for large corporate promotions."),
 ('我们是英国唯一能承接如此规模企业推广活动的场地。','合作伙伴的场地足以承接大型企业推广活动。'),
 ("With 100 acres and over 200 vehicles, we're the only venue equipped for large-scale corporate team building at this level.","Our partner's site has 100 acres and over 200 vehicles, so there is room for large groups."),
 # who gets to crush the car
 ("Car crushing is included as the grand finale of our full-day and half-day driving experience packages — the top-scoring driver of the day earns the right to blast over a car in the mighty Chieftain.","Car crushing is the prize at the end of the driving days: the top-scoring driver gets to take the Chieftain over a car."),
 ('Top scorer on full-day experiences gets to crush a car with the 55-tonne Chieftain MBT.',"The day's top scorer gets to crush a car with the 55-tonne Chieftain MBT."),
 # Section H: licence rules as GOV.UK lists them (full B first, provisional H, 21 above 3.5 tonnes)
 ("can host the DVSA examiner at our partner's site so you train and test on familiar equipment.","can arrange for the DVSA examiner to come to our partner's site."),
 ('我们可邀请 DVSA 考官到场，让您在熟悉的车辆上训练和考试。','我们可安排 DVSA 考官到合作伙伴的场地考试。'),
 ('Yes. Full Category B required.','To drive on public roads, yes. Category H needs a full car licence (category B) and provisional entitlement for category H, and the minimum age is 21 for tracked vehicles over 3.5 tonnes. The training itself is on private land. Our tank driving days are also on private land, so they need no licence and start at 16.'),
 ('需要，必须持有完整的 B 类驾照。','如要在公路上驾驶，需要。H 类要求持有正式的 B 类驾照和 H 类临时资格，驾驶 3.5 吨以上的履带车辆须年满 21 岁。培训本身在私人场地进行。我们的坦克驾驶体验同样在私人场地进行，无需驾照，16 岁起即可参加。'),
 ('我们都提供专业培训并在本场地安排 DVSA 考试。','我们都提供专业培训，并在合作伙伴的场地安排 DVSA 考试。'),
 ('"在本场地预约并安排考试"','"在合作伙伴的场地预约并安排考试"'),
 ('Training is delivered by experienced instructors using road-legal tracked vehicles.','Training is on private land, with experienced instructors and road-legal tracked vehicles.'),
 ('由资深教官使用可合法上路的履带车辆授课','培训在私人场地进行，由资深教官使用可合法上路的履带车辆授课'),
 # whose vehicles, people and track record
 ('我们的酋长主战坦克出演了','我们可调用的酋长主战坦克出演了'),('我们闻名世界的坦克礼车','闻名世界的坦克礼车'),
 ("We've done custom branding for brands including Grenade.","Tanks-Alot has done custom branding for brands including Grenade."),
 ('by our former British Army sniper.','by a former British Army sniper.'),
 (' Our prom arrival service is our most popular booking — and for good reason.',''),
 ('This is one of our most popular experiences and a favourite for','A favourite for'),
 ("After 10+ years of corporate days at our partner's facility, here's what actually moves the needle on team performance — and why a Chieftain is more effective than a flipchart.","What a day of tanks does for a team that a flipchart can't, and how the scoring works."),
 ('十多年企业活动经验告诉我们什么才能真正提升团队，以及为什么酋长坦克比白板管用。','坦克日能给团队带来什么白板给不了的东西，以及如何计分。'),
 ("We've had finance directors, junior developers, sales teams, and entire C-suites through here. Without exception, the best feedback we get isn't 'good team building' — it's 'best day out we've ever had at work'. That's the bar.","Finance directors, junior developers and sales teams all end up shouting for the same driver. The aim isn't 'good team building'. It's the best day out anyone has had at work."),
 ('财务总监、初级开发、销售团队、整个高管层都来过。我们收到的最好评价不是“团建不错”，而是“上班以来最开心的一天”。这就是标准。','财务总监、初级开发和销售团队，最后都会为同一位驾驶员呐喊。目标不是“团建不错”，而是“上班以来最开心的一天”。'),
 ('a couple of sections that we deliberately rebuild every year because','a couple of sections that Tanks-Alot rebuilds every year because'),
 ('and we re-grade, re-cut, and rebuild sections continuously. After ten years of running thousands of driving experiences, the course is still being refined.','so sections are re-graded, re-cut and rebuilt all the time. The course is still being refined.'),
 ('我们每年都要重建','Tanks-Alot 每年都要重建'),('我们持续平整、开挖和重建。经过十年、数千场体验，赛道仍在不断完善。','所以要不断平整、开挖和重建。赛道仍在不断完善。'),
 ('That progression is what we built the course for.','That progression is what the course was built for.'),
 # the film article
 ("required the tank to drive through a working road environment, weave around traffic, and maintain a high speed without losing control. There's a reason military vehicles aren't normally seen on the M25 — they're not built for civilian road traffic.","used a new motorway that had not yet opened to the public, with the tank weaving around stunt cars at speed."),
 ('要求坦克在真实的道路环境中穿行、绕开车辆，并在高速下保持可控。军车通常不会出现在 M25 高速上是有原因的：它们并非为民用道路交通而造。','使用了一条当时尚未通车的新建高速公路，坦克在特技车辆之间高速穿行。'),
 ('A six-month project diary on the full restoration of','The story of the full restoration of'),('装甲车历时六个月的修复日记','装甲车的完整修复故事'),
 # one reply time, and no instant vouchers
 ('We respond within 24 hours.','Expect a reply within a working day, usually.'),('我们将在 24 小时内回复。','我们通常在一个工作日内回复。'),
 ("Fill in the form and we'll get back within 24 hours with a payment link and confirmation. Vouchers are dispatched same day for digital, or first-class post for printed.","Fill in the form and we'll pass it to Tanks-Alot, who sell the vouchers. They'll contact you to take payment, usually within a working day, then send your voucher by email or post."),
 ('填写表格，我们将在 24 小时内发送付款链接和确认信息。电子券当天发出，纸质券以一类邮件寄送。','填写表格，我们会转给负责销售礼品券的 Tanks-Alot。他们通常在一个工作日内联系你付款，随后通过邮件或邮寄发送礼品券。'),
 ('we can issue digital vouchers within minutes during office hours.',"we'll do our best to get a digital voucher to you in time."),('工作时间内几分钟即可发出电子券。','我们会尽量及时发出电子券。'),
 ('Posted certificates or instant email PDF — your choice.','A posted certificate, or a PDF by email once payment is in.'),('邮寄纸质券或即时电子邮件 PDF，任您选择。','邮寄纸质券，或在付款后通过邮件发送 PDF。'),
 ('Get in touch — we respond to every enquiry within 24 hours.','Get in touch. We usually reply within a working day.'),('联系我们，所有咨询 24 小时内回复。','联系我们，通常一个工作日内回复。'),
 ("Enquiry sent — we'll be in touch within 24 hours.",'Enquiry sent. Expect a reply within a working day, usually.'),
 # vouchers are sold by Tanks-Alot, on their terms
 ('Vouchers can be redeemed against any service. Valid for 12 months from issue.','Sold by Tanks-Alot, for any of the twelve services.'),('礼品券可用于任何服务项目，自发出之日起 12 个月内有效。','由 Tanks-Alot 销售，可用于全部十二项服务。'),
 ('e("Valid 12 months","12 个月有效")','e("Sold by Tanks-Alot","由 Tanks-Alot 销售")'),('From date of issue. Extensions available on request.','You pay them, and their terms cover expiry and refunds.'),('自发出之日起计算，可申请延期。','款项付给他们，有效期和退款以他们的条款为准。'),
 ("Call or WhatsApp us — we'll do our best to get a digital voucher to you in time.","Call us and we'll ask Tanks-Alot to send a digital voucher in time."),('来电或 WhatsApp 联系我们，我们会尽量及时发出电子券。','来电联系我们，我们会请 Tanks-Alot 尽量及时发出电子券。'),
 ('Voucher request received — check your email shortly.','Voucher request received. Tanks-Alot will contact you to take payment.'),('申请已收到，请留意邮件。','申请已收到，Tanks-Alot 会联系你付款。'),
 ('Redeemable against any of our 12 services.','Redeemable against any of the 12 services.'),
 # examples that do not go out of date
 ('n("e.g. June 2026","例如：2027年6月")','n("e.g. 14 June, or any Saturday","例如：6月14日，或任意周六")'),
 ('e("e.g. 24 Dec 2026","例如：2027年2月14日")','e("e.g. 14 February","例如：2月14日")'),
]
def apply(s,whole):
    def r(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
    for a,b in WORDS: r(a,b)
    s,n=re.subn(r'readMins:\d+','readMins:1',s); assert n==4,n
    # real addresses: the router starts from the address bar and follows Back and Forward (ui.js, tkHistory)
    r('window.setTimeout(()=>document.getElementById(r)?.scrollIntoView(),60)','window.setTimeout(()=>{const t=document.getElementById(r);t&&(t.scrollIntoView(),tfFocus(t))},60)')
    # page details for search engines and link previews
    r('new URL(r,"https://tanks-for-that.replit.app").href','new URL(r,%s).href'%(repr(SITE_URL).replace("'",'"') if SITE_URL else 'document.baseURI'))
    i=s.index('let h=document.head.querySelector(\'link[rel="canonical"]\');'); j=s.index('},[e,n,r,s,o]),null}',i)
    s=s[:i]+('let h=document.head.querySelector(\'link[rel="canonical"]\');h||(h=document.createElement("link"),h.setAttribute("rel","canonical"),document.head.appendChild(h)),h.setAttribute("href","%s"+window.location.hash)'%SITE_URL if SITE_URL else '')+s[j:]
    # privacy, cookies and terms (legal.js)
    r('u.jsx(pn,{path:"/services/:slug",component:m4}),','...["/services/film-tv","/film"].map(p=>u.jsx(pn,{path:p,component:TfFilm},p)),u.jsx(pn,{path:"/services/:slug",component:m4}),')
    r('u.jsx(pn,{path:"/vouchers",component:g4}),','u.jsx(pn,{path:"/vouchers",component:g4}),...["/privacy","/cookies","/terms"].map(p=>u.jsx(pn,{path:p,component:TfLegal},p)),')
    r('children:c.isPending?e("Sending…","发送中…"):e("Request Voucher","申请礼品券")})','children:c.isPending?e("Sending…","发送中…"):e("Request Voucher","申请礼品券")}),u.jsxs("p",{className:"tf-formnote",children:[e("We pass your details to Tanks-Alot. ","我们会把你的信息转给 Tanks-Alot。"),u.jsx("a",{href:"/privacy",children:e("Privacy notice","隐私声明")})]})')
    # WhatsApp on the voucher page follows the same switch as everywhere else (TF_WHATSAPP in ui.js)
    r('u.jsxs("a",{href:Hc,target:"_blank",rel:"noopener noreferrer",className:"flex items-center gap-2','TF_WHATSAPP&&u.jsxs("a",{href:Hc,target:"_blank",rel:"noopener noreferrer",className:"flex items-center gap-2')
    r('mailto:hello@tanksforthat.co.uk','mailto:info@tanks-alot.co.uk')
    # the old AI chat page: nothing links to it and it has no server
    r('u.jsx(pn,{path:"/assistant",component:$D}),','')
    # the language is saved when someone picks it (TfLang), not on arrival
    r('caches:["localStorage"]}','caches:[]}')
    # WeChat stays out of sight until there is an ID or a code to show (set mc in the bundle, or TK_WECHAT in ui.js)
    r('function Uh({children:e,className:n}){','function Uh(p){return TF_WECHAT||mc?u.jsx(tkWeChat,p):null}function tkWeChat({children:e,className:n}){')
    r('function oS(){const e=Tt(),[n,r]=b.useState(!1);if(n)return null;','function oS(){const e=Tt(),[n,r]=b.useState(!1);if(n||!TF_WECHAT)return null;')
    # the Chinese chat box needs a server that does not exist yet: it said "online" and never connected
    i,j=whole(s,'function $R(){'); s=s[:i]+'function $R(){return null}'+s[j:]
    # the two old forms: every field gets a name, an id and a label that belongs to it
    auto={'customerName':'name','customerEmail':'email','customerPhone':'tel'}
    for head,pre,want in(('function u4(){','cf',7),('function g4(){','vf',8)):
        i,j=whole(s,head); f=s[i:j]
        def sub(m):
            k=m.group(5); extra=f'id:"{pre}-{k}",name:"{k}",'+(f'autoComplete:"{auto[k]}",' if k in auto else '')+('type:"tel",' if k=='customerPhone' else '')
            return f'u.jsx("label",{{htmlFor:"{pre}-{k}",className:{m.group(1)},children:{m.group(2)}}}),u.jsx("{m.group(3)}",{{{extra}{m.group(4)}("{k}")'
        f,n=re.subn(r'u\.jsx\("label",\{className:(\w),children:((?:(?!u\.jsx).)*?)\}\),u\.jsx\("(input|select|textarea)",\{((?:(?!u\.jsx).)*?onChange:\w)\("(\w+)"\)',sub,f); assert n==want,(head,n)
        s=s[:i]+f+s[j:]
    return s
def index(D):
    p=D+'index.html'; h=open(p).read()
    h=h.replace('initial-scale=1.0, maximum-scale=1"','initial-scale=1.0"')
    h=re.sub(r'\n    <meta (?:property="og:(?!site_name)|name="twitter:)[^\n]*','',h)
    a='    <meta property="og:site_name" content="Tanks For That" />\n'; assert h.count(a)==1
    t='Tanks For That: tank and military vehicle hire across the UK'; d='Weddings, proms, film shoots, tank driving and car crushing. Over 200 vehicles through our partner Tanks-Alot.'
    tags=[('property','og:type','website'),('property','og:title',t),('property','og:description',d),('name','twitter:card','summary_large_image'),('name','twitter:title',t),('name','twitter:description',d)]
    if SITE_URL: tags+=[('property','og:url',SITE_URL),('property','og:image',SITE_URL+'images/tank-crushing-car.jpeg'),('name','twitter:image',SITE_URL+'images/tank-crushing-car.jpeg')]
    h=h.replace(a,a+''.join(f'    <meta {k}="{n}" content="{v}" />\n' for k,n,v in tags)); open(p,'w').write(h)
