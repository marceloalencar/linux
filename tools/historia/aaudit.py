# audit Ariel commits in the published chain: for each change group compare nearest
# non-blank neighbours in rebuilt diff vs original diff
import subprocess, re, sys
R='/home/user/linux'
def g(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout.decode('utf8','replace')
def norm(l): return ''.join(l.split())
def groups(d):
    out={}
    for fp in re.split(r'(?m)^(?=diff --git )', d):
        m=re.match(r'diff --git a/\S+ b/(\S+)',fp)
        if not m: continue
        f=m.group(1)
        for h in re.split(r'(?m)^(?=@@ )', fp)[1:]:
            L=h.splitlines()[1:]; i=0
            while i<len(L):
                if L[i][:1] in '+-':
                    j=i
                    while j<len(L) and L[j][:1] in '+-': j+=1
                    b=next((norm(L[k][1:]) for k in range(i-1,-1,-1) if L[k][:1]==' ' and norm(L[k][1:])),None)
                    a=next((norm(L[k][1:]) for k in range(j,len(L)) if L[k][:1]==' ' and norm(L[k][1:])),None)
                    key=(f,tuple(norm(x) for x in L[i:j]))
                    out.setdefault(key,[]).append((b,a)); i=j
                else: i+=1
    return out
for line in open(sys.argv[1]):
    c,n,how=line.rstrip('\n').split('\t')[:3]
    if how=='-C3': continue
    # rebuilt commit hash in current branch: map by message
    go=groups(g('diff','-U3',c+'^',c)); gn=groups(g('diff','-U3',n+'^',n))
    bad=[]
    for k,v in gn.items():
        ov=go.get(k)
        if ov is None: bad.append((k[0],'grupo-diferente',k[1][:1])); continue
        for (b,a) in v:
            if (b,a) in ov: continue
            okb=any(b==x[0] for x in ov); oka=any(a==x[1] for x in ov)
            if not okb and not oka: bad.append((k[0],'dois-vizinhos',k[1][:2],b,a))
            elif not okb or not oka: bad.append((k[0],'um-vizinho',k[1][:2],b,a))
    s=g('log','-1','--format=%an | %s',n).strip()
    print(f"{n[:12]}\t{how}\t{len(bad)}\t{s[:70]}")
    for b in bad: print('\t\t'+'\t'.join(str(x)[:90] for x in b))
