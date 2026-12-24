"""forms/forms.json (questions, English), forms/forms.zh.json (English -> Chinese) and forms/price.json -> the TFF, TFP and TFT constants that enquire.js reads.
The build stops if a string has no Chinese, a follow-up points at an answer that does not exist, or a photo is missing."""
import json,os,re
H=os.path.dirname(os.path.abspath(__file__))+'/forms/'
TILE={'wedding-photos':('tank-limo-side',('Price by quote','按需报价')),'vip':('sherman-tanks',('Collected from Bicester or London','比斯特或伦敦接送')),'driving':('tank-driving',('From £369 per person','每人 £369 起')),'car-crushing':('tank-crushing-car',('From £999','£999 起')),'tank-tours':('yard-360',('Price by quote','按需报价')),'stag-hen':('zombie-vehicle',('Price by quote','按需报价')),'team-building':('fleet-yard',('Price by quote','按需报价')),
 'abbot':('abbot-field',('£275 a drive','每次 £275')),'fv432':('fv432-mud',('£260 a drive','每次 £260')),'stormer':('stormer',('£260 a drive','每次 £260')),
 'tiger':('tiger-replica',('Replica, £500 a drive','复制品，每次 £500')),'fury-sherman':('fury-sherman',('£350 a drive','每次 £350')),
 'kettenkrad':('kettenkrad',('Price by quote','按需报价')),'vouchers':('branded-vehicles',('Any amount from £50','£50 起，金额自选')),'weddings':('wedding-dodge',('Price by quote','按需报价')),'proms':('black-fv432',('Price by quote','按需报价')),'london':('tank-limo-exterior',('Tour for two, £3,000','双人观光 £3,000')),
 'film-tv':('chieftain',('Price by quote','按需报价')),'corporate':('grenade-tank',('Price by quote','按需报价')),'section-h':('tracked-carriers',('£1,800 with test','£1,800，含考试')),'restoration':('apc-workshop',('Price by quote','按需报价')),'vehicle-sales':('military-landrovers',('Price by quote','按需报价'))}
# facts that read as notes about the form in the review page, in their public wording
SAY={'It happens on private land at Spring Farm, Helmdon, so no location is asked':['It happens on private land at Spring Farm, Helmdon','活动在 Helmdon 的 Spring Farm 私人场地进行'],
 'The tank is always the 55-tonne Chieftain, so no vehicle is asked':['The tank is always the 55-tonne Chieftain','碾车用的始终是 55 吨的酋长坦克'],
 'The person picks their date later, so no visit date is asked':['The person you give it to picks their own date later','收到礼品券的人之后自己选日期']}
# the big photo at the top of each service page, so the steps never open with the same one
TOP={'wedding-photos':'tank-limo-exterior','stormer':'stormer','fury-sherman':'fury-sherman','weddings':'tank-limo-exterior','proms':'black-fv432','film-tv':'chieftain-yard','driving':'tank-driving','car-crushing':'tank-crushing-car','tank-tours':'branded-vehicles','stag-hen':'zombie-vehicle','corporate':'grenade-tank','team-building':'fleet-yard','section-h':'bv206','restoration':'apc-workshop','vehicle-sales':'military-landrovers','vouchers':'tank-crushing-car'}
# newer photos than the review page had: the real Tank Limo side on, the FV432 in the mud, the two Gvozdikas
PHOTOS={'wedding-photos':['wedding-dodge','abbot-field','sherman-tanks'],'weddings':['tank-limo-side','black-fv432','wedding-dodge'],'proms':['tank-limo-side','military-landrovers','tank-limo-exterior'],'london':['black-fv432','military-landrovers','tank-limo-side'],
 'car-crushing':['chieftain','chieftain-yard','abbot-yard','car-pile'],'stag-hen':['gvozdika-pair','tracked-carriers','tank-crushing-car'],'tank-tours':['yard-rows','fleet-yard','sherman-tanks','apc-workshop'],'vouchers':['gvozdika-pair','chieftain','abbot-field','tanks-field'],'corporate':['fleet-yard','branded-vehicles','tanks-field'],'section-h':['tracked-carriers','abbot-field','abbot-gun-view','fv432-mud'],
 'fv432':['fv432-mud','branded-vehicles'],'stormer':['apc-workshop','tracked-carriers'],'fury-sherman':['sherman-tanks','sherman-rear'],
 'driving':['gvozdika-pair','abbot-yard','abbot-gun-view','fv432-mud'],'restoration':['gvozdika-project','gvozdika-melisa','centurion-shed','abbot-field'],'team-building':['gvozdika-pair','tracked-carriers','abbot-gun-view','tank-crushing-car'],'vehicle-sales':['gvozdika-melisa','yard-landrovers','tracked-carriers','sas-jeep','gvozdika-pair']}
