import subprocess,sys,re
T='sm-t110-split'; B='sm-t110-split~1'; cache={}
def fl(ref,p):
    k=(ref,p)
    if k not in cache:
        r=subprocess.run(['git','show',f'{ref}:{p}'],capture_output=True)
        cache[k]=set(l.strip() for l in r.stdout.decode('utf8','replace').splitlines()) if r.returncode==0 else set()
    return cache[k]
for line in sys.stdin:
    c=line.split('\t')[4].split()[0]
    d=subprocess.run(['git','diff','-U0',c+'^',c],capture_output=True).stdout.decode('utf8','replace')
    f=None; nov=add=0; remgone=rem=0
    for l in d.splitlines():
        m=re.match(r'\+\+\+ b/(.*)',l)
        if m: f=m.group(1); continue
        if l.startswith('+++') or l.startswith('---') or f is None: continue
        s=l[1:].strip()
        if len(s)<4: continue
        if l[0]=='+':
            add+=1
            if s in fl(T,f) and s not in fl(B,f): nov+=1
        elif l[0]=='-':
            rem+=1
            if s in fl(B,f) and s not in fl(T,f): remgone+=1
    print(f'{nov}\t{add}\t{remgone}\t{rem}\t'+line.rstrip('\n').split('\t')[0]+'\t'+line.rstrip('\n').split('\t')[4])
