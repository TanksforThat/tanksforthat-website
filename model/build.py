"""Splice stage.js, estimate.js, enquire.js and ui.js (+ their CSS) into the published bundle. Always starts from the imported original (original/)."""
import subprocess,os,base64,re
G='/home/user/tanksforthat-website/site/'; D=os.environ.get('TF_SITE',G); H=os.path.dirname(os.path.abspath(__file__))+'/'   # TF_SITE: write the build into another copy of the site
get=lambda p: open(H+'../original/'+p).read()
rd=lambda n: open(H+n).read()
s=get('assets/app.js'); src=rd('stage.js')
hero,rest=src[:src.index('/* ---------- particles')],src[src.index('/* ---------- particles'):]
drive,fin=rest[:rest.index('/* ---------- parked')],rest[rest.index('/* ---------- parked'):]
def cut(a,z,new):
    global s
    assert s.count(a)==1 and s.count(z)>=1,(a,z,s.count(a)); i=s.index(a); j=s.index(z,i); s=s[:i]+new+s[j:]
def once(s,x,y): assert s.count(x)==1,(s.count(x),x[:90]); return s.replace(x,y)
def whole(s,head):
    """Span of the function that starts with `head` (brace matched; the code has no braces inside plain strings)."""
    assert s.count(head)==1,(s.count(head),head); i=s.index(head); d=0
    for p in range(s.index('{',i),len(s)):
        d+={'{':1,'}':-1}.get(s[p],0)
        if d==0: return i,p+1
cut('const th=72,ux=','const fx="./tank/licence-photo.webp"',hero+'\n'+rd('ui.js')+'\n'+rd('hero.js')+'\n'+rd('story.js')+'\n'+rd('film.js')+'\n'+rd('legal.js')+'\n')
cut('const or=e=>','wo=[{id:"drive"','const ')
cut(',ih=12,hx=1.4,',',mx=["#fdf6e3"','')
cut(',n4=.9,','const Fr=wo',';')
cut('function a4(){','const oh=40,',drive+'\n')
cut('const oh=40,','const s4="./wechat-qr.png"',fin+'\n')

