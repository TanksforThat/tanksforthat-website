"""Takes the long dashes out of the page text. Each is replaced by what the sentence needs; anything new with a dash stops the build."""
import re
P='''in style — book|in style: book
Tank Limo — two|Tank Limo, two
livery — is|livery, is
everything — from|everything, from
vehicle — including|vehicle, including
prom — full|prom: full
May–July|May to July
8–12|8 to 12
production — from|production, from
Army — across|Army, across
levels — from|levels, from
ATVs — all|ATVs: all
recommended — it|recommended, as it
tank — the same 55|tank, the same 55
Furious 6 — and|Furious 6, and
MBT — 55|MBT: 55
commentary — covering|commentary, covering
1.5–2|1.5 to 2
remember — driving|remember: driving
treatment — extended|treatment: extended
arrangement — we|arrangement, as we
fine — and|fine, and
participant — whether driving or spectating — has|participant, whether driving or spectating, has
goals — team|goals (team
launch — and|launch) and
bonding — not|bonding, not
activities — encouraging|activities, encouraging
exercise — this|exercise. This
prize — the|prize: the
goals — whether|goals, whether
qualification — we|qualification, we
1–3 days|1 to 3 days
finishing — the|finishing, the
vehicle — tanks|vehicle: tanks
6–12|6 to 12
sale — from|sale, from
after — model|after: model
驾驶位——就是《速度与激情6》里那头 55 吨的巨兽——直接|驾驶位，直接驾驶《速度与激情6》里那头 55 吨的巨兽
Tanks For That — |Tanks For That: 
All Services — |All Services: 
全部服务 — |全部服务：
list — weddings|list: weddings
Gift Vouchers — |Gift Vouchers: 
礼品券 — |礼品券：
vouchers — the|vouchers, the
Optional — a|Optional: a
APC — from|APC, from
catalogued — engine|catalogued: engine
rebuild — new|rebuild: new
together — and|together, and
surface — that's the point — so|surface (that's the point), so
humiliated — but|humiliated, but
things — it|things: it
budget — we'll|budget, and we'll
地面——这正是乐趣所在——所以|地面，这正是乐趣所在，所以
team — experienced|team: experienced
UK — 100|UK: 100
咨询已发送 — 我们将在24小时内回复。|咨询已发送。我们通常在一个工作日内回复。
英国中部 — 100|英国中部：100
quote — usually|quote, usually
Hi — I'm|Hi, I'm
event — I'll|event and I'll
Tank — Enquiry|Tank: Enquiry
坦克 — 咨询|坦克：咨询'''
def apply(s):
    for l in P.split('\n'):
        a,b=l.split('|'); assert a in s,a; s=s.replace(a,b)
    left=[s[max(0,m.start()-30):m.end()+30] for m in re.finditer('[—–]',s)]
    left=[x for x in left if not re.search(r'\d{4}–\d{2}|escapeValue|\$\{',x)]   # year ranges, and messages from a library
    assert not left,left
    return s
