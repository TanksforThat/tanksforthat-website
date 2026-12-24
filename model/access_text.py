"""Ownership wording -> 'we have access to' (owner's instruction). EN and ZH. Every phrase must be found."""
R=[
# hero, about, footer
("The UK's biggest military vehicle hire company. Over 200 tanks, APCs, and military vehicles available for","We have access to over 200 tanks, APCs and military vehicles for"),
('title:"The UK\'s largest private",titleAccent:"military vehicle fleet"','title:"Access to over 200",titleAccent:"military vehicles"'),
("Tanks For That is the UK's biggest military vehicle hire operation. We maintain a fleet of over 200 tanks and military vehicles across 100 acres of challenging off-road courses, and we're firmly established as the country's leading specialists in military vehicle experiences, corporate entertainment, and film production support.","Tanks For That is a partner of Tanks-Alot, whose Chieftain starred in Fast & Furious 6. You enquire with us; their team quotes, and their crew and vehicles deliver the day. Through them we have access to over 200 tanks and military vehicles across 100 acres of challenging off-road courses."),
("Our fleet includes vehicles currently in service","We have access to vehicles of types currently in service"),
("to custom builds like our world-famous Tank Limo and Zombie Response Vehicle, we have hardware","to custom builds like the world-famous Tank Limo and Zombie Response Vehicle, there is hardware"),
("Our vehicles have appeared in major Hollywood productions including Fast & Furious 6. Every machine is maintained by our specialist workshop team","We have access to vehicles that have appeared in major Hollywood productions, including the Chieftain from Fast & Furious 6. Every machine is maintained by a specialist workshop team"),
("The UK's biggest military vehicle hire company. Over 200 tanks, APCs and military vehicles for events, film,","Partner of Tanks-Alot, with access to over 200 tanks, APCs and military vehicles for events, film,"),
("The UK's biggest military vehicle hire company. 200+ tanks and military vehicles for events","We have access to 200+ tanks and military vehicles for events"),
("Tanks For That — UK's Biggest Military Vehicle Hire","Tanks For That — Military Vehicle Hire Across the UK"),
("Tanks For That — 英国最大的军用车辆租赁","Tanks For That — 全英军用车辆租赁"),
("英国最大的军用车辆租赁公司。200余辆坦克、装甲运兵车及军用车辆,可用于","我们可调用200余辆坦克、装甲运兵车及军用车辆,可用于"),
('title:"英国最大的私人",titleAccent:"军用车队"','title:"可调用 200 余辆",titleAccent:"军用车辆"'),
("Tanks For That 是英国最大的军用车辆租赁机构。我们在100英亩的越野场地上维护着200多辆坦克和军用车辆,是全国军用车辆体验、企业娱乐和影视制作支持的领先专家。","Tanks For That 是 Tanks-Alot 的合作伙伴,后者的酋长坦克曾出演《速度与激情6》。您向我们咨询,由他们报价,并由他们的团队和车辆提供服务。通过他们,我们可调用100英亩越野场地上的200多辆坦克和军用车辆。"),
("车队中包括目前在30多个国家(包括英国陆军)现役的车辆。","我们可调用的车型中,有些目前仍在30多个国家(包括英国陆军)服役。"),
("到我们闻名世界的坦克轿车","到闻名世界的坦克轿车"),
("我们的车辆曾出现在《速度与激情6》等好莱坞大片中。","我们可调用曾出现在好莱坞大片中的车辆,包括《速度与激情6》中的酋长坦克。"),
("英国最大的军用车辆租赁公司。200余辆坦克、装甲车与军用车辆,用于","Tanks-Alot 的合作伙伴,可调用200余辆坦克、装甲车与军用车辆,用于"),
# film page
("Our Chieftain MBT starred in Universal Pictures' Fast & Furious 6,","We have access to the Chieftain MBT that starred in Universal Pictures' Fast & Furious 6,"),
("Our fleet also includes Sherman tanks that","We also have access to Sherman tanks that"),
("With over 200 vehicles available, we can supply","With access to over 200 vehicles, we can supply"),
# weddings
("Our world-famous Tank Limo — a fully","The world-famous Tank Limo — a fully"),
("we have a full fleet of vehicles available for wedding hire including","we have access to many other vehicles for wedding hire including"),
("Our world-famous Tank Limo has also","The world-famous Tank Limo has also"),
# driving, tours
("This is the UK's biggest tank driving experience. You'll","You'll"),
("这是英国最大的坦克驾驶体验。您将","您将"),
('title:"Explore the UK\'s largest",accent:"private military collection"','title:"Explore a 200+ vehicle",accent:"private military collection"'),
("Guided tour of the UK's largest private military vehicle collection.","Guided tour of a private military vehicle collection."),
('title:"探访英国最大的",accent:"私人军车收藏"','title:"探访 200 多辆",accent:"私人军车收藏"'),
("导览英国最大的私人军用车辆收藏：","导览私人军用车辆收藏："),
("the Fast & Furious 6 Chieftain, our Zombie Response Vehicle, and much more. Tour the workshop where our engineers maintain and restore these machines, and get an introduction to our armoury collection.","the Fast & Furious 6 Chieftain, the Zombie Response Vehicle, and much more. Tour the workshop where engineers maintain and restore these machines, and get an introduction to the armoury collection."),
("了解我们的军械收藏","了解军械收藏"),
# restoration
("maintaining one of the UK's largest private military collections.","maintaining a large private military collection."),
("our engineers handle the full spectrum","the engineers we have access to handle the full spectrum"),
("our team has done it hundreds of times.","we have access to the people and workshop to do it."),
("我们的现场车间提供完整的军用车辆修复服务。维护自有的 200 多辆车，让我们积累了英国最大私人军车收藏之一所需的技术、工具和配件网络。","我们合作伙伴的现场车间提供完整的军用车辆修复服务。车间长期维护 200 多辆私人收藏军车，具备所需的技术、工具和配件网络。"),
("我们的团队都经验丰富。","我们都能调动合适的人员和车间。"),
# fleet cards, FAQ, news header
("Multiple in our collection.","We have access to several."),
("Our most photographed vehicle.","A favourite in photos."),
("Yes. All our tanks and fighting vehicles are genuine military hardware, many currently in service","Yes. All the tanks and fighting vehicles we have access to are genuine military hardware, many of types currently in service"),
("All genuine fighting vehicles, many in active service with","All genuine fighting vehicles, many of types still in service with"),
("operate genuine fighting vehicles currently in service with","operate genuine fighting vehicles, many of types currently in service with"),
("behind-the-scenes reports from the UK's biggest military vehicle hire operation.","behind-the-scenes reports from the world of military vehicle hire."),
("来自英国最大军车租赁公司的拍摄故事","来自军车租赁一线的拍摄故事"),
# Fast & Furious article
("How Our Chieftain Ended Up in Universal's Highway Chase","How a Chieftain Ended Up in Universal's Highway Chase"),
("How a 55-tonne Cold War main battle tank from our fleet ended up","How a 55-tonne Cold War main battle tank we have access to ended up"),
("When Universal Pictures called about Fast & Furious 6, they didn't ask whether we could provide a tank. They asked whether we could provide *the* tank — a Chieftain main battle tank, road-mobile, camera-ready, and capable of hitting the speeds the script demanded.","Fast & Furious 6 needed a tank that was road-mobile, camera-ready, and able to keep up with the chase. The one on screen is a converted Chieftain main battle tank, and we have access to it through our partner, Tanks-Alot, who own it."),
("Our Chieftain MBT — 55 tonnes of British Cold War armour — was the obvious choice. The Chieftain was","The Chieftain is 55 tonnes of British Cold War armour. It was"),
("Pre-production took weeks. We worked with the stunt coordinators on routes, sight-lines, and safety zones. The Chieftain was repainted to match the production design, fitted with cameras at multiple angles, and rehearsed for every shot. Our crew operated it on set, with the stunt drivers at the controls during the action sequences.","For filming, the Chieftain was given new bodywork over its hull and turret and repainted to match the production design, which is why it looks so little like a standard one."),
(" Our team prepped the vehicle, the drivers, and the route until everything ran like clockwork.",""),
("The same Chieftain is still in our fleet. You can drive it today, you can crush a car with it, and on the right day it'll still hit the speeds it hit in 2013. It's the most travelled tank in our collection — and we suspect, the most photographed.","We have access to that same Chieftain today. You can drive it, crush a car with it, or book it for filming."),
("我们的酋长坦克如何开进公路追逐戏","一辆酋长坦克如何开进公路追逐戏"),
("车队里一辆 55 吨的冷战主战坦克，","一辆我们可调用的 55 吨冷战主战坦克，"),
("环球影业为《速度与激情6》打来电话时，问的不是能不能提供一辆坦克，而是能不能提供“那辆”坦克：一辆酋长主战坦克，能上路、能上镜，还能达到剧本要求的速度。","《速度与激情6》需要一辆能上路、能上镜，还能跟上追逐戏的坦克。银幕上的那辆是改装过的酋长主战坦克，它归我们的合作伙伴 Tanks-Alot 所有，我们可以通过他们调用。"),
("我们这辆 55 吨的英国冷战装甲——酋长主战坦克——是不二之选。从 1967","酋长是 55 吨重的英国冷战装甲。从 1967"),
("前期筹备花了数周。我们与特技协调一起规划路线、视线和安全区。坦克按美术设计重新喷涂，多角度安装摄像机，每个镜头都经过排练。现场由我们的团队操作，动作戏段落由特技车手驾驶。","为了拍摄，这辆酋长的车体和炮塔加装了新的外壳，并按美术设计重新喷涂，所以看上去与标准型大不相同。"),
("我们的团队反复调整车辆、车手和路线，直到一切严丝合缝。",""),
("这辆酋长至今仍在车队中。今天您可以驾驶它、用它碾车，状态好时它仍能跑出 2013 年的速度。它是我们藏品中走得最远的坦克，大概也是被拍得最多的。","如今我们仍可调用这辆酋长。您可以驾驶它、用它碾车，也可以预订拍摄。"),
# other articles
("arrived at our workshop after","arrived at the workshop after"),
("It now lives in our active fleet, used for","It is now one of the vehicles we have access to, used for"),
("Restoration like this is what we do every week — if","If"),
("现在它在现役车队中，用于","现在它是我们可调用的车辆之一，用于"),
("这样的修复是我们每周的日常，如果您也有","如果您也有"),
("How our purpose-built off-road courses","How the purpose-built off-road courses"),
("Our 100-acre site was developed","The 100-acre site we have access to was developed"),
# partner's premises, not ours
("on our 100-acre Midlands site","on our partner's 100-acre Midlands site"),
("host your group at our 100-acre facility","host your group at our partner's 100-acre facility"),
("DVSA test arrangement at our facility","DVSA test arrangement at our partner's facility"),
("host the DVSA examiner at our site","host the DVSA examiner at our partner's site"),
("arrangement at our facility\"","arrangement at our partner's facility\""),
("Our on-site workshop provides","Our partner's on-site workshop provides"),
("from our on-site workshop","from our partner's on-site workshop"),
("corporate days at our facility","corporate days at our partner's facility"),
("Our professional uniformed crew handle","The professional uniformed crew handle"),
("We are based in the Midlands with 100 acres of courses and facilities. We also transport vehicles","Experiences run in the Midlands, on our partner's 100 acres of courses and facilities. Vehicles can also be transported"),
("我们位于英国中部，拥有 100 英亩赛道和设施，也可将车辆","体验活动在英国中部举行，使用合作伙伴的 100 英亩赛道和设施，也可将车辆"),
("With over 200 vehicles in our own fleet, we have the expertise","With over 200 vehicles to look after, they have the expertise"),
("也可以在我们的 100 英亩基地接待","也可以在合作伙伴的 100 英亩基地接待"),
("photos and our crew make sure","photos and the crew make sure"),
("including our black-painted FV432 APCs","including black-painted FV432 APCs"),
("instructors using our road-legal tracked vehicles","instructors using road-legal tracked vehicles"),
("Tanks A Lot","Tanks-Alot"),
("shooting on our lake","shooting on the lake"),
("我们曾为 Grenade 等品牌举办活动","场地曾为 Grenade 等品牌举办活动"),
("including our famous Tank Limo","including the famous Tank Limo"),
("Our team understands the demands","The team understands the demands"),
("Our guided tours take","The guided tours take"),
("in our custom-built Zombie","in a custom-built Zombie"),
("Our tight, well-trained team","A tight, well-trained team"),
("tours with our former","tours with a former"),
("our challenging courses","the challenging courses"),
("We've hosted events for brands like Grenade","The site has hosted events for brands like Grenade"),
]
def apply(s):
    miss=[a for a,_ in R if a not in s]
    assert not miss,miss
    for a,z in R:
        assert a in s,('consumed by an earlier rule',a); s=s.replace(a,z)
    return s
def index(D):
    p=D+'index.html'; h=open(p).read()
    for a,z in(("UK's Biggest Military Vehicle Hire","Military Vehicle Hire Across the UK"),("The UK's biggest military vehicle hire company. 200+ tanks","We have access to over 200 tanks and military vehicles")): 
        assert a in h or z in h,a; h=h.replace(a,z)
    open(p,'w').write(h)