# factual corrections to the page text (English and Chinese)
FIX=[
("driven through the streets of London in one of the franchise's most iconic chase sequences","in the highway tank chase filmed in Tenerife, one of the franchise's most iconic sequences"),
("How Our Chieftain Ended Up in Universal's London Chase","How Our Chieftain Ended Up in Universal's Highway Chase"),
("ended up driving through central London for one of the franchise's most iconic sequences","ended up in the Tenerife highway chase, one of the franchise's most iconic sequences"),
("The London chase sequence required","The highway chase sequence, filmed in Tenerife, required"),
("primary main battle tank from the mid-1960s through to the 1990s and remains in service with several countries today","main battle tank from 1967 until the mid-1990s, and was exported to Iran, Kuwait and Oman"),
("and on a good day will run a respectable 30 mph across open ground","and in standard Mk 5 form tops out at about 27 mph on the road"),
("with the stunt drivers in the cab during the action sequences","with the stunt drivers at the controls during the action sequences"),
("all genuine military hardware in active service worldwide.","all genuine military hardware."),
("在伦敦街头完成了该系列最经典的追逐戏之一","完成了在特内里费岛公路上拍摄的坦克追逐戏，这是该系列最经典的场面之一"),
("我们的酋长坦克如何开进伦敦追逐戏","我们的酋长坦克如何开进公路追逐戏"),
("如何驶过伦敦市中心，完成该系列最经典的场面之一","如何开进特内里费岛的公路追逐戏，完成该系列最经典的场面之一"),
("伦敦追逐戏要求坦克","在特内里费岛拍摄的公路追逐戏要求坦克"),
("从 1960 年代中期到 1990 年代，酋长是英军的主力主战坦克，至今仍在数个国家服役","从 1967 年到 1990 年代中期，酋长是英军的主战坦克，并出口到伊朗、科威特和阿曼"),
("状态好时在开阔地可达约每小时 30 英里","标准 Mk 5 型的公路最高时速约 27 英里"),
("动作戏段落由特技车手坐进驾驶舱","动作戏段落由特技车手驾驶"),
("均为世界各地现役军用装备","均为真正的军用装备"),
]
for a,z in FIX: assert s.count(a)==1,(s.count(a),a); s=s.replace(a,z)
import access_text; s=access_text.apply(s); access_text.index(D)
import photos,shutil; s=photos.apply(s)
for f in('drive.mp4','drive.webp'): shutil.copy(H+'edited/'+f,D+'images/'+f)   # the moving picture on the tank driving page
import prices; s=prices.apply(s)
import orbit; s=orbit.apply(s)
# --- price guide (estimate.js) and the enquiry form and sent page (enquire.js): both go in front of the old form, whose two components then just return the new ones
for name in ('F2=()=>b.useSyncExternalStore(','const f1=[{slug:"weddings"','Zk=f1.map(','VR=async(e,n)=>Io(UR()','const Ec=`tel:+${W1}`,Hc=`https://wa.me/${sR}`'): assert s.count(name)==1,(s.count(name),name)   # bundle symbols enquire.js relies on
import forms_data
s=once(s,'function Xx(){',forms_data.js(G)+rd('estimate.js')+rd('enquire.js')+rd('guides.js')+'function Xx(){')
i,j=whole(s,'function Xx(){'); s=s[:i]+'function Xx(){return u.jsx(TfEnquire,{})}'+s[j:]
i,j=whole(s,'function BD(){'); s=s[:i]+'function BD(){return u.jsx(TfSent,{})}'+s[j:]
# --- sherman wording
s=once(s,"We also have access to Sherman tanks that have appeared in productions of Fury and","We also have access to a Sherman tank that appeared in the 2014 film Fury, and to")
s=once(s,"车队中还有参演过《狂怒》相关制作的谢尔曼坦克，以及","我们还可调用一辆参演过2014年电影《狂怒》的谢尔曼坦克，以及")
# --- interface layer: new home page, navigation, footer (ui.js)
i,j=whole(s,'function d4(){'); s=s[:i]+'function d4(){return u.jsx(TfHome,{})}'+s[j:]
for old,new in (('oR','TfNav'),('lR','TfFoot')): s=once(s,'u.jsx(%s,{})'%old,'u.jsx(%s,{})'%new)
s=once(s,'u.jsx(cR,{})','null')   # the old floating contact buttons: the quote button is always in the top bar
# --- the way back: remember where the home page was left, and a back bar on every other page
s=once(s,'e0=e=>{const[n,r]=e.split("#");if(em=n||"/",','e0=e=>{const[n,r]=e.split("#");tkRoute(em,n||"/");if(em=n||"/",')
s=once(s,'u.jsx(TfNav,{}),u.jsx("main",','u.jsx(TfNav,{}),u.jsx(TfBack,{}),u.jsx("main",')
import ui_text; s=ui_text.apply(s)
import review_fixes; s=review_fixes.apply(s,whole); review_fixes.index(D)
import dashes; s=dashes.apply(s)
s=prices.words(s)
# the service pages and the voucher page: enquire.js
i,j=whole(s,'function m4(){'); s=s[:i]+'function m4(){return u.jsx(TfService,{})}'+s[j:]
i,j=whole(s,'function f4(){'); s=s[:i]+'function f4(){return u.jsx(TfAll,{})}'+s[j:]
i,j=whole(s,'function g4(){'); s=s[:i]+'function g4(){return u.jsx(TfService,{slug:"vouchers"})}'+s[j:]
i,j=whole(s,'function jm(){'); s=s[:i]+'function jm(){return u.jsx(TfLost,{})}'+s[j:]   # page not found
s=once(s,'...["/privacy","/cookies","/terms"]','u.jsx(pn,{path:"/guides/:slug",component:TfGuide}),...["/privacy","/cookies","/terms"]')   # guides.js
s=once(s,'document.title=c;','document.title=c;tfCanon();')
# corrections to text that comes from original/: fixes.py
import fixes; s=fixes.apply(s)
s=once(s,'Z2.createRoot(document.getElementById("root")).render(u.jsx(YD,{}));','{const r=Z2.createRoot(document.getElementById("root"));b.startTransition(()=>r.render(u.jsx(YD,{})))}')   # drawn in short slices behind first.html, so the phone stays free to scroll
has=lambda w: '/\\/(%s)\\.jpeg$/'%'|'.join(sorted(f[:-len(w)] for f in os.listdir(G+'images') if f.endswith(w)))
s=once(s,'const tfMid=','const TF_SM=%s,TF_MID=%s;const tfMid='%(has('-640.webp'),has('-1280.webp')))
s=once(s,'window.innerWidth<768?e:n&&Kk','window.innerWidth<768?tfMid(e):n&&Kk')   # sizes.py
open(D+'assets/app.js','w').write(s)

