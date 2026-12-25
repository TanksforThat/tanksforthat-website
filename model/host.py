"""Pack the site for its own web address on Netlify: host.py [https://address/] [out.zip]
Every page gets its own file (services/weddings.html is served at /services/weddings) with its own title, description and readable text, so search
engines can list each one; sitemap.xml names them all. prerender.js collects the text from the finished site, app.js then draws the real page over it.
The page posts its forms to /api/enquiries. host_enquiries.mjs answers there and emails each one straight to Tanks-Alot.
Nothing is stored: Netlify Forms is not used."""
import html, json, os, re, shutil, subprocess, sys, tempfile, zipfile
SITE='/home/user/tanksforthat-website/site/'; SKIP={'crush.json','finale.json','tank/film-camera.webp'}
url=(sys.argv[1] if len(sys.argv)>1 else 'https://tanksforthat.co.uk').rstrip('/')+'/'; out=sys.argv[2] if len(sys.argv)>2 else 'tanksforthat-netlify.zip'
h=open(SITE+'index.html').read()
h=re.sub(r'\n    <meta name="claude:search"[^\n]*','',h)
if url: h=re.sub(r'\n    <meta (?:property="og:(?:url|image)"|name="twitter:image")[^\n]*','',h).replace('    <link rel="icon"',f'    <link rel="canonical" href="{url}" />\n    <meta property="og:url" content="{url}" />\n    <meta property="og:image" content="{url}images/tank-crushing-car.jpeg" />\n    <meta name="twitter:image" content="{url}images/tank-crushing-car.jpeg" />\n    <link rel="icon"',1)
# the preview's own stand-in answers every /api/ request itself; here enquiries go through
J=open(SITE+'assets/app.js').read(); a='.includes("/api/"))return n0(e,n)'; assert J.count(a)==1
J=J.replace(a,'.includes("/api/")||/enquiries$/.test(e.url||e))return n0(e,n)')
def flip(a,b):
    global J
    assert J.count(a)==1,(J.count(a),a); J=J.replace(a,b)
flip('const TF_PATHS=!1;','const TF_PATHS=!0;')
flip('location.hash.length>2)&&tkWake()','location.hash.length>2||location.pathname.length>1)&&tkWake()')
# the ready-made first screen and its picture belong to the home page only
FIRST=re.search(r'<!--first-->.*?<!--/first-->',h,re.S)[0]; h=h.replace(FIRST,''); HERO=''.join(re.findall(r'    <link rel="preload" as="image"[^\n]*\n',h)); assert HERO; h=h.replace(HERO,'')
# pages sit at different depths, so every relative address starts from the top of the site
h=h.replace('<meta charset="UTF-8" />','<meta charset="UTF-8" />\n    <base href="/" />',1); assert '<base' in h
H='''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=()
/assets/fonts/*
  Cache-Control: public, max-age=31536000, immutable
/images/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/drone/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/finale/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/hero/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/kett/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/mud/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/orbit/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/roll/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/tank/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/team/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/tiger/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
/yard/*
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000
'''
def page(path,d,index=True):
    """index.html with this page's own details in the head and its text in the body"""
    e=lambda x: html.escape(x,quote=True); u=url+path.lstrip('/'); t=h
    def put(rx,new):
        nonlocal t
        t,k=re.subn(rx,lambda m:new,t); assert k==1,(k,rx)
    put(r'<title>.*?</title>','<title>%s</title>'%e(d['title']))
    for a,v in (('name="description"',d['desc']),('property="og:title"',d['title']),('property="og:description"',d['desc']),('property="og:type"',d['type'] or 'website'),('name="twitter:title"',d['title']),('name="twitter:description"',d['desc']),('property="og:url"',u),('property="og:image"',d['img']),('name="twitter:image"',d['img'])):
        put(r'<meta %s content="[^"]*" />'%re.escape(a),'<meta %s content="%s" />'%(a,e(v)))
    if index: put(r'<link rel="canonical"[^>]*>','<link rel="canonical" href="%s" />'%e(u))
    else: put(r'<link rel="canonical"[^>]*>','<meta name="robots" content="noindex" />')
    org={'@type':'Organization','@id':url+'#org','name':'Tanks For That','url':url,'logo':url+'apple-touch-icon.png'}
    name=d['title'].split(' | ')[0]; g=[org]
    if path=='/': g.append({'@type':'WebSite','url':url,'name':'Tanks For That','publisher':{'@id':url+'#org'}})
    else:
        mid=[('Services','services')] if path.startswith('/services/') else [('News','blog')] if path.startswith('/blog/') else []
        g.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':url+p} for i,(n,p) in enumerate([('Home','')]+mid+[(name,path.lstrip('/'))])]})
    if path.startswith('/services/') or path=='/vouchers':
        sv={'@type':'Service','name':name,'description':d['desc'],'url':u,'image':d['img'],'areaServed':'GB','provider':{'@type':'Organization','name':'Tanks-Alot','url':'https://tanks-alot.co.uk/'}}
        m=re.search(r'£([\d,]+)',d['price'])
        if m: sv['offers']={'@type':'Offer','priceCurrency':'GBP','url':u,'priceSpecification':{'@type':'PriceSpecification','priceCurrency':'GBP','minPrice' if 'From' in d['price'] else 'price':int(m[1].replace(',','')),'valueAddedTaxIncluded':True}}
        g.append(sv)
    elif d['type']=='article': g.append({'@type':'Article','headline':name,'description':d['desc'],'image':d['img'],'mainEntityOfPage':u,'publisher':{'@id':url+'#org'}})
    if path=='/' and index: t=t.replace('    <script type="module"',HERO+'    <script type="module"',1)
    if index: t=t.replace('  </head>','    <script type="application/ld+json">%s</script>\n  </head>'%json.dumps({'@context':'https://schema.org','@graph':g},ensure_ascii=False).replace('<','\\u003c'),1)
    # the text is there for readers and search engines without JavaScript; with it, the text stays out of sight for the moment app.js needs, and comes back if app.js never arrives
    t=t.replace('  </head>','    <style>#plain{max-width:44rem;margin:0 auto;padding:2rem 1.25rem;line-height:1.6}#plain :is(h1,h2,h3,p,ul,ol,dl,table){margin:0 0 1rem}#plain a{text-decoration:underline}.js #plain{visibility:hidden}</style>\n    <script>document.documentElement.className="js";setTimeout(function(){document.documentElement.classList.remove("js")},8000)</script>\n  </head>',1)
    t,k=re.subn(r'<div id="root"></div>',lambda m:'<div id="root">%s<div id="plain">%s</div></div>'%(FIRST if path=='/' and index else '',d['html']),t); assert k==1
    return t
