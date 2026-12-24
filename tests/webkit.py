import json,urllib.request,subprocess,time,base64,os,sys
env=dict(os.environ,DISPLAY=':77',WEBKIT_DISABLE_SANDBOX_THIS_IS_DANGEROUS='1',LIBGL_ALWAYS_SOFTWARE='1',NO_PROXY='*',GDK_BACKEND='x11')
P=[subprocess.Popen(['Xvfb',':77','-screen','0','900x1000x24'],stderr=subprocess.DEVNULL)];time.sleep(1)
P.append(subprocess.Popen(['WebKitWebDriver','--port=9777'],env=env,stdout=subprocess.DEVNULL,stderr=open('rec/wk.err','w')))
P.append(subprocess.Popen(['node','-e',"require('../tests/serve2.js')(9850)"]));time.sleep(1.5)
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def c(m,u,b=None):
    r=urllib.request.Request('http://127.0.0.1:9777'+u,method=m,data=None if b is None else json.dumps(b).encode(),headers={'content-type':'application/json'})
    try:return json.load(op.open(r,timeout=40))['value']
    except urllib.error.HTTPError as e:print('ERR',e.read()[:300]);raise
try:
    s=c('POST','/session',{'capabilities':{'alwaysMatch':{'webkitgtk:browserOptions':{'binary':'/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser','args':['--automation']}}}})['sessionId'];S='/session/'+s
    js=lambda t,*a:c('POST',S+'/execute/sync',{'script':t,'args':list(a)})
    c('POST',S+'/window/rect',{'width':390,'height':760});c('POST',S+'/url',{'url':'http://localhost:9850/'});time.sleep(4)
    print(js("return [innerWidth,innerHeight,document.documentElement.scrollWidth,devicePixelRatio,navigator.userAgent]"))
    js("window.__e=[];addEventListener('error',e=>__e.push(e.message));addEventListener('unhandledrejection',e=>__e.push('p '+e.reason))")
    i=0
    def shot():
        global i;open(f'rec/wk_{i:02d}.png','wb').write(base64.b64decode(c('GET',S+'/screenshot')));i+=1
    shot()
    for q,f in [('#services',.13),('#services',.42),('#services',.6),('#services',.66),('#services',.85),('#parked',.1),('#parked',.6),('#parked',.85),('#estimate',.03),('#reviews',0),('#about',.2),('#fleet',.15),('#kettenkrad',.3),('#gallery',.3),('#london',0),('#find',.3),('#contact',.1),('footer',.3)]:
        js("const n=document.querySelector(arguments[0]);if(!n){window.__e.push('no '+arguments[0]);return}const r=n.getBoundingClientRect();scrollTo({top:r.top+scrollY-64+r.height*arguments[1],behavior:'instant'})",q,f);time.sleep(1.1);shot()
    print(js("return __e"))
    print(js("return ['corner-shape:squircle','animation-timeline:scroll()','text-wrap:pretty','height:1svh','scale:1'].map(x=>x+' '+CSS.supports(x))"))
    for u in ('enquire?service=london','services/tiger','services/london'):
        js("location.hash='#/'+arguments[0]",u);time.sleep(1.5);shot()
finally:
    for p in P[::-1]:p.terminate()