# --- styles: drop the old display face, embed the new ones, then the four layers (enquire.css last, after ui.css)
css=get('assets/app.css'); n=len(re.findall(r'@font-face\{font-family:Oswald;[^}]*\}',css)); assert n==4,n
css=re.sub(r'@font-face\{font-family:Oswald;[^}]*\}','',css)
# fonts are files of their own: inside the stylesheet they held up the first screen, and all nine were sent to everyone
os.makedirs(D+'assets/fonts',exist_ok=True)
for f in os.listdir(D+'assets/fonts'): os.remove(D+'assets/fonts/'+f)
import hashlib
def font(name,data):   # the name carries a mark of the contents, so browsers can keep it for good
    f='%s.%s.woff2'%(name,hashlib.sha256(data).hexdigest()[:8]); open(D+'assets/fonts/'+f,'wb').write(data); return 'fonts/'+f
css,n=re.subn(r'(font-family:"?Source Sans 3"?;font-weight:(\d+);[^}]*?url\()data:font/woff2;base64,([^)]*)\)',lambda m: m[1]+font('source-sans-'+m[2],base64.b64decode(m[3]))+')',css); assert n==5,n
face=lambda fam,w,f,disp: '@font-face{font-family:"%s";font-weight:%s;font-style:normal;font-display:%s;src:url(%s) format("woff2")}'%(fam,w,disp,font(f,open(H+'fonts/'+f+'.woff2','rb').read()))
fonts=face('Big Shoulders Display','600 900','bigshoulders-display','block')+face('Big Shoulders Stencil Display','600 900','bigshoulders-stencil','block')+face('IBM Plex Mono','400','plexmono-400','swap')+face('IBM Plex Mono','500','plexmono-500','swap')
layers=rd('stage.css')+rd('estimate.css')+rd('ui.css')+rd('hero.css')+rd('enquire.css')+rd('story.css')+rd('guides.css')
def mouse(t):   # phones keep :hover after a tap, so every hover rule moves inside @media (hover:hover); the drop-down menu keeps its own for tablets
    out=[];i=0
    while i<len(t):
        if t.startswith('/*',i): j=t.index('*/',i)+2; out.append(t[i:j]); i=j; continue
        if t[i] in '} \n\t': out.append(t[i]); i+=1; continue
        j=min(x for x in (t.find('{',i),t.find(';',i),len(t)) if x>=0)
        if j==len(t) or t[j]==';': out.append(t[i:j+1]); i=j+1; continue
        sel=t[i:j]
        if sel.startswith('@') and not sel.startswith(('@font-face','@keyframes')): out.append(t[i:j+1]); i=j+1; continue
        k=j+1; d=1
        while d: d+={'{':1,'}':-1}.get(t[k],0); k+=1
        body=t[j:k]
        if ':hover' in sel and not sel.startswith('@') and '.tf-mega' not in sel:
            parts=re.split(r',(?![^(]*\))',sel); hov=[p for p in parts if ':hover' in p]; rest=[p for p in parts if ':hover' not in p]
            if rest: out.append(','.join(rest)+body)
            out.append('@media (hover:hover){'+','.join(hov)+body+'}')
        else: out.append(sel+body)
        i=k
    return ''.join(out)
layers=mouse(layers); assert 'data:font' not in css
open(D+'assets/app.css','w').write(css+fonts+layers)
print('app.js',len(s),'app.css',len(css+fonts)+len(layers))

# --- the first screen, in the page itself (first.html): it shows as soon as the styles arrive, and React draws the real one in its place
p=D+'index.html'; h=open(p).read()
h=re.sub(r'<div id="root">.*?</div>\s*</body>',lambda m:'<div id="root"><!--first-->\n'+rd('first.html')+'<!--/first--></div>\n  </body>',h,flags=re.S); assert h.count('id="first"')==1
h=re.sub(r'    <!--early-->.*?<!--/early-->\n','',h,flags=re.S); h=re.sub(r'    <link rel="stylesheet" href="./assets/app.css">\n','',h)
early=['    <!--early-->','    <link rel="stylesheet" href="./assets/app.css">']+['    <link rel="preload" as="font" type="font/woff2" href="./assets/%s" crossorigin>'%f for f in re.findall(r'url\((fonts/(?:bigshoulders-display|source-sans-400)[^)]*)\)',css+fonts)]
early+=['    <link rel="preload" as="image" href="./hero/%s/001.webp" media="%s" fetchpriority="high">'%x for x in(('m','(max-width:767px),(orientation:portrait)'),('d','(min-width:768px) and (orientation:landscape)'))]+['    <!--/early-->']; assert len(early)==7,early
a='    <script type="module" src="./assets/app.js"></script>\n'; assert h.count(a)==1; h=h.replace(a,'\n'.join(early)+'\n'+a); open(p,'w').write(h)
