"""Compare the working copy with the live artifact file list. Usage: python3 diff_live.py <list_files json> [out json]"""
import sys,json,hashlib,os
live={f['path']:f for f in json.load(open(sys.argv[1]))['files']}
root='/home/user/tanksforthat-website/site'
local={}
for d,_,fs in os.walk(root):
    if '/.git' in d or d.endswith('.git'): continue
    for f in fs:
        p=os.path.join(d,f); rel=os.path.relpath(p,root)
        if rel.startswith('.git'): continue
        local[rel]=(hashlib.sha256(open(p,'rb').read()).hexdigest(),os.path.getsize(p))
new=sorted(p for p in local if p not in live)
changed=sorted(p for p in local if p in live and live[p].get('sha256')!=local[p][0])
gone=sorted(p for p in live if p not in local)
print('live',len(live),'local',len(local),'new',len(new),'changed',len(changed),'only-live',len(gone))
print('changed:',changed)
print('new (first 12):',new[:12],'...' if len(new)>12 else '')
print('only live:',gone[:20])
tot=sum(local[p][1] for p in new+changed); print('bytes to send',tot)
if len(sys.argv)>2: json.dump([{'as':p,'path':os.path.join(root,p)} for p in changed+new],open(sys.argv[2],'w'))