SPARE=['fleet-yard','tracked-carriers','abbot-field','sherman-rear','sas-jeep']
def js(D):
    F=json.load(open(H+'forms.json')); Z=json.load(open(H+'forms.zh.json')); P=json.load(open(H+'price.json')); bad=[]
    def t(x):
        if x not in Z: bad.append(('no Chinese',x)); return [x,x]
        return [x,Z[x]]
    def img(p):
        n=p.split(' ')[0].split('/')[-1]; n=n if '.' in n else n+'.jpeg'
        if not os.path.exists(D+'images/'+n): bad.append(('no photo',n))
        return n
    out={}
    for s in F:
        qs={}; G=[]
        ph=[]
        s['photos']=PHOTOS.get(s['slug'],s['photos'])
        for p in s['photos']:
            if 'interior' in p: p='tank-limo-exterior.jpeg' if not any('exterior' in x for x in s['photos']) else 'fleet-yard.jpeg'   # the interior photo carries a broadcaster's logo
            n=img(p)
            if n==TOP.get(s['slug'],'')+'.jpeg' or n in ph: n=next(x+'.jpeg' for x in SPARE if x+'.jpeg' not in ph and x!=TOP.get(s['slug']) and not any(x in y for y in s['photos']))
            ph.append(n)
        for g in s['groups']:
            Q=[]
            for q in g['questions']:
                assert q['key'] not in qs,(s['slug'],q['key']); qs[q['key']]=q
                o={'k':q['key'],'t':q['type'],'l':t(q['label'])}
                if q.get('required'): o['r']=1
                if q.get('help') and not re.fullmatch('(Choose|Tick) all that apply.',q['help']): o['h']=t(q['help'])
                if q.get('options'): o['o']=[t(x) for x in q['options']]
                if q['type']=='many':
                    x=[i for i,v in enumerate(q['options']) if re.match('None$|Not |Nothing |Photos only|Please assess|Open to ideas|Display only',v)]   # answers that cannot stand next to another
                    if x: o['x1']=x
                if q.get('unit') and q['type']=='number': o['u']=t(q['unit'])
                for k in('min','max'):
                    if q.get(k) is not None: o[k]=q[k]
                if q['type'] in('text','area') and q.get('example'): o['x']=t(q['example'])
                if q.get('emailLabel') and q['emailLabel']!=q['label']: o['m']=q['emailLabel']
                def when(cs):   # one condition or a list, all of which must hold: an answer, a number of at least min, or at least count answers
                    r=[]
                    for c in cs if isinstance(cs,list) else [cs]:
                        assert c['key'] in qs and c['key']!=q['key'],(s['slug'],q['key'],c)
                        r.append([c['key'],[qs[c['key']]['options'].index(x) for x in c['in']]] if 'in' in c else [c['key'],0,c['min']] if 'min' in c else [c['key'],0,0,c['count']])
                    return r
                if q.get('showIf'): o['if']=when(q['showIf'])
                if q.get('hide'): o['no']={q['options'].index(x):when(c) for x,c in q['hide'].items()}   # answers that make no sense after an earlier one
                if q.get('cap'): assert all(x in qs for x in q['cap']); o['cap']=q['cap']   # no more than these numbers added up
                Q.append(o)
            G.append({'t':t(g['title']),'q':Q})
        for k in re.findall(r'\{(\w+)\}',s['subject']): assert k in qs,(s['slug'],k)
        out[s['slug']]={'n':t(s['name']),'p':t(s['promise']),'fx':[SAY.get(x) or t(x) for x in s['fixed']],'st':[[t(p['title']),t(p['text']),ph[i] if i<len(ph) else None] for i,p in enumerate(s['process'])],'g':G,'s':s['subject']}
    pr={}
    for k,p in P.items():
        q=next(q for s in F if s['slug']==k for g in s['groups'] for q in g['questions'] if q['key']==p['base'][0]); ix=q['options'].index
        r={'k':p['base'][0],'v':{ix(o):[v[0],t(v[1])] for o,v in p['base'][1].items()}}
        if 'by' in p: r['by']=p['by']; r['u']=[t(x) for x in p['unit']]
        r['add']=[[a[0],t(a[1]),t(a[2]),{ix(o):v for o,v in a[3].items()}] for a in p.get('add',[])]
        pr[k]=r
    tl={k:[img(v[0]),v[1]] for k,v in TILE.items()}
    assert set(tl)==set(out) and not bad,bad[:20]
    d=lambda x: json.dumps(x,ensure_ascii=False,separators=(',',':'))
    return f'const TFF={d(out)},TFP={d(pr)},TFT={d(tl)};\n'
