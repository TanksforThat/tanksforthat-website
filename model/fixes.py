"""Last pass over the finished bundle: corrections to text that still comes from original/ (or from the older patch files).
Facts checked in December 2026. Every line must match, so a stale one stops the build."""
import re
FACT=[
 ('The Chieftain MBT: 55 tonnes, the same tank from Fast & Furious 6. You drive it yourself','The same Chieftain main battle tank from Fast & Furious 6. A standard Chieftain weighs 55 tonnes. You drive it yourself'),
 ('酋长主战坦克，55 吨，与《速度与激情6》中的是同一辆。','与《速度与激情6》中的是同一辆酋长主战坦克。标准型酋长重 55 吨。'),
 ('the Chieftain tank, the same 55-tonne beast that starred in','the Chieftain tank, the same one that starred in'),
 ('直接驾驶《速度与激情6》里那头 55 吨的巨兽开过一辆汽车','直接驾驶《速度与激情6》里的那辆坦克开过一辆汽车'),
 ('Drive the 55-tonne Chieftain MBT (from Fast & Furious 6)','Drive the Chieftain main battle tank from Fast & Furious 6'),
 ('驾驶《速度与激情6》中的 55 吨酋长主战坦克','驾驶《速度与激情6》中的酋长主战坦克'),
 ('驾驶 55 吨酋长主战坦克（出演《速度与激情6》）','驾驶《速度与激情6》中的酋长主战坦克'),
 ('How a 55-tonne Cold War main battle tank','How a Cold War main battle tank'),
 ("It was the British Army's main battle tank from 1967 until the mid-1990s",'It served with the British Army from 1967 until the mid-1990s'),
 ('The one on screen is a converted Chieftain main battle tank, and we have access to it through our partner, Tanks-Alot, who own it.','The film used real Chieftain armour, converted for the part, as well as mock-ups. We have access to a real Chieftain from the film through our partner, Tanks-Alot, who own it.'),
 ('experienced instructors and road-legal tracked vehicles.','experienced instructors. You train in a tracked farm tractor, not a military vehicle.'),
 ('Yes. Perfectly legal in the UK. Weapons deactivated. Section H licence needed for tracked vehicles on roads.','Yes, you can own one in the UK. Ask Tanks-Alot about the status of any weapon on the vehicle. You need a category H licence to drive a tracked vehicle on the road.'),
 ('We can also provide Section H licence training for your new tracked vehicle','We can also arrange category H licence training so you can drive a tracked vehicle on the road'),
 ('坦克轿车','坦克礼车'),
 ('Did you forget to add the page to the router?','The link may be out of date. Please choose from the menu above.'),
 ('return e==="441295768400"?"01295 768400":','return e==="441295768400"?(document.documentElement.lang.startsWith("zh")?"+44 1295 768400":"01295 768400"):'),   # from a Chinese SIM the +44 form is needed
 ('title:"404 Page Not Found"','title:"Page not found"'),
]
EN_30=[
 (', many of types still in service with over 30 countries worldwide',''),
 (',许多在全球30多个国家现役',''),
 ('many of types currently in service with over 30 different countries including the British Army, across','including the FV432, a type the British Army has used since the 1960s, across'),
 ('We have access to vehicles of types currently in service with over 30 different countries including the British Army.','We have access to genuine military vehicles, including types the British Army has used since the 1960s.')]
