"""Phone number, prices and vouchers. Prices follow what Tanks-Alot publishes (checked 23 December 2026):
   half day, three vehicles  £369 a driver     tanks-alot.co.uk/product/half-day-tank-driving-experience/
   Full Monty, full day      £475              tanks-alot.co.uk/product/full-monty-tank-driving-experience/
   private car crush         £999              tanks-alot.co.uk/product/private-tank-car-crush-driving-experience/
   Deluxe car crush         £1,099            tanks-alot.co.uk/deluxe-tank-driving-and-car-crush-experience/
   extra drivers            £349 private, £399 deluxe.  spectators £30 half day, £50 Full Monty, £20 car crush, aged 7 or over
   H licence, 2 days + test  £1,500 plus VAT = £1,800   tanks-alot.co.uk/h-licence-training/  (its title says £1,300 plus VAT)
   London sightseeing for two £2,500 plus VAT = £3,000  tanks-alot.co.uk/tank-sight-seeing-experience-london/
   Services they publish no price for are "quoted". Give one a price here and the calculator, tiles and pages pick it up."""
PHONE='441295768400'
PRICE={'driving':('125','369'),'car-crushing':('495','999'),'tank-tours':('35',None),'stag-hen':('125',None),'team-building':('150',None),'section-h':('POA','1,800'),'weddings':('550',None),'proms':('395',None)}
def apply(s):
    def r(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
    r('Z1="447000000000"','Z1="%s"'%PHONE)
    r('function zh(e=W1){return ','function zh(e=W1){return e==="441295768400"?"01295 768400":')
    en=s.index('const f1=[{slug:"weddings"'); zh=s.index('Zb={weddings:{')
    def one(start,key,a,b):
        nonlocal s
        i=s.index(key,start); j=s.index(a,i); assert j-i<700,(key,j-i); s=s[:j]+b+s[j+len(a):]
    for k,(o,n) in PRICE.items():      # Chinese first: it sits after the English list, so the English offsets stay good
        q='"%s":{navTitle'%k if '-' in k else k+':{navTitle'
        one(zh,q,'priceFrom:"价格面议"' if o=='POA' else 'priceFrom:"£%s 起"'%o,'priceFrom:"£%s 起"'%n if n else 'priceFrom:"价格面议"')
    for k,(o,n) in PRICE.items():
        one(en,'{slug:"%s"'%k,'priceFrom:"POA"' if o=='POA' else 'priceFrom:"From £%s"'%o,'priceFrom:"From £%s"'%n if n else 'priceFrom:"POA"')
    # vouchers: the same three products, plus any amount
    r('{value:"75",label:"£75",body:"Tank tour for one. Perfect taster gift.",zh:"单人坦克参观，入门好礼。"},{value:"150",label:"£150",body:"Half-day tank driving for one."','{value:"369",label:"£369",body:"Half-day tank driving for one."')
    r('{value:"295",label:"£295",body:"Full-day driving experience.",zh:','{value:"475",label:"£475",body:"Full Monty driving day for one.",zh:')
    r('{value:"495",label:"£495",body:"Car crushing in the Chieftain.",zh:"酋长坦克碾车。"}','{value:"999",label:"£999",body:"Private car crush for one driver.",zh:"单人私享碾车体验。"},{value:"1099",label:"£1,099",body:"Deluxe car crush. Crush a posh car.",zh:"豪华碾车体验，碾压豪车。"}')
    r('denomination:yx[1].value','denomination:yx[0].value')
    # the Zombie Response Vehicle is a factory-built Tactica, not a custom build
    r('in a custom-built Zombie Response Vehicle.','in the Zombie Response Vehicle, an armoured Tactica.')
    r('乘坐我们定制的僵尸应急车','乘坐僵尸应急车（Tactica 装甲车）')
    # the Tank Limo is two FV432 hulls joined, and it does proms too
    r('a fully converted FV432 APC finished in white UN livery','two FV432 hulls built into one and finished in white UN livery')
    r('由 FV432 装甲运兵车全面改装而成，采用白色联合国涂装','由两辆 FV432 装甲运兵车的车体合二为一，采用白色联合国涂装')
    r('for prom arrivals including black-painted FV432 APCs','for prom arrivals including the Tank Limo, black-painted FV432 APCs')
    r('舞会可选车型包括黑色涂装的 FV432','舞会可选车型包括坦克礼车、黑色涂装的 FV432')
    r('Forget the limo. Forget the sports car.','Forget the ordinary limo. Forget the sports car.')
    # no public link to the admin page (the old footer; the new one is in ui.js)
    r(',u.jsx("a",{href:"/admin",className:"hover:text-primary",children:e("footer.admin")})','')
    return s
def words(s):
    """What each package includes, in the site's own pages. Runs after dashes.py has cleaned the text."""
    def r(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
    r(',"Suitable for all ages"',''); r(',"适合所有年龄"','')   # everyone on site on a driving day must be 7 or over; the age for tours alone is still to be confirmed
    # the packages Tanks-Alot sells, with what each includes. They sell no taster
    r('We offer multiple package levels, from taster sessions driving a single vehicle through to full-day experiences where you drive up to four different fighting vehicles, complete an armoury tour, try shooting and survival skills, enjoy a freshly prepared hot lunch, and the highest scorer gets to crush a car with the Chieftain tank. Unlimited tea, coffee, and biscuits throughout the day.','There are two days to choose from. The half day is £369: three vehicles and an armoury tour, from 9am to 1pm or 2pm to 6pm, usually on three Saturdays between May and September. The Full Monty is £475 for the full day: four vehicles, clay shooting, flintlocks and mortars, survival training, an armoury tour and a hot lunch, normally on the last Saturday of the month from April to October, except August. On both days the top scorer crushes a car with the Chieftain.')
    r('套餐分多个级别：从驾驶单车的尝鲜体验，到可驾驶多达四种战车的全日套餐，包含军械库参观、射击与野外生存技能、现做热午餐，得分最高者还能用酋长坦克碾压一辆汽车。全天茶、咖啡和饼干无限供应。','有两种体验日可选。半日体验 £369：驾驶三种车辆并参观军械库，时间为 9:00 至 13:00 或 14:00 至 18:00，通常在 5 至 9 月的三个周六举行。Full Monty 全日体验 £475：驾驶四种车辆，另有飞碟射击、燧发枪与迫击炮、野外生存训练、军械库参观和热午餐，通常在 4 至 10 月每月最后一个周六举行，8 月除外。两种体验中，得分最高者都能用酋长坦克碾压一辆汽车。')
    r("Yes. Spectators are welcome and are well looked after. Many spectators report being included in activities and even getting rides in vehicles. It's a great day out even if you're not driving.","Yes, if they are 7 or over. It is £30 each on a half day, with refreshments, or £50 each on the Full Monty, with lunch. Spectators ride in the FV432s and join the talks and demonstrations. Please book them in before the day.")
    r('欢迎。观众会得到周到接待，常常还能参与活动、搭乘车辆。即使不开车也能玩得很开心。','欢迎，须年满 7 岁。半日体验每人 £30，含茶点；Full Monty 全日体验每人 £50，含午餐。观众可搭乘 FV432，并参加讲解和演示。请提前预订。')
    r('16 for driving with parental consent for under-18s. Spectators and passengers can be younger.','16 for driving, with parental consent for under-18s. Everyone on site must be 7 or over.')
    r('驾驶须年满 16 岁，未满 18 岁需家长同意。观众和乘客年龄可以更小。','驾驶须年满 16 岁，未满 18 岁需家长同意。所有入场者须年满 7 岁。')
    r('Car crushing is the prize at the end of the driving days: the top-scoring driver gets to take the Chieftain over a car. It can also be booked as a standalone experience for those who want to skip straight to the main event.','To be sure of a crush, book one of your own, on the morning or afternoon you choose. The private car crush is £999 for one driver: drive an FV432 and an Abbot, tour the armoury, then crush a family saloon. The deluxe is £1,099: it adds a Stormer and the Bren gun strip challenge, and you crush a posh car. Extra drivers are £349 each on the private crush and £399 on the deluxe, and the best driver does the crush. Car crushing is also the prize for the top scorer on the driving days.')
    r('碾车是全日和半日驾驶套餐的压轴项目：当天得分最高的驾驶者赢得用酋长坦克碾车的资格。也可以单独预订，直奔主题。','想确保亲自碾车，可单独预订，上午或下午任选。私享碾车 £999，含一名驾驶者：驾驶 FV432 和阿伯特，参观军械库，然后碾压一辆家用轿车。豪华碾车 £1,099：增加风暴导弹车和布伦枪拆装挑战，碾压的是一辆豪车。加一名驾驶者，私享为 £349，豪华为 £399，由表现最好的一位碾车。碾车也是体验日最高分者的奖励。')
    r('{q:"Can I bring my own car?"','{q:"Can people come and watch?",a:"Yes, if they are 7 or over. Spectators are £20 each and ride along while you drive."},{q:"Can I bring my own car?"')
    r('Ke("可以带自己的车吗？"','Ke("亲友可以观看吗？","可以，须年满 7 岁。每人 £20，可在您驾驶时一同搭乘。"),Ke("可以带自己的车吗？"')
    r('priceUnit:"per car"','priceUnit:"for one driver"'); r('priceUnit:"每辆车"','priceUnit:"单人驾驶"')
    r('Book standalone or as part of a full driving experience day. Gift vouchers available.','Pick the private or the deluxe car crush. Gift vouchers available.'); r('可单独预订，或并入全日驾驶体验。提供礼品券。','可选私享或豪华碾车体验。提供礼品券。')
    # H licence
    r('priceUnit:"per course"','priceUnit:"per person"'); r('priceUnit:"每期课程"','priceUnit:"每人"')
    r('{q:"How long does training take?",a:"1 to 3 days depending on experience."}','{q:"How long does training take?",a:"The course is two days, followed by your test."},{q:"What does it cost?",a:"£1,500 plus VAT, which is £1,800. That covers the two day course and the test. There are group discounts."}')
    r('Ke("培训要多久？","视经验而定，1 至 3 天。")','Ke("培训要多久？","课程为期两天，随后参加考试。"),Ke("费用是多少？","£1,500 加增值税，共 £1,800，含两天课程和考试。团体有优惠。")')
    return s
