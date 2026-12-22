import json,subprocess,collections
C='/tmp/claude-0/s/726407945954/scratchpad/clean'
d=json.load(open(C+'/class.json')); H=d['H']; topics=d['topics']
later=set(subprocess.run(['git','rev-list','29f10ea7fd02..'+H],capture_output=True,text=True).stdout.split())
cands=[]
prev=H
for t in topics:
    for f,hs in d['res'].get(t,{}).items():
        ks=[h for h in hs if h[0]=='keep' and h[2]>h[1]]
        if not ks: continue
        out=subprocess.run(['git','blame','-s','-l','--root',prev,'--',f],capture_output=True,text=True,errors='replace').stdout.splitlines()
        sha=[l.split()[0].lstrip('^') for l in out]
        for h in ks:
            cs=collections.Counter(sha[i] for i in range(h[1],h[2]) if i<len(sha) and sha[i] in later)
            if cs: cands.append([prev,t,f,h,dict(cs)])
    prev=t
json.dump(cands,open(C+'/cands.json','w'))
print(len(cands))
by=collections.Counter(c[2] for c in cands)
for f,n in by.most_common(): print(n,f)
