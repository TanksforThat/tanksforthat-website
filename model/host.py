"""Pack the site for its own web address on Netlify: host.py [https://address/] [out.zip]
The page posts its forms to /api/enquiries. host_enquiries.mjs answers there and emails each one straight to Tanks-Alot.
Nothing is stored: Netlify Forms is not used."""
import os, re, sys, zipfile
SITE='/home/user/tanksforthat-website/site/'; SKIP={'crush.json','finale.json','tank/film-camera.webp'}
url=(sys.argv[1] if len(sys.argv)>1 else 'https://tanksforthat.co.uk').rstrip('/')+'/'; out=sys.argv[2] if len(sys.argv)>2 else 'tanksforthat-netlify.zip'
h=open(SITE+'index.html').read()
h=re.sub(r'\n    <meta name="claude:search"[^\n]*','',h)
if url: h=re.sub(r'\n    <meta (?:property="og:(?:url|image)"|name="twitter:image")[^\n]*','',h).replace('    <link rel="icon"',f'    <link rel="canonical" href="{url}" />\n    <meta property="og:url" content="{url}" />\n    <meta property="og:image" content="{url}images/tank-crushing-car.jpeg" />\n    <meta name="twitter:image" content="{url}images/tank-crushing-car.jpeg" />\n    <link rel="icon"',1)
# the preview's own stand-in answers every /api/ request itself; here enquiries go through
J=open(SITE+'assets/app.js').read(); a='.includes("/api/"))return n0(e,n)'; assert J.count(a)==1
J=J.replace(a,'.includes("/api/")||/enquiries$/.test(e.url||e))return n0(e,n)')
H='''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=()
'''
n=0
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('index.html',h); z.writestr('_headers',H)
    z.writestr('netlify.toml','[build]\n  publish = "."\n  functions = "netlify/functions"\n'); z.write(os.path.dirname(os.path.abspath(__file__))+'/host_enquiries.mjs','netlify/functions/enquiries.mjs'); z.writestr('assets/app.js',J)
    for r,ds,fs in os.walk(SITE):
        ds[:]=[d for d in ds if not d.startswith('.')]
        for f in fs:
            p=os.path.join(r,f); a=os.path.relpath(p,SITE)
            if a in SKIP or a in('index.html','assets/app.js') or f.startswith('.'): continue
            z.write(p,a); n+=1
print(out,n+5,'files',os.path.getsize(out)//1048576,'MB')
