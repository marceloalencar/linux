import subprocess,sys,re
T='sm-t110-split'; cache={}
def fl(p):
    if p not in cache:
        r=subprocess.run(['git','show',f'{T}:{p}'],capture_output=True)
        cache[p]=set(l.strip() for l in r.stdout.decode('utf8','replace').splitlines()) if r.returncode==0 else set()
    return cache[p]
for fn in sys.argv[1:]:
    f=None; ap=at=rp=rt=0; miss=[]
    for l in open(fn,errors='replace'):
        l=l.rstrip('\n')
        m=re.match(r'\+\+\+ b/(.*)',l)
        if m: f=m.group(1); continue
        if l.startswith('---') or l.startswith('diff ') or l.startswith('@@') or f is None: continue
        s=l[1:].strip()
        if len(s)<4 or l[:1] not in '+-': continue
        S=fl(f)
        if l[0]=='+':
            at+=1; ap+= s in S
            if s not in S: miss.append((f,s))
        else: rt+=1; rp+= s not in S
    print(f'{fn.split("/")[-1][:12]}\t{(ap+rp)/max(1,at+rt):.3f}\t+{ap}/{at}\t-{rp}/{rt}')
    for x in miss[:6]: print('   falta:',x[0],x[1][:80])
