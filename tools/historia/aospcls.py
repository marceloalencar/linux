import subprocess,sys,re
T='sm-t110-split'
cache={}
def fileset(p):
    if p not in cache:
        r=subprocess.run(['git','show',f'{T}:{p}'],capture_output=True)
        cache[p]=None if r.returncode else [l.strip() for l in r.stdout.decode('utf8','replace').splitlines()]
    return cache[p]
for c in sys.stdin.read().split():
    d=subprocess.run(['git','diff','-U0',c+'^',c],capture_output=True).stdout.decode('utf8','replace')
    f=None; ap=at=rp=rt=0; missing=set()
    for l in d.splitlines():
        m=re.match(r'\+\+\+ b/(.*)',l)
        if l.startswith('+++ /dev/null'): f=None; continue
        if m: f=m.group(1); continue
        if l.startswith('--- '): 
            if l=='--- /dev/null': pass
            continue
        if f is None: continue
        s=l[1:].strip()
        if len(s)<4: continue
        L=fileset(f)
        if L is None: missing.add(f); 
        S=set(L or [])
        if l[0]=='+': at+=1; ap+= s in S
        elif l[0]=='-': rt+=1; rp+= s not in S
    tot=at+rt
    sc=(ap+rp)/tot if tot else 1
    subj=subprocess.run(['git','log','-1','--format=%h %ad %s','--date=short',c],capture_output=True).stdout.decode().strip()
    print(f'{sc:.2f}\t+{ap}/{at}\t-{rp}/{rt}\t{len(missing)}\t{subj}')