ZH=[
 ('驾驶目前仍在 30 多个国家（包括英国陆军）服役的真正战车','驾驶真正的战车，其中包括英国陆军自 1960 年代起使用的 FV432'),
 ('我们可调用的车型中,有些目前仍在30多个国家(包括英国陆军)服役。','我们可调用真正的军用车辆,其中包括英国陆军自1960年代起使用的车型。'),
 ('一辆我们可调用的 55 吨冷战主战坦克','一辆我们可调用的冷战主战坦克'),
 ('从 1967 年到 1990 年代中期，酋长是英军的主战坦克，并出口到','它从 1967 年起在英军服役，直到 1990 年代中期，并出口到'),
 ('银幕上的那辆是改装过的酋长主战坦克，它归我们的合作伙伴 Tanks-Alot 所有，我们可以通过他们调用。','影片既用了改装过的真酋长坦克，也用了仿制道具车。片中的一辆真酋长归我们的合作伙伴 Tanks-Alot 所有，我们可以通过他们调用。'),
 ('由资深教练使用可合法上路的履带车辆授课，','由资深教练授课。培训用车是履带式农用拖拉机，不是军用车辆。'),
 ('我们还可为你的新履带车提供 H 类驾照培训，安排','我们还可安排 H 类驾照培训，让你能合法驾驶履带车上路，也可安排'),
 ('增加风暴导弹车和布伦枪拆装挑战','增加风暴者（Stormer）和布伦枪拆装挑战'),
 ('私人军车收藏','私人收藏的军车'),
 ('所有企业订单标配完整的风险评估、施工方案和保险文件。','所有企业预订均提供完整的风险评估、作业方案和保险文件。'),
 ('风暴车的重心表现又不一样','风暴者的重心表现又不一样'),
 ('酋长是 55 吨重的英国冷战装甲。','酋长是 55 吨重的英国冷战坦克。'),
 ('坐坦克出席婚礼','坐坦克抵达我们的婚礼'),
 ('从没开过这种车，可以吗','从没开过这种车，可以吗？'),
 ('可以全程拍摄吗','可以拍摄吗？'),
 ('完整的公共责任保险','完整的公众责任险'),
 ('乘坦克或军用装甲车出席学校毕业舞会：制服团队、烟雾效果、拍照时间，全额保险，覆盖全英。','乘坦克或军用装甲车抵达学校毕业舞会：制服团队、烟雾效果、拍照时间，保险齐全，覆盖全英。'),
 ('企业娱乐','企业活动'),
 ('坦克日能给团队带来什么白板给不了的东西，以及如何计分。','开一天坦克，能带给团队哪些白板给不了的东西，以及如何计分。'),
 ('客户招待、产品发布和品牌推广，英国中部 100 英亩场地。','客户招待、产品发布和品牌推广，场地位于英格兰中部，占地 100 英亩。'),
 ('军事级','硬核'),
 ('"团建"','"坦克团建"'),
 ('你忘了把这个页面加入路由了吗?','链接可能有误，或页面已移除。请从上方菜单重新选择。'),
 ('DBS 审查','DBS 无犯罪记录审查'),
 ('电话(可选)','电话（选填）'),
 ('风暴防空导弹车','风暴者防空导弹车'),
 ('风暴导弹车','风暴者导弹车'),
 ('公共责任保险','公众责任险'),
 ('低板车','低平板拖车'),
]
# found by the second check
SECOND=[
 ('Everyone on site must be 7 or over."}]','On driving days, everyone on site must be 7 or over."}]'),
 ('在英国完全合法，武器须失效处理。履带车上路需要 H 类驾照。','可以，在英国个人可以拥有军用车辆。车上如有武器，请向 Tanks-Alot 询问其状态。在公共道路上驾驶履带车需要 H 类驾照。'),
 ('Full training programme with experienced instructors and road-legal vehicles.','A two day course with experienced instructors, in a tracked farm tractor.'),
 ('H 类履带车辆驾照培训及 DVSA 考试安排，资深教练与可上路车辆。','H 类履带车辆驾照培训及 DVSA 考试安排。课程为期两天，由资深教练授课，使用履带式农用拖拉机。'),
 ('404 找不到页面','找不到页面'),
 ('H 类要求持有正式的 B 类驾照和 H 类临时资格','H 类要求持有正式的 B 类驾照和 H 类学习资格（provisional entitlement）'),
 ('以及为什么地形设计比马力更决定驾驶体验','以及为什么地形设计比马力更能决定驾驶体验'),
 ('Production stories, restoration diaries, and behind-the-scenes reports','Film stories, team days and behind-the-scenes reports'),
 ('Production stories, restoration diaries and behind-the-scenes reports','Film stories, team days and behind-the-scenes reports'),
 ('拍摄故事、修复日记和幕后报道','拍摄故事、团建介绍和幕后报道'),
 ('Section H training for your new vehicle','Section H licence training, so you can drive a tracked vehicle on the road'),
 ('Fast & Furious 6 (Universal Pictures), plus numerous TV shows','Fast & Furious 6 (2013) and Fury (2014), plus numerous TV shows'),
 ('《速度与激情6》（环球影业），以及众多','《速度与激情6》（2013 年）和《狂怒》（2014 年），以及众多'),
 ('Photos, video and certificate of destruction included.','Certificate of destruction included, with time for photos and video.'),
 ('含照片、视频和“销毁证书”。','含“销毁证书”，可拍照和录像。'),
 ('directly over a complete family saloon car.','directly over a complete car.'),
 ('亲自驾驶酋长坦克从整辆家用轿车上碾过','亲自驾驶酋长坦克从整辆汽车上碾过'),
 ('所有入场者须年满 7 岁','驾驶体验当天，所有入场者须年满 7 岁'),
 ('accent:"tracked vehicle licence",heroImage:Fe.apcWorkshop','accent:"tracked vehicle licence",heroImage:Fe.bv206'),   # restoration opens on the workshop photo
 ('accent:"real tank",heroImage:Fe.tanksField','accent:"real tank",heroImage:Fe.tankDriving'),   # a tank being driven, not two parked ones
]
# the general form lists the services in the site's own order and names, and points to a service's own form; each article leads to its own service
UI=[
 ('eventType:r.eventType,preferredDate','eventType:r.eventType||Kt.other,preferredDate'),
 ('customerPhone:"",eventType:Kt.other,','customerPhone:"",eventType:"",'),
 ('className:g,children:c4.map(v=>u.jsx("option",{value:v.value,children:n(v.label,v.zh)},v.value))})','className:g,children:[u.jsx("option",{value:"",children:n("Choose one","请选择")},""),...tfSlugs(aa()).map(k=>u.jsx("option",{value:svcName(k,x=>x),children:svcName(k,n)},k)),u.jsx("option",{value:"Something else",children:n("Something else","其他")},"other")]}),TF_SLUGS.filter(k=>svcName(k,x=>x)===r.eventType).map(k=>u.jsx("a",{href:svcHref(k),className:"tf-ownform",children:n(`Prices and form: ${svcName(k,n)}`,`查看价格和表单：${svcName(k,n)}`)},k))'),
 ('children:e("contact.locationLabel")','children:n("Location (optional)","地点（选填）")'),
 ('u.jsx(ct,{href:"/#contact",className:"inline-block bg-primary text-primary-foreground font-semibold px-7 py-4 text-sm hover:bg-primary/90",children:n("Enquire Now","立即咨询")})','u.jsx(ct,{href:({"fast-and-furious-6-the-real-story":"/services/car-crushing","behind-the-scenes-100-acre-course":"/services/driving","team-building-that-actually-works":"/services/team-building"})[o.slug]||"/services",className:"inline-block bg-primary text-primary-foreground font-semibold px-7 py-4 text-sm hover:bg-primary/90",children:({"fast-and-furious-6-the-real-story":n("Crush a car, from £999","体验碾车，£999 起"),"behind-the-scenes-100-acre-course":n("Drive a tank, from £369","驾驶坦克，£369 起"),"team-building-that-actually-works":n("Plan a team day","安排团建")})[o.slug]||n("See all services","查看全部服务")})'),
]
def article(s,slug):
    """Takes a news article out: nobody could confirm its story."""
    i=s.index('{slug:"%s"'%slug);d=0;j=i;q=False
    while True:
        c=s[j]
        if q:
            if c=='\\': j+=1
            elif c=='"': q=False
        elif c=='"': q=True
        elif c in '{[': d+=1
        elif c in '}]':
            d-=1
            if not d: break
        j+=1
    return s[:i]+s[j+1:].removeprefix(',')
def apply(s):
    s=article(s,'restoring-an-fv432-from-bare-metal')
    s=s.replace('您','你').replace('教官','教练')   # one way to say you, one word for instructor
    for a,b in FACT+EN_30+ZH+SECOND:
        a=a.replace('您','你').replace('教官','教练');b=b.replace('您','你').replace('教官','教练')
        assert a in s,('fixes.py: not in the bundle',a[:90]); s=s.replace(a,b)
    for a,b in UI:
        assert a in s,('fixes.py: not in the bundle',a[:90]); s=s.replace(a,b)
    return s.replace('Section H','Category H')