D=tempfile.mkdtemp(); n=0
try:
    os.makedirs(D+'/assets'); open(D+'/index.html','w').write(h); open(D+'/assets/app.js','w').write(J)
    shutil.copy(SITE+'assets/app.css',D+'/assets/')
    P=json.loads(subprocess.run(['node',os.path.dirname(os.path.abspath(__file__))+'/prerender.js',D,url.rstrip('/')],check=True,stdout=subprocess.PIPE).stdout)
finally: shutil.rmtree(D)
HIDE={'/enquire'}   # a form, not something to find
lost=dict(P['/'],title='Page not found | Tanks For That',desc='This page is not here.',type='website',html='<h1>Page not found</h1><p><a href="/">Go to the home page</a></p>')
for a in ('title','desc'):
    seen={}
    for p,d in P.items(): assert d[a] and d[a] not in seen,('two pages share a '+a,p,seen.get(d[a])); seen[d[a]]=p
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for p,d in P.items(): z.writestr('index.html' if p=='/' else p[1:]+'.html',page(p,d,p not in HIDE))
    z.writestr('404.html',page('/',lost,False))
    z.writestr('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>%s</loc></url>\n'%html.escape(url+p[1:]) for p in P if p not in HIDE)+'</urlset>\n')
    z.writestr('robots.txt','User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n'%url)
    z.writestr('_headers',H); z.writestr('_redirects','/enquire/*  /enquire.html  200\n/film  /services/film-tv  301\n')
    z.writestr('netlify.toml','[build]\n  publish = "."\n  functions = "netlify/functions"\n'); z.write(os.path.dirname(os.path.abspath(__file__))+'/host_enquiries.mjs','netlify/functions/enquiries.mjs'); z.writestr('assets/app.js',J)
    for r,ds,fs in os.walk(SITE):
        ds[:]=[d for d in ds if not d.startswith('.')]
        for f in fs:
            p=os.path.join(r,f); a=os.path.relpath(p,SITE)
            if a in SKIP or a in('index.html','assets/app.js') or f.startswith('.'): continue
            z.write(p,a); n+=1
print(out,len(P),'pages',n+len(P)+8,'files',os.path.getsize(out)//1048576,'MB')
